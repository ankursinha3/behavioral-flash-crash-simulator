// Usage: sim [seed=1] [log=run.bin] [hours=6.5] [log mode: lite|full = lite] [key=value overrides...]
// Overrides: see PopulationConfig::set in agents.hpp, e.g. mm_quote_rate=2 mm_edge=8
#include <chrono>
#include <cstdio>
#include <string>
#include "agents.hpp"

int main(int argc, char** argv) {
    uint64_t seed = argc > 1 ? std::stoull(argv[1]) : 1;
    std::string out = argc > 2 ? argv[2] : "run.bin";
    double hours = argc > 3 ? std::stod(argv[3]) : 6.5;
    bool full = argc > 4 && std::string(argv[4]) == "full";
    PopulationConfig cfg;
    for (int i = 5; i < argc; ++i)
        if (!cfg.set(argv[i])) { std::fprintf(stderr, "unknown override: %s\n", argv[i]); return 2; }

    auto t0 = std::chrono::steady_clock::now();
    Sim s(seed, Time(hours * 3600 * SEC), out);
    s.log.full = full;
    add_population(s, cfg);
    s.run();
    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

    std::printf("seed=%llu hours=%.2f trades=%llu last=%.2f wall=%.2fs log=%s\n",
                (unsigned long long)seed, hours, (unsigned long long)s.trade_count(),
                s.last_trade() / 100.0, secs, out.c_str());

    // Market makers: deepest intraday P&L and worst 60 s loss (points per lot), for pain-threshold calibration.
    for (auto& a : s.agents())
        if (auto* m = dynamic_cast<const MechanicalMM*>(a.get()))
            std::printf("mm %u min_pnl=%.2f worst60=%.2f final_pnl=%.2f\n", m->id, m->min_pnl,
                        m->worst_window_loss, m->pnl(s));

    // Position traders by type: Odean's PGR / PLR (disposition effect) and mean holding time.
    for (bool la : {true, false}) {
        double rg = 0, pg = 0, rl = 0, pl = 0, ex = 0, held = 0;
        for (auto& a : s.agents())
            if (auto* p = dynamic_cast<const PositionTrader*>(a.get()); p && p->loss_averse == la) {
                rg += p->realized_gain; pg += p->paper_gain; rl += p->realized_loss; pl += p->paper_loss;
                ex += p->exits; held += double(p->held) / SEC;
            }
        if (ex > 0)
            std::printf("%s traders: PGR=%.3f PLR=%.3f mean_hold=%.1fs exits=%.0f\n", la ? "loss-averse" : "neutral",
                        rg / (rg + pg), rl / (rl + pl), held / ex, ex);
    }
}
