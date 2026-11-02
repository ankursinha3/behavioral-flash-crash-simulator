// Usage: sim [seed=1] [log=run.bin] [hours=6.5]
#include <chrono>
#include <cstdio>
#include <string>
#include "agents.hpp"

int main(int argc, char** argv) {
    uint64_t seed = argc > 1 ? std::stoull(argv[1]) : 1;
    std::string out = argc > 2 ? argv[2] : "run.bin";
    double hours = argc > 3 ? std::stod(argv[3]) : 6.5;

    auto t0 = std::chrono::steady_clock::now();
    Sim s(seed, Time(hours * 3600 * SEC), out);
    add_baseline_agents(s);
    s.run();
    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

    std::printf("seed=%llu hours=%.2f trades=%llu last=%.2f wall=%.2fs log=%s\n",
                (unsigned long long)seed, hours, (unsigned long long)s.trade_count(),
                s.last_trade() / 100.0, secs, out.c_str());
}
