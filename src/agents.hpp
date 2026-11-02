// Phase 2 agents: zero-intelligence noise trader and mechanical market maker (Gao et al. 2024).
// Per-step probabilities from Gao's 100 ms steps are converted to Poisson rates: rate = -ln(1 - p) / 0.1 s.
#pragma once
#include "sim.hpp"

// Zero-intelligence trader (decision D4): random side; limit order at a log-normal distance from mid,
// or a market order with probability rho / (1 + rho).
struct ZIAgent : Agent {
    double rate = 0.114;           // orders per second (Gao: theta = sigma_NT / N_NT = 0.34 / 30 per step)
    double rho = 0.2;              // market : limit ratio (Gao)
    double mu = 1.93, sigma = 0.3; // log-normal distance from mid, in ticks (Gao App. C; units unconfirmed)
    double cancel_rate = 0.050;    // per second (Gao: 0.005 per step)
    Qty size = 100;

    void start(Sim& s) override { s.wakeup(id, s.now() + rng.exp_ns(rate)); }

    void on_wakeup(Sim& s) override {
        Side side = rng.coin() ? Side::Buy : Side::Sell;
        if (rng.uniform() < rho / (1.0 + rho)) {
            s.market(id, side, size);
        } else {
            double m = s.mid();
            Price d = std::max<Price>(1, std::llround(std::exp(mu + sigma * rng.normal())));
            Price px = side == Side::Buy ? Price(std::floor(m)) - d : Price(std::ceil(m)) + d;
            s.limit(id, side, px, size, rng.exp_ns(cancel_rate));
        }
        s.wakeup(id, s.now() + rng.exp_ns(rate));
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

// Phase 2 baseline population (Gao et al. counts): 30 zero-intelligence traders, 20 market makers.
inline void add_baseline_agents(Sim& s, int n_zi = 30, int n_mm = 20, Qty mm_inv_limit = 5000) {
    for (int i = 0; i < n_zi; ++i) s.add<ZIAgent>();
    for (int i = 0; i < n_mm; ++i) s.add<MechanicalMM>().inv_limit = mm_inv_limit;
}
