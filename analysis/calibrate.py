"""Automated baseline calibration: random search, then local refinement around the best points.

Usage: python3 analysis/calibrate.py [n_random=150] [n_refine=60] [hours=3] [seeds_per_point=3]
Writes calibration_results.csv and prints the best parameter sets.

Score = median over seeds of sum(((moment - target) / tolerance)^2), like Gao et al.'s stylized-facts distance.
TARGETS are provisional values for 1-second returns of a liquid index future, taken from the shape of
Gao et al. (2024) Figures 1-2 and the usual stylized-facts literature; replace them when you have real data.
"""
import csv, math, os, random, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from stylized_facts import analyse

SIM = os.path.join(os.path.dirname(__file__), "..", "build", "sim")

# moment: (target, tolerance)
TARGETS = {
    "daily_vol_%": (1.0, 0.4),
    "hill_tail_index": (3.0, 0.7),
    "log_kurtosis": (math.log10(20), 0.5),
    "acf_r_30": (0.0, 0.02), "acf_r_60": (0.0, 0.02), "acf_r_90": (0.0, 0.02),
    "acf_r2_lag1": (0.25, 0.10),
    "acf_r2_30": (0.08, 0.04), "acf_r2_60": (0.05, 0.03), "acf_r2_90": (0.04, 0.03),
    # Not a stylized fact but a validity constraint: market makers must mostly be quoting.
    # Without it the search "wins" by keeping them suspended ~90% of the day.
    "mm_quoting_share": (0.95, 0.05),
}

# parameter: (low, high), sampled log-uniformly
SPACE = {
    "mm_quote_rate": (0.3, 11), "mm_cancel_rate": (0.3, 5), "mm_edge": (2, 25), "mm_inv_limit": (1500, 10000),
    "gamma": (3, 300), "beta_long": (0.05, 2), "beta_short": (0.05, 1),
    "zi_rate": (0.05, 0.6), "fund_sigma": (0.2, 1.5),
    "eta": (0.3, 4), "tau_fast": (10, 600),  # volatility-driven activity
}


def score_run(args):
    params, seed, hours = args
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "r.bin")
        over = [f"{k}={v:.6g}" for k, v in params.items()]
        try:
            subprocess.run([SIM, str(seed), log, str(hours), "lite", *over], check=True, capture_output=True, timeout=120)
            m = analyse(log)
        except Exception:
            return 1e6
    if not all(math.isfinite(v) for v in m.values() if isinstance(v, float)) or m["price_min"] < 80 or m["price_max"] > 120:
        return 1e4  # blew up
    m["log_kurtosis"] = math.log10(max(m["excess_kurtosis"], 0) + 3)
    return sum(((m[k] - t) / tol) ** 2 for k, (t, tol) in TARGETS.items())


def evaluate(pool, params, hours, seeds):
    scores = sorted(pool.map(score_run, [(params, s, hours) for s in seeds]))
    return scores[len(scores) // 2]


def sample(rng):
    return {k: math.exp(rng.uniform(math.log(lo), math.log(hi))) for k, (lo, hi) in SPACE.items()}


def perturb(rng, p, scale=0.25):
    out = {}
    for k, (lo, hi) in SPACE.items():
        v = math.exp(math.log(p[k]) + rng.gauss(0, scale))
        out[k] = min(hi, max(lo, v))
    return out


def main():
    n_random = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    n_refine = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    hours = float(sys.argv[3]) if len(sys.argv) > 3 else 3
    n_seeds = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    rng = random.Random(2026)
    seeds = list(range(1001, 1001 + n_seeds))  # calibration seeds, kept separate from experiment seeds
    results = []
    with ProcessPoolExecutor() as pool:
        for i in range(n_random + n_refine):
            if i < n_random:
                p = sample(rng)
            else:
                top = sorted(results, key=lambda r: r[0])[:5]
                p = perturb(rng, rng.choice(top)[1])
            s = evaluate(pool, p, hours, seeds)
            results.append((s, p))
            best = min(results, key=lambda r: r[0])[0]
            print(f"{i + 1:4d}  score={s:10.2f}  best={best:10.2f}", flush=True)

    results.sort(key=lambda r: r[0])
    with open("calibration_results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["score", *SPACE])
        for s, p in results:
            w.writerow([f"{s:.4f}", *(f"{p[k]:.6g}" for k in SPACE)])
    print("\nbest parameter sets:")
    for s, p in results[:5]:
        print(f"{s:8.2f}  " + " ".join(f"{k}={v:.4g}" for k, v in p.items()))


if __name__ == "__main__":
    main()
