// Baseline agents after Gao et al. (2024): zero-intelligence, fundamentalist, momentum, mechanical market maker.
// Per-step probabilities from Gao's 100 ms steps are converted to Poisson rates: rate = -ln(1 - p) / 0.1 s.
#pragma once
#include "sim.hpp"

// Gao et al. measure mispricing and returns in E-mini index points (about 0.09% of price).
// Here one "point" = 10 ticks = 0.1% of the 100.00 opening price, so their coefficients keep their scale.
constexpr double POINT = 10.0;

// Limit order at a log-normal distance (in ticks) from mid, on the passive side. Shared by ZI and momentum traders.
inline void place_offset_limit(Sim& s, Agent& a, Side side, double mu, double sigma, Qty size, double cancel_rate) {
    double m = s.mid();
    Price d = std::max<Price>(1, std::llround(std::exp(mu + sigma * a.rng.normal())));
    Price px = side == Side::Buy ? Price(std::floor(m)) - d : Price(std::ceil(m)) + d;
    s.limit(a.id, side, px, size, a.rng.exp_ns(cancel_rate));
}

// Market clock (not a trader): every 100 ms it updates the momentum signals and logs a snapshot.
// It also owns the fundamental value (decision D6): an Ornstein-Uhlenbeck path on a fixed 1 s grid,
// drawn from this agent's generator before trading starts, so for a given seed it is identical in every condition.
struct MarketClock : Agent {
    Time step = SEC / 10;
    double v0 = 10000;              // ticks
    double sigma = 0.65;            // ticks per sqrt(second): about 1% daily volatility over 6.5 h
    double half_life = 23400;       // seconds of mean reversion toward v0
    double alpha_short = 0.9, alpha_long = 0.001;  // Gao EWMA decay rates per 100 ms step

    // Volatility-driven activity (added to Gao's model to get volatility clustering beyond a few seconds):
    // activity = (recent variance / long-run variance)^eta, clamped to [0.2, 5]. eta = 0 reproduces Gao exactly.
    // Motivation: order flow is self-exciting (Hawkes-type intensity), so busy periods follow busy periods.
    double eta = 0, tau_fast = 60, tau_slow = 1800;  // seconds
    double v_fast = 0, v_slow = 0;

    std::vector<double> fundamental;  // ticks, one value per second
    double m_short = 0, m_long = 0;   // momentum signals in points per step
    double last_mid = 0;

    double value(Time t) const { return fundamental[std::min<size_t>(size_t(t / SEC), fundamental.size() - 1)]; }

    double activity() const {
        if (eta == 0 || v_slow <= 0 || v_fast <= 0) return 1.0;
        return std::clamp(std::pow(v_fast / v_slow, eta), 0.2, 5.0);
    }

    void start(Sim& s) override {
        double theta = std::log(2.0) / half_life, decay = std::exp(-theta);
        double sd = sigma * std::sqrt((1 - decay * decay) / (2 * theta));  // exact OU step of 1 s
        fundamental.assign(size_t(s.end() / SEC) + 2, v0);
        for (size_t i = 1; i < fundamental.size(); ++i)
            fundamental[i] = v0 + (fundamental[i - 1] - v0) * decay + sd * rng.normal();
        last_mid = s.mid();
        s.wakeup(id, s.now() + step);
    }

    void on_wakeup(Sim& s) override {
        double m = s.mid(), r = (m - last_mid) / POINT;
        m_short = (1 - alpha_short) * m_short + alpha_short * r;
        m_long = (1 - alpha_long) * m_long + alpha_long * r;
        double dt = double(step) / SEC;
        v_fast += dt / tau_fast * (r * r - v_fast);
        v_slow += dt / tau_slow * (r * r - v_slow);
        last_mid = m;
        constexpr Price none = std::numeric_limits<Price>::min();
        s.log.write(s.now(), Ev::Snapshot, Side::Buy, id, uint64_t(std::llround(value(s.now()))),
                    s.book.best_bid().value_or(none), s.book.best_ask().value_or(none));
        s.wakeup(id, s.now() + step);
    }
};

// Zero-intelligence trader (decision D4): random side; limit order at a log-normal distance from mid,
// or a market order with probability rho / (1 + rho). Its arrival rate scales with clock->activity().
struct ZIAgent : Agent {
    const MarketClock* clock = nullptr;  // optional; without it the rate is constant
    double rate = 0.114;           // orders per second (Gao: theta = sigma_NT / N_NT = 0.34 / 30 per step)
    double rho = 0.2;              // market : limit ratio (Gao)
    double mu = 1.93, sigma = 0.3; // log-normal distance from mid, in ticks (Gao App. C; units unconfirmed)
    double cancel_rate = 0.050;    // per second (Gao: 0.005 per step)
    Qty size = 100;

    double now_rate() const { return rate * (clock ? clock->activity() : 1.0); }

    void start(Sim& s) override { s.wakeup(id, s.now() + rng.exp_ns(rate)); }

    void on_wakeup(Sim& s) override {
        Side side = rng.coin() ? Side::Buy : Side::Sell;
        if (rng.uniform() < rho / (1.0 + rho)) s.market(id, side, size);
        else place_offset_limit(s, *this, side, mu, sigma, size, cancel_rate);
        s.wakeup(id, s.now() + rng.exp_ns(now_rate()));
    }
};

// Mechanical market maker (decision D5): NORMAL -> STRESSED -> SUSPENDED -> NORMAL.
struct MechanicalMM : Agent {
    enum State : uint8_t { Normal = 0, Stressed = 1, Suspended = 2 };

    double quote_rate = 10.86;   // quotes per second (Gao: 0.6624 per step)
    double cancel_rate = 0.513;  // per second (Gao: 0.05 per step)
    double edge_max = 4;         // ticks (Gao p_edge = 4; units unconfirmed)
    Qty inv_limit = 5000, inv_safe = 101, size = 100;
    Time rest = 1200 * SEC;            // Gao: 12,000 steps = 20 min
    Time unload_interval = SEC / 10;   // one Gao step

    State state = Normal;
    Qty inventory = 0;
    std::vector<uint64_t> orders;  // ids of quotes that may still be resting

    void start(Sim& s) override { s.wakeup(id, s.now() + rng.exp_ns(quote_rate)); }

    void enter(Sim& s, State next) {
        state = next;
        s.log.write(s.now(), Ev::MMState, Side::Buy, id, 0, next, inventory);
        if (next == Stressed) {
            for (uint64_t o : orders) s.cancel(o);
            orders.clear();
        }
    }

    void quote(Sim& s) {
        double m = s.mid();
        Price bid = Price(std::floor(m - rng.uniform() * edge_max));
        Price ask = Price(std::ceil(m + rng.uniform() * edge_max));
        if (bid >= ask) bid = ask - 1;
        orders.push_back(s.limit(id, Side::Buy, bid, size, rng.exp_ns(cancel_rate)));
        orders.push_back(s.limit(id, Side::Sell, ask, size, rng.exp_ns(cancel_rate)));
        if (orders.size() > 4096)  // drop ids of quotes that already filled or expired
            std::erase_if(orders, [&](uint64_t o) { return !s.book.contains(o); });
    }

    void on_wakeup(Sim& s) override {
        switch (state) {
        case Normal:
            if (std::abs(inventory) >= inv_limit) {
                enter(s, Stressed);
                s.wakeup(id, s.now());
                return;
            }
            quote(s);
            s.wakeup(id, s.now() + rng.exp_ns(quote_rate));
            return;
        case Stressed: {
            if (std::abs(inventory) <= inv_safe) {
                enter(s, Suspended);
                s.wakeup(id, s.now() + rest);
                return;
            }
            Side side = inventory > 0 ? Side::Sell : Side::Buy;
            bool can_hit = side == Side::Sell ? s.book.best_bid().has_value() : s.book.best_ask().has_value();
            if (can_hit) s.market(id, side, std::min(size, std::abs(inventory) - inv_safe));
            s.wakeup(id, s.now() + unload_interval);  // empty book: wait and retry
            return;
        }
        case Suspended:
            enter(s, Normal);
            s.wakeup(id, s.now());
            return;
        }
    }

    void on_fill(Sim& s, Side side, Price, Qty q) override {
        inventory += side == Side::Buy ? q : -q;
        if (state == Normal && std::abs(inventory) >= inv_limit) s.wakeup(id, s.now());
    }
};

// Fundamentalist (Gao Eq. 2): market orders only, toward the fundamental; one attempt every 10 s.
struct Fundamentalist : Agent {
    const MarketClock& clock;
    double kappa1 = 0.1390, kappa2 = 0.4562;  // Gao App. C
    int n = 30;
    Time interval = 10 * SEC;                 // Gao: S_interval = 100 steps
    Qty size = 100;

    explicit Fundamentalist(const MarketClock& c) : clock(c) {}

    void start(Sim& s) override { s.wakeup(id, s.now() + Time(rng.uniform() * interval)); }

    void on_wakeup(Sim& s) override {
        double x = (clock.value(s.now()) - s.mid()) / POINT;
        double p = std::min(1.0, (kappa1 * std::abs(x) + kappa2 * std::pow(std::abs(x), 3)) / n);
        if (rng.uniform() < p) s.market(id, x > 0 ? Side::Buy : Side::Sell, size);
        s.wakeup(id, s.now() + interval);
    }
};

// Momentum trader (Gao Eq. 3): demand beta * tanh(gamma * M); acts every 100 ms step.
struct Momentum : Agent {
    const MarketClock& clock;
    bool long_term;
    double beta;                     // Gao App. C: 0.3017 long, 0.1273 short
    double gamma = 10, rho = 0.2;
    double mu = 1.93, sigma = 0.3, cancel_rate = 0.050;
    int n = 30;
    Qty size = 100;

    Momentum(const MarketClock& c, bool long_term_)
        : clock(c), long_term(long_term_), beta(long_term_ ? 0.3017 : 0.1273) {}

    void start(Sim& s) override { s.wakeup(id, s.now() + Time(rng.uniform() * clock.step)); }

    void on_wakeup(Sim& s) override {
        double d = beta * std::tanh(gamma * (long_term ? clock.m_long : clock.m_short));
        double theta = std::abs(d) / n * clock.activity();
        Side side = d > 0 ? Side::Buy : Side::Sell;
        if (rng.uniform() < theta) place_offset_limit(s, *this, side, mu, sigma, size, cancel_rate);
        if (rng.uniform() < rho * theta) s.market(id, side, size);
        s.wakeup(id, s.now() + clock.step);
    }
};

// Baseline population with Gao et al. counts. The clock is always agent 0, so the fundamental path
// depends only on the seed; add new agent types after these so existing agents keep their ids and random streams.
struct PopulationConfig {
    int n_zi = 30, n_ft = 30, n_lmt = 30, n_smt = 30, n_mm = 20;
    Qty mm_inv_limit = 5000;
    double mm_quote_rate = 10.86, mm_edge = 4, mm_cancel_rate = 0.513;
    double zi_rate = 0.114, fund_sigma = 0.65;
    double beta_long = 0.3017, beta_short = 0.1273, gamma = 10;
    double eta = 0, tau_fast = 60, tau_slow = 1800;  // volatility-driven activity; eta = 0 is Gao's model

    // "key=value" overrides from the command line; returns false on an unknown key.
    bool set(const std::string& kv) {
        auto eq = kv.find('=');
        if (eq == std::string::npos) return false;
        std::string k = kv.substr(0, eq);
        double v = std::stod(kv.substr(eq + 1));
        if (k == "n_zi") n_zi = int(v);
        else if (k == "n_ft") n_ft = int(v);
        else if (k == "n_lmt") n_lmt = int(v);
        else if (k == "n_smt") n_smt = int(v);
        else if (k == "n_mm") n_mm = int(v);
        else if (k == "mm_inv_limit") mm_inv_limit = Qty(v);
        else if (k == "mm_quote_rate") mm_quote_rate = v;
        else if (k == "mm_edge") mm_edge = v;
        else if (k == "mm_cancel_rate") mm_cancel_rate = v;
        else if (k == "zi_rate") zi_rate = v;
        else if (k == "fund_sigma") fund_sigma = v;
        else if (k == "beta_long") beta_long = v;
        else if (k == "beta_short") beta_short = v;
        else if (k == "gamma") gamma = v;
        else if (k == "eta") eta = v;
        else if (k == "tau_fast") tau_fast = v;
        else if (k == "tau_slow") tau_slow = v;
        else return false;
        return true;
    }
};

inline MarketClock& add_population(Sim& s, const PopulationConfig& c = {}) {
    auto& clock = s.add<MarketClock>();
    clock.sigma = c.fund_sigma;
    clock.eta = c.eta;
    clock.tau_fast = c.tau_fast;
    clock.tau_slow = c.tau_slow;
    for (int i = 0; i < c.n_zi; ++i) {
        auto& z = s.add<ZIAgent>();
        z.rate = c.zi_rate;
        z.clock = &clock;
    }
    for (int i = 0; i < c.n_ft; ++i) s.add<Fundamentalist>(clock).n = c.n_ft;
    for (int i = 0; i < c.n_lmt + c.n_smt; ++i) {
        bool lt = i < c.n_lmt;
        auto& m = s.add<Momentum>(clock, lt);
        m.n = lt ? c.n_lmt : c.n_smt;
        m.beta = lt ? c.beta_long : c.beta_short;
        m.gamma = c.gamma;
    }
    for (int i = 0; i < c.n_mm; ++i) {
        auto& mm = s.add<MechanicalMM>();
        mm.inv_limit = c.mm_inv_limit;
        mm.quote_rate = c.mm_quote_rate;
        mm.edge_max = c.mm_edge;
        mm.cancel_rate = c.mm_cancel_rate;
    }
    return clock;
}
