// Matching engine unit tests and the determinism check. Plain asserts that also run in release builds.
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include "../src/agents.hpp"

static int failures = 0;
#define CHECK(c) do { if (!(c)) { std::fprintf(stderr, "FAIL %s:%d  %s\n", __FILE__, __LINE__, #c); ++failures; } } while (0)

static std::vector<char> slurp(const std::string& path) {
    std::ifstream f(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(f), {}};
}

static std::vector<char> run(uint64_t seed, double minutes, const std::string& path, Qty mm_limit = 5000) {
    {
        Sim s(seed, Time(minutes * 60 * SEC), path);
        PopulationConfig c;
        c.mm_inv_limit = mm_limit;
        add_population(s, c);
        s.run();
    }  // Logger flushes on destruction
    return slurp(path);
}

int main() {
    // Price-time priority: older order at the same price fills first.
    {
        OrderBook b;
        b.submit({1, 10, Side::Buy, 100, 50}, true);
        b.submit({2, 11, Side::Buy, 100, 50}, true);
        auto t = b.submit({3, 12, Side::Sell, 100, 70}, false);
        CHECK(t.size() == 2);
        CHECK(t[0].buyer == 10 && t[0].qty == 50);
        CHECK(t[1].buyer == 11 && t[1].qty == 20);
        CHECK(b.contains(2) && !b.contains(1));
        CHECK(b.depth_at_best(Side::Buy) == 30);
    }
    // Better price beats earlier time; partial fill rests the remainder.
    {
        OrderBook b;
        b.submit({1, 10, Side::Sell, 102, 100}, true);
        b.submit({2, 11, Side::Sell, 101, 100}, true);
        auto t = b.submit({3, 12, Side::Buy, 101, 150}, true);
        CHECK(t.size() == 1 && t[0].seller == 11 && t[0].price == 101 && t[0].qty == 100);
        CHECK(b.best_bid() == 101 && b.best_ask() == 102);
        CHECK(b.depth_at_best(Side::Buy) == 50);
    }
    // Market order sweeps levels; leftover is dropped, not rested.
    {
        OrderBook b;
        b.submit({1, 10, Side::Sell, 101, 100}, true);
        b.submit({2, 10, Side::Sell, 103, 100}, true);
        auto t = b.submit({3, 12, Side::Buy, std::numeric_limits<Price>::max(), 250}, false);
        CHECK(t.size() == 2 && t[1].price == 103);
        CHECK(!b.best_ask() && !b.best_bid());
    }
    // Cancel removes once; the level disappears when empty.
    {
        OrderBook b;
        b.submit({1, 10, Side::Buy, 99, 100}, true);
        CHECK(b.cancel(1).has_value());
        CHECK(!b.cancel(1).has_value());
        CHECK(!b.best_bid());
    }
    // Determinism: same seed -> byte-identical log; different seed -> different log.
    {
        auto a = run(7, 10, "test_a.bin");
        auto b = run(7, 10, "test_b.bin");
        auto c = run(8, 10, "test_c.bin");
        CHECK(!a.empty());
        CHECK(a == b);
        CHECK(a != c);
    }
    // Market maker state machine fires: with a tiny limit, some MM must leave NORMAL.
    {
        auto log = run(3, 30, "test_mm.bin", 300);
        bool stressed = false;
        for (size_t i = 0; i + 38 <= log.size(); i += 38)
            if (log[i + 8] == char(Ev::MMState) && log[i + 22] == 1) stressed = true;  // price field low byte = state
        CHECK(stressed);
    }

    // Fundamental path depends only on the seed, not on which other agents are present (decision D6).
    {
        auto path_for = [](int n_mm) {
            Sim s(5, 120 * SEC, "test_f.bin");
            PopulationConfig c;
            c.n_mm = n_mm;
            MarketClock& clock = add_population(s, c);
            s.run();
            return clock.fundamental;
        };
        auto f1 = path_for(20), f2 = path_for(5);
        CHECK(f1.size() > 100 && f1 == f2);
        CHECK(f1.front() != f1.back());
    }

    // Volatility-driven activity is wired in: eta > 0 changes the run; eta = 0 leaves Gao's model untouched.
    {
        auto run_eta = [](double eta, const char* path) {
            {
                Sim s(9, 10 * 60 * SEC, path);
                PopulationConfig c;
                c.eta = eta;
                add_population(s, c);
                s.run();
            }
            return slurp(path);
        };
        auto base = run(9, 10, "test_e0.bin");
        CHECK(run_eta(0, "test_e1.bin") == base);
        CHECK(run_eta(2, "test_e2.bin") != base);
    }

    // Disposition effect (Odean 1998): loss-averse traders realize gains more readily than losses
    // (PGR > PLR); neutral twins treat gains and losses alike.
    {
        auto odean = [](double la_share, bool la) {
            Sim s(11, 60 * 60 * SEC, "test_d.bin");
            PopulationConfig c;
            c.la_share = la_share;
            add_population(s, c);
            s.run();
            double rg = 0, pg = 0, rl = 0, pl = 0;
            for (auto& a : s.agents())
                if (auto* p = dynamic_cast<const PositionTrader*>(a.get()); p && p->loss_averse == la) {
                    rg += p->realized_gain; pg += p->paper_gain; rl += p->realized_loss; pl += p->paper_loss;
                }
            return std::pair(rg / (rg + pg), rl / (rl + pl));
        };
        auto [la_pgr, la_plr] = odean(1.0, true);
        auto [n_pgr, n_plr] = odean(0.0, false);
        CHECK(la_pgr > 1.2 * la_plr);
        CHECK(n_pgr > 0.8 * n_plr && n_pgr < 1.2 * n_plr);
    }

    // Psychological market maker decision rule (empty book, so mid = 100.00 = 10000 ticks).
    {
        Sim s(1, SEC, "test_p.bin");
        auto& clock = s.add<MarketClock>();
        clock.v_fast = 0.01;  // d = 50 lots * sqrt(0.01 * 60 / 0.1) = 122 points per lot
        auto& mm = s.add<PsychMM>(clock);
        mm.inv_limit = 5000;
        auto set = [&](Qty inv, double x) {  // inventory and target P&L (points per lot)
            mm.inventory = inv;
            mm.cash = x * POINT * double(mm.size) - double(inv) * 10000.0;
            mm.pnl_hist.clear();
        };
        set(4000, 5);    CHECK(mm.exit_reason(s) == 0);  // below the limit: keep quoting
        set(5000, 5);    CHECK(mm.exit_reason(s) == 1);  // profitable at the limit: unload, like mechanical
        set(5000, -300); CHECK(mm.exit_reason(s) == 0);  // deep loss at the limit: hold (break-even effect)
        set(10000, -300); CHECK(mm.exit_reason(s) == 5); // hard cap = 2 x limit
        set(5000, -600); CHECK(mm.exit_reason(s) == 2);  // below -L_pain = -575: capitulate
        set(0, 0);
        mm.pnl_hist.emplace_back(s.now() - 30 * SEC, 200.0);  // lost 200 within 60 s, more than R_pain = 163
        CHECK(mm.exit_reason(s) == 3);
    }

    // Individual pain thresholds: they differ across psychological MMs, are reproducible, and don't
    // touch the MM's own random stream (it matches the mechanical MM with the same id).
    {
        auto mms = [](int type, double spread) {
            Sim s(4, SEC, "test_t.bin");
            PopulationConfig c;
            c.mm_type = type;
            c.pain_spread = spread;
            add_population(s, c);
            std::vector<std::pair<double, uint64_t>> out;  // (L_pain, next random number)
            for (auto& a : s.agents())
                if (auto* m = dynamic_cast<MechanicalMM*>(a.get())) {
                    auto* p = dynamic_cast<PsychMM*>(m);
                    out.emplace_back(p ? p->L_pain : 0.0, Rng(m->rng).g());
                }
            return out;
        };
        auto a = mms(1, 0.3), b = mms(1, 0.3), m = mms(0, 0.3), same = mms(1, 0);
        CHECK(a == b);
        CHECK(a.front().first != a.back().first);
        CHECK(same.front().first == 575 && same.back().first == 575);
        bool streams_match = a.size() == m.size();
        for (size_t i = 0; streams_match && i < a.size(); ++i) streams_match = a[i].second == m[i].second;
        CHECK(streams_match);
    }

    // Sell Algorithm: sells exactly Q, only after its start time, and leaves every other agent's stream alone.
    {
        Sim s(6, 40 * 60 * SEC, "test_s.bin");
        PopulationConfig c;
        c.shock = 1;
        c.shock_Q = 3000;
        add_population(s, c);
        auto& sa = dynamic_cast<SellAlgorithm&>(*s.agents().back());
        sa.start_at = 20 * 60 * SEC;
        s.run();
        CHECK(sa.sold == 3000);
        auto ev = slurp("test_s.bin");
        bool early = false;
        for (size_t i = 0; i + 38 <= ev.size(); i += 38) {
            int64_t t; uint64_t seller;
            std::memcpy(&t, &ev[i], 8);
            std::memcpy(&seller, &ev[i + 14], 8);
            if (ev[i + 8] == char(Ev::Trade) && seller == sa.id && t < sa.start_at) early = true;
        }
        CHECK(!early);
    }

    // Robustness switches reach the agents: suspension length and the loss-averse reference point.
    {
        Sim s(7, SEC, "test_r.bin");
        PopulationConfig c;
        c.set("mm_rest=600");
        c.set("la_ref_last=0.5");
        c.la_share = 1;
        add_population(s, c);
        bool mm = false, pt = false;
        for (auto& a : s.agents()) {
            if (auto* m = dynamic_cast<MechanicalMM*>(a.get())) mm = m->rest == 600 * SEC;
            if (auto* p = dynamic_cast<PositionTrader*>(a.get())) pt = p->ref_last == 0.5;
        }
        CHECK(mm && pt);
    }

        std::printf(failures ? "%d FAILED\n" : "all tests passed\n", failures);
    return failures != 0;
}
