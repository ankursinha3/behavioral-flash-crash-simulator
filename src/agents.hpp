// Baseline agents after Gao et al. (2024): zero-intelligence, fundamentalist, momentum, mechanical market maker.
// Per-step probabilities from Gao's 100 ms steps are converted to Poisson rates: rate = -ln(1 - p) / 0.1 s.
#pragma once
#include <deque>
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
    uint64_t steps = 0;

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
        if (++steps % 10 == 0)  // once a second: resting quantity at the best bid and ask
            s.log.write(s.now(), Ev::Depth, Side::Buy, id, 0, s.book.depth_at_best(Side::Buy),
                        s.book.depth_at_best(Side::Sell));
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
    // Price protection (decided with Ankur, 3 Nov): unload orders trade no worse than this fraction from the
    // mid at the moment unloading began (arrival price), like a real execution algorithm's price band.
    // A band around the current mid never binds: in an empty book the mid follows the falling last trade.
    // 0 = unprotected market orders (Gao's original).
    double unload_band = 0.01;
    double arrival_mid = 0;

    State state = Normal;
    Qty inventory = 0;
    std::vector<uint64_t> orders;  // ids of quotes that may still be resting

    // P&L in points per 100-unit lot (cash + inventory marked at mid), and its recent history.
    // Stats feed the pain-threshold calibration: deepest intraday P&L and worst loss over pnl_window.
    double cash = 0;  // ticks * qty
    Time pnl_window = 60 * SEC;
    std::deque<std::pair<Time, double>> pnl_hist;
    double min_pnl = 0, worst_window_loss = 0;

    double pnl(const Sim& s) const { return (cash + double(inventory) * s.mid()) / (POINT * double(size)); }

    // Updates history; returns P&L change over the last pnl_window (negative = loss).
    double track_pnl(const Sim& s) {
        double p = pnl(s);
        pnl_hist.emplace_back(s.now(), p);
        while (pnl_hist.front().first < s.now() - pnl_window) pnl_hist.pop_front();
        double change = p - pnl_hist.front().second;
        min_pnl = std::min(min_pnl, p);
        worst_window_loss = std::min(worst_window_loss, change);
        return change;
    }

    // Why to leave NORMAL now (0 = stay). Logged in the MMState record's id field:
    // 1 inventory limit, 2 pain level, 3 pain rate, 4 both pain triggers, 5 hard cap.
    virtual int exit_reason(Sim& s) {
        track_pnl(s);
        return std::abs(inventory) >= inv_limit ? 1 : 0;
    }
    // Inventory at which a fill should trigger an immediate re-check instead of waiting for the next quote.
    virtual Qty wake_threshold() const { return inv_limit; }

    void start(Sim& s) override { s.wakeup(id, s.now() + rng.exp_ns(quote_rate)); }

    void enter(Sim& s, State next, int reason = 0) {
        state = next;
        s.log.write(s.now(), Ev::MMState, Side::Buy, id, uint64_t(reason), next, inventory);
        if (next == Stressed) {
            arrival_mid = s.mid();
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
            if (int why = exit_reason(s)) {
                enter(s, Stressed, why);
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
            if (can_hit) {
                std::optional<Price> worst;
                if (unload_band > 0) {
                    double m = arrival_mid * (side == Side::Sell ? 1 - unload_band : 1 + unload_band);
                    worst = side == Side::Sell ? Price(std::ceil(m)) : Price(std::floor(m));
                }
                s.market(id, side, std::min(size, std::abs(inventory) - inv_safe), worst);
            }
            s.wakeup(id, s.now() + unload_interval);  // empty or out-of-band book: wait and retry
            return;
        }
        case Suspended:
            enter(s, Normal);
            s.wakeup(id, s.now());
            return;
        }
    }

    void on_fill(Sim& s, Side side, Price px, Qty q) override {
        inventory += side == Side::Buy ? q : -q;
        cash += (side == Side::Buy ? -1.0 : 1.0) * double(px) * double(q);
        if (state == Normal && std::abs(inventory) >= wake_threshold()) s.wakeup(id, s.now());
    }
};

// Psychological market maker (decision D3, Phase 5). Identical to the mechanical one except when it leaves:
//  - At the inventory limit it compares "unload now" (lock in today's P&L x) with "hold" (a 50/50 swing of +-d
//    over tau), using the prospect value v. Profitable: concave v, unloads like the mechanical MM.
//    Losing: convex v, keeps absorbing to get back to even (break-even effect), up to a hard cap.
//  - Pain triggers, either one: P&L below -L_pain, or a loss larger than R_pain over pnl_window.
// Reference point = P&L at session start (0), kept after suspensions (decided with Ankur, 2 Nov).
struct PsychMM : MechanicalMM {
    const MarketClock& clock;
    double L_pain = 575, R_pain = 163;  // points per lot: 5th percentile of mechanical MM-day drawdowns (400 MM-days)
    double tau = 60;                  // seconds: horizon of the hold-or-unload comparison
    double cap_mult = 2;              // hard cap = cap_mult * inv_limit
    double alpha = 0.88, lambda = 2.25;

    explicit PsychMM(const MarketClock& c) : clock(c) {}

    double v(double x) const { return x >= 0 ? std::pow(x, alpha) : -lambda * std::pow(-x, alpha); }
    Qty cap() const { return Qty(cap_mult * double(inv_limit)); }
    Qty wake_threshold() const override { return cap(); }

    int exit_reason(Sim& s) override {
        double change = track_pnl(s), x = pnl(s);
        bool level = x < -L_pain, rate = change < -R_pain;
        if (level || rate) return level && rate ? 4 : level ? 2 : 3;
        Qty inv = std::abs(inventory);
        if (inv >= cap()) return 5;
        if (inv < inv_limit) return 0;
        double d = double(inv) / double(size) * std::sqrt(clock.v_fast * tau / 0.1);  // clock variance is per 100 ms
        return 0.5 * v(x + d) + 0.5 * v(x - d) > v(x) ? 0 : 1;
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

// Position trader (Phase 4): holds one position of `size` at a time, entered at random (market order).
// Exit is reviewed on a Poisson clock. Neutral twin: exits with constant probability p_exit per review.
// Loss-averse (decision D2): reference point = purchase price (VWAP of entry fills); exit propensity
// p_exit * exp(k * (v(g) - [v(g+d) + v(g-d)] / 2)), comparing "sell now" with "hold one more review",
// where g = paper gain per unit in points, d = expected price move over one review, v = prospect value.
// Both types draw the same random numbers per decision, so the only difference between conditions is the exit rule.
struct PositionTrader : Agent {
    const MarketClock& clock;
    bool loss_averse;
    double enter_rate = 1.0 / 300, review_rate = 1.0 / 30;  // per second
    double p_exit = 0.1, k = 10;
    double alpha = 0.88, lambda = 2.25;  // Tversky & Kahneman (1992)
    // Robustness: reference = (1 - ref_last) * purchase price + ref_last * mid at the previous review
    // (Baucells, Weber & Welfens 2011: first and last price both matter). 0 = purchase price (D2).
    double ref_last = 0;
    double last_mid = 0;
    Qty size = 100;

    Qty position = 0;
    double cost = 0;  // sum of entry fill price * qty, in ticks
    Time opened = 0;
    // Odean (1998) counts at each review: realized / paper gains and losses
    uint64_t realized_gain = 0, paper_gain = 0, realized_loss = 0, paper_loss = 0, exits = 0;
    Time held = 0;

    PositionTrader(const MarketClock& c, bool la) : clock(c), loss_averse(la) {}

    double v(double x) const { return x >= 0 ? std::pow(x, alpha) : -lambda * std::pow(-x, alpha); }

    double exit_probability(double g, double d) const {
        if (!loss_averse) return p_exit;
        return std::min(1.0, p_exit * std::exp(k * (v(g) - 0.5 * v(g + d) - 0.5 * v(g - d))));
    }

    void start(Sim& s) override { s.wakeup(id, s.now() + rng.exp_ns(enter_rate)); }

    void on_wakeup(Sim& s) override {
        if (position == 0) {
            s.market(id, rng.coin() ? Side::Buy : Side::Sell, size);
            opened = s.now();
        } else {
            Qty q = std::abs(position);
            double ref = (1 - ref_last) * cost / double(q) + ref_last * (last_mid > 0 ? last_mid : cost / double(q));
            double g = (s.mid() - ref) / POINT * (position > 0 ? 1 : -1);
            last_mid = s.mid();
            double d = std::sqrt(clock.v_fast / review_rate / 0.1);  // clock variance is per 100 ms step
            bool sell = rng.uniform() < exit_probability(g, d);
            if (g > 0) ++(sell ? realized_gain : paper_gain);
            if (g < 0) ++(sell ? realized_loss : paper_loss);
            if (sell) {
                s.market(id, position > 0 ? Side::Sell : Side::Buy, q);
                if (position == 0) { ++exits; held += s.now() - opened; last_mid = 0; }
            }
        }
        s.wakeup(id, s.now() + rng.exp_ns(position == 0 ? enter_rate : review_rate));
    }

    void on_fill(Sim&, Side side, Price px, Qty q) override {
        Qty signed_q = side == Side::Buy ? q : -q;
        bool entering = position == 0 || (position > 0) == (signed_q > 0);
        if (entering) cost += double(px) * double(q);
        else cost *= double(std::abs(position) - q) / double(std::abs(position));  // keep VWAP of what remains
        position += signed_q;
        if (position == 0) cost = 0;
    }
};

// Spiking trader (Gao et al. Appendix D; decision D7): background price shocks. Activates at rate
// spike_rate per second (Gao: 0.005 per 100 ms step), then sends n_orders market orders of `size` in one
// random direction, one per 100 ms.
struct SpikingTrader : Agent {
    double spike_rate = 0.0501;
    int n_orders = 4, left = 0;
    Qty size = 100;
    Side side = Side::Buy;

    void start(Sim& s) override { s.wakeup(id, s.now() + rng.exp_ns(spike_rate)); }

    void on_wakeup(Sim& s) override {
        if (left == 0) { left = n_orders; side = rng.coin() ? Side::Buy : Side::Sell; }
        s.market(id, side, size);
        s.wakeup(id, --left > 0 ? s.now() + SEC / 10 : s.now() + rng.exp_ns(spike_rate));
    }
};

// Sell Algorithm (Gao's institutional trader, after the 6 May 2010 sell program): from `start`, every
// `interval` it sends a market sell of r x the previous minute's traded volume x interval / 60 s,
// ignoring price and time, until it has sold Q. Shock strength is swept through r (decided with Ankur,
// 3 Nov): 0.25 (a 2010-like program) and 1.0 (strong enough to fill mechanical MMs' inventory).
// Q = 100,000 for both levels, so they differ only in rate; at 9% (Gao's value) the market absorbs it.
struct SellAlgorithm : Agent {
    Time start_at = 5 * 3600 * SEC, interval = 12 * SEC;  // 14:30 in a 9:30 session (Gao)
    double r = 0.09;                                       // Gao / SEC-CFTC: 9% of volume
    Qty Q = 100000, sold = 0;
    std::deque<std::pair<Time, Qty>> vol_hist;             // (time, cumulative market volume)

    void start(Sim& s) override { s.wakeup(id, start_at - 60 * SEC); }  // one minute early to measure volume

    void on_wakeup(Sim& s) override {
        vol_hist.emplace_back(s.now(), s.volume());
        while (vol_hist.front().first < s.now() - 60 * SEC) vol_hist.pop_front();
        if (s.now() >= start_at && sold < Q) {
            double last_minute = double(s.volume() - vol_hist.front().second);
            Qty q = std::min(Q - sold, std::max<Qty>(100, Qty(r * last_minute * double(interval) / (60.0 * SEC))));
            s.market(id, Side::Sell, q);
        }
        if (sold < Q) s.wakeup(id, s.now() + interval);
    }

    void on_fill(Sim&, Side, Price, Qty q) override { sold += q; }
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
    // Phase 4: pool of position traders; la_share of them loss-averse, the rest neutral twins
    int n_pos = 60;
    double la_share = 0, pos_enter_rate = 1.0 / 300, pos_review_rate = 1.0 / 30;
    // Calibrated on the Phase 3 baseline: PGR/PLR = 1.58 (Odean 1998: 14.8% / 9.8% = 1.51), and the neutral
    // exit rate is set so both types hold positions about 300 s on average (306 s vs 298 s at 0.1).
    double la_p_exit = 0.07, neutral_p_exit = 0.098, la_k = 4.5;
    // Phase 5: market maker type (0 mechanical, 1 psychological) and its pain thresholds
    int mm_type = 0;
    double L_pain = 575, R_pain = 163, mm_tau = 60, cap_mult = 2;
    double pain_spread = 0.3;  // each PsychMM's thresholds = median * exp(pain_spread * z); 0 = identical
    double mm_rest = 1200;      // seconds suspended (Gao: 20 min); robustness only
    double la_ref_last = 0;     // loss-averse reference point weight on last price; robustness only
    double unload_band = 0.01;  // both MM types: unload no worse than 1% from arrival mid; 0 = unprotected
    // Phase 6: background spiking traders (D7) and shock = 1 adds the Sell Algorithm
    int n_spike = 0, spike_orders = 4;
    double spike_size = 100;
    int shock = 0;
    double shock_Q = 100000, shock_r = 0.25;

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
        else if (k == "n_pos") n_pos = int(v);
        else if (k == "la_share") la_share = v;
        else if (k == "pos_enter_rate") pos_enter_rate = v;
        else if (k == "pos_review_rate") pos_review_rate = v;
        else if (k == "la_p_exit") la_p_exit = v;
        else if (k == "neutral_p_exit") neutral_p_exit = v;
        else if (k == "la_k") la_k = v;
        else if (k == "mm_type") mm_type = int(v);
        else if (k == "L_pain") L_pain = v;
        else if (k == "R_pain") R_pain = v;
        else if (k == "mm_tau") mm_tau = v;
        else if (k == "cap_mult") cap_mult = v;
        else if (k == "pain_spread") pain_spread = v;
        else if (k == "unload_band") unload_band = v;
        else if (k == "mm_rest") mm_rest = v;
        else if (k == "la_ref_last") la_ref_last = v;
        else if (k == "shock") shock = int(v);
        else if (k == "n_spike") n_spike = int(v);
        else if (k == "spike_orders") spike_orders = int(v);
        else if (k == "spike_size") spike_size = v;
        else if (k == "shock_Q") shock_Q = v;
        else if (k == "shock_r") shock_r = v;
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
        MechanicalMM* m;
        if (c.mm_type == 1) {
            auto& p = s.add<PsychMM>(clock);
            // Draw from a separate generator derived from the MM's seed, so its trading random stream stays
            // identical to the mechanical MM with the same id (common random numbers across mm_type).
            Rng draw(splitmix64(Rng(p.rng).g() ^ 0x9A1F7E5Dull));
            p.L_pain = c.L_pain * std::exp(c.pain_spread * draw.normal());
            p.R_pain = c.R_pain * std::exp(c.pain_spread * draw.normal());
            p.tau = c.mm_tau;
            p.cap_mult = c.cap_mult;
            m = &p;
        } else {
            m = &s.add<MechanicalMM>();
        }
        auto& mm = *m;
        mm.inv_limit = c.mm_inv_limit;
        mm.quote_rate = c.mm_quote_rate;
        mm.edge_max = c.mm_edge;
        mm.cancel_rate = c.mm_cancel_rate;
        mm.unload_band = c.unload_band;
        mm.rest = Time(c.mm_rest * SEC);
    }
    int n_la = int(std::lround(c.la_share * c.n_pos));
    for (int i = 0; i < c.n_pos; ++i) {
        auto& p = s.add<PositionTrader>(clock, i < n_la);
        p.enter_rate = c.pos_enter_rate;
        p.review_rate = c.pos_review_rate;
        p.p_exit = p.loss_averse ? c.la_p_exit : c.neutral_p_exit;
        p.k = c.la_k;
        p.ref_last = c.la_ref_last;
    }
    for (int i = 0; i < c.n_spike; ++i) {  // after the baseline agents, so their ids and streams don't change
        auto& sp = s.add<SpikingTrader>();
        sp.n_orders = c.spike_orders;
        sp.size = Qty(c.spike_size);
    }
    if (c.shock == 1) {  // added last, so every other agent keeps its id and random stream
        auto& sa = s.add<SellAlgorithm>();
        sa.Q = Qty(c.shock_Q);
        sa.r = c.shock_r;
    }
    return clock;
}
