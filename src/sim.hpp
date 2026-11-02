// Simulation kernel: matching engine, event scheduler, per-agent RNG, binary logger.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <limits>
#include <list>
#include <map>
#include <memory>
#include <numbers>
#include <optional>
#include <queue>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Time = int64_t;   // nanoseconds since session open
using Price = int64_t;  // ticks; 1 tick = 0.01, so 10000 = 100.00
using Qty = int64_t;
constexpr Time SEC = 1'000'000'000;
enum class Side : uint8_t { Buy = 0, Sell = 1 };

// ---------------- RNG ----------------
// Own distributions on top of mt19937_64 (fully specified by the standard).
// std:: distributions differ between libstdc++ (Linux) and libc++ (Mac), which would break reproducibility.
inline uint64_t splitmix64(uint64_t x) {
    x += 0x9E3779B97F4A7C15ULL;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL;
    return x ^ (x >> 31);
}

struct Rng {
    std::mt19937_64 g;
    explicit Rng(uint64_t seed) : g(seed) {}
    double uniform() { return double(g() >> 11) * 0x1.0p-53; }  // [0, 1)
    bool coin() { return g() & 1; }
    double exponential(double rate) { return -std::log1p(-uniform()) / rate; }
    double normal() {  // Box-Muller
        double u1 = 1.0 - uniform(), u2 = uniform();
        return std::sqrt(-2.0 * std::log(u1)) * std::cos(2.0 * std::numbers::pi * u2);
    }
    Time exp_ns(double rate_per_sec) { return Time(exponential(rate_per_sec) * SEC); }
};

// ---------------- Order book ----------------
struct Order {
    uint64_t id;
    uint32_t owner;
    Side side;
    Price price;
    Qty qty;
};

struct Trade {
    uint32_t buyer, seller;
    Price price;
    Qty qty;
    Side aggressor;
};

class OrderBook {
    using Level = std::list<Order>;
    std::map<Price, Level, std::greater<Price>> bids_;  // best (highest) first
    std::map<Price, Level> asks_;                       // best (lowest) first
    struct Loc { Side side; Price price; Level::iterator it; };
    std::unordered_map<uint64_t, Loc> index_;  // lookup only, never iterated: iteration order would break determinism

    template <class Book, class Crosses>
    void match(Order& in, Book& book, Crosses crosses, std::vector<Trade>& out) {
        while (in.qty > 0 && !book.empty() && crosses(book.begin()->first)) {
            auto lvl_it = book.begin();
            Order& rest = lvl_it->second.front();
            Qty q = std::min(in.qty, rest.qty);
            bool buy = in.side == Side::Buy;
            out.push_back({buy ? in.owner : rest.owner, buy ? rest.owner : in.owner, lvl_it->first, q, in.side});
            in.qty -= q;
            rest.qty -= q;
            if (rest.qty == 0) {
                index_.erase(rest.id);
                lvl_it->second.pop_front();
                if (lvl_it->second.empty()) book.erase(lvl_it);
            }
        }
    }

    template <class Book>
    void erase_from(Book& book, Price px, Level::iterator it) {
        auto lvl = book.find(px);
        lvl->second.erase(it);
        if (lvl->second.empty()) book.erase(lvl);
    }

public:
    // Price-time priority matching. Remainder rests only if rest_remainder (false = immediate-or-cancel).
    std::vector<Trade> submit(Order o, bool rest_remainder) {
        std::vector<Trade> trades;
        if (o.side == Side::Buy) match(o, asks_, [&](Price p) { return p <= o.price; }, trades);
        else match(o, bids_, [&](Price p) { return p >= o.price; }, trades);
        if (rest_remainder && o.qty > 0) {
            Level& lvl = o.side == Side::Buy ? bids_[o.price] : asks_[o.price];
            lvl.push_back(o);
            index_[o.id] = {o.side, o.price, std::prev(lvl.end())};
        }
        return trades;
    }

    std::optional<Order> cancel(uint64_t id) {
        auto f = index_.find(id);
        if (f == index_.end()) return std::nullopt;
        Loc loc = f->second;
        Order o = *loc.it;
        if (loc.side == Side::Buy) erase_from(bids_, loc.price, loc.it);
        else erase_from(asks_, loc.price, loc.it);
        index_.erase(f);
        return o;
    }

    bool contains(uint64_t id) const { return index_.count(id) != 0; }
    std::optional<Price> best_bid() const { return bids_.empty() ? std::nullopt : std::optional(bids_.begin()->first); }
    std::optional<Price> best_ask() const { return asks_.empty() ? std::nullopt : std::optional(asks_.begin()->first); }
    Qty depth_at_best(Side s) const {
        auto sum = [](const Level& l) { Qty q = 0; for (auto& o : l) q += o.qty; return q; };
        if (s == Side::Buy) return bids_.empty() ? 0 : sum(bids_.begin()->second);
        return asks_.empty() ? 0 : sum(asks_.begin()->second);
    }
};

// ---------------- Binary event log ----------------
// One 38-byte little-endian record per event: t(i64) type(u8) side(u8) agent(u32) id(u64) price(i64) qty(i64).
// Trade records: agent = buyer, id = seller agent id, side = aggressor.
// MMState records: price = new state (0 normal, 1 stressed, 2 suspended), qty = inventory.
// Snapshot records (every 100 ms): price = best bid, qty = best ask (INT64_MIN when that side is empty), id = fundamental in ticks.
// Depth records (every 1 s): price = quantity at the best bid, qty = quantity at the best ask.
enum class Ev : uint8_t { Add = 1, Market = 2, Cancel = 3, Trade = 4, MMState = 5, Snapshot = 6, Depth = 7 };

class Logger {
    std::FILE* f_ = nullptr;
    std::vector<char> buf_;
    template <class T> void put(T v) { std::fwrite(&v, sizeof v, 1, f_); }

public:
    bool full = true;  // false: only trades, MM states and snapshots (about 100x smaller; use for sweeps)

    explicit Logger(const std::string& path) : buf_(1 << 20) {
        f_ = std::fopen(path.c_str(), "wb");
        if (!f_) throw std::runtime_error("cannot open log file " + path);
        std::setvbuf(f_, buf_.data(), _IOFBF, buf_.size());
    }
    ~Logger() { if (f_) std::fclose(f_); }
    Logger(const Logger&) = delete;
    Logger& operator=(const Logger&) = delete;

    void write(Time t, Ev type, Side side, uint32_t agent, uint64_t id, Price price, Qty qty) {
        put(t); put(uint8_t(type)); put(uint8_t(side)); put(agent); put(id); put(price); put(qty);
    }
};

// ---------------- Kernel ----------------
class Sim;

struct Agent {
    uint32_t id = 0;
    Rng rng{0};
    virtual ~Agent() = default;
    virtual void start(Sim&) = 0;      // schedule first wakeup
    virtual void on_wakeup(Sim&) = 0;
    virtual void on_fill(Sim&, Side, Price, Qty) {}  // must not send orders; schedule a wakeup instead
};

class Sim {
    struct Event {
        Time t;
        uint64_t seq;     // tie-break for equal timestamps, so ordering never depends on heap internals
        uint8_t kind;     // 0 = agent wakeup, 1 = order expiry
        uint64_t target;  // agent id or order id
        uint64_t gen;     // wakeup generation; stale wakeups are dropped
    };
    struct Later {
        bool operator()(const Event& a, const Event& b) const { return a.t != b.t ? a.t > b.t : a.seq > b.seq; }
    };

    std::priority_queue<Event, std::vector<Event>, Later> q_;
    std::vector<std::unique_ptr<Agent>> agents_;
    std::vector<uint64_t> wake_gen_;
    uint64_t seed_, seq_ = 0, next_order_ = 1;
    Time now_ = 0, end_;
    Price last_trade_;
    uint64_t trades_ = 0;
    Qty volume_ = 0;  // cumulative traded quantity

    void push(Time t, uint8_t kind, uint64_t target, uint64_t gen = 0) { q_.push({t, seq_++, kind, target, gen}); }

    void settle(const std::vector<Trade>& trades) {
        for (const Trade& tr : trades) {
            log.write(now_, Ev::Trade, tr.aggressor, tr.buyer, tr.seller, tr.price, tr.qty);
            last_trade_ = tr.price;
            ++trades_;
            volume_ += tr.qty;
            agents_[tr.buyer]->on_fill(*this, Side::Buy, tr.price, tr.qty);
            agents_[tr.seller]->on_fill(*this, Side::Sell, tr.price, tr.qty);
        }
    }

public:
    OrderBook book;
    Logger log;

    Sim(uint64_t seed, Time session_length, const std::string& log_path, Price open_price = 10000)
        : seed_(seed), end_(session_length), last_trade_(open_price), log(log_path) {}

    // Each agent gets its own generator derived from (master seed, agent id), so adding or
    // changing one agent never shifts the random numbers any other agent sees.
    template <class A, class... Args>
    A& add(Args&&... args) {
        auto a = std::make_unique<A>(std::forward<Args>(args)...);
        a->id = uint32_t(agents_.size());
        a->rng = Rng(splitmix64(seed_ ^ splitmix64(a->id + 1)));
        A& ref = *a;
        agents_.push_back(std::move(a));
        wake_gen_.push_back(0);
        return ref;
    }

    Time now() const { return now_; }
    Time end() const { return end_; }
    const std::vector<std::unique_ptr<Agent>>& agents() const { return agents_; }
    Price last_trade() const { return last_trade_; }
    uint64_t trade_count() const { return trades_; }
    Qty volume() const { return volume_; }
    double mid() const {
        auto b = book.best_bid(), a = book.best_ask();
        return (b && a) ? (*b + *a) / 2.0 : double(last_trade_);
    }

    // Replaces the agent's pending wakeup: each agent has at most one live wakeup.
    void wakeup(uint32_t agent, Time t) { push(std::max(t, now_), 0, agent, ++wake_gen_[agent]); }

    uint64_t limit(uint32_t agent, Side side, Price px, Qty qty, Time lifetime) {
        uint64_t id = next_order_++;
        if (log.full) log.write(now_, Ev::Add, side, agent, id, px, qty);
        auto trades = book.submit({id, agent, side, px, qty}, true);
        if (book.contains(id)) push(now_ + lifetime, 1, id);
        settle(trades);
        return id;
    }

    // Immediate-or-cancel; `worst` caps the price it may trade at (default: no cap, a true market order).
    void market(uint32_t agent, Side side, Qty qty, std::optional<Price> worst = std::nullopt) {
        uint64_t id = next_order_++;
        Price px = worst ? *worst
                         : side == Side::Buy ? std::numeric_limits<Price>::max() : std::numeric_limits<Price>::min();
        if (log.full) log.write(now_, Ev::Market, side, agent, id, 0, qty);
        settle(book.submit({id, agent, side, px, qty}, false));  // unfilled remainder is dropped
    }

    void cancel(uint64_t order_id) {
        if (auto o = book.cancel(order_id); o && log.full) log.write(now_, Ev::Cancel, o->side, o->owner, o->id, o->price, o->qty);
    }

    void run() {
        for (auto& a : agents_) a->start(*this);
        while (!q_.empty()) {
            Event e = q_.top();
            if (e.t > end_) break;
            q_.pop();
            now_ = e.t;
            if (e.kind == 0) {
                if (e.gen == wake_gen_[e.target]) agents_[e.target]->on_wakeup(*this);
            } else {
                cancel(e.target);
            }
        }
    }
};
