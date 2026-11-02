"""No-shock pilot (decision D7) and sigma_ref calibration.

Usage: python3 analysis/pilot.py [n_seeds=100] [workers=os.cpu_count()] [extra key=value overrides...]
Runs the control condition (mechanical MMs, 0% loss-averse, no shock) on seeds 5001..5000+n, which are kept
apart from the experiment seeds. Freezes sigma_ref (robust SD of 10-minute log returns, pooled) into
configs/sigma_ref.txt, then counts crashes per day under Definition A (k = 2, 3, 4) and Definition B.
Decision rule (D7): if crashes per day < 1 under A (k=3) or B, spiking traders join every condition.
"""
import os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import crashes
from stylized_facts import DT

ROOT = os.path.join(os.path.dirname(__file__), "..")
SIM = os.path.join(ROOT, "build", "sim")
BASE = open(os.path.join(ROOT, "configs", "baseline.args")).read().split()
CONTROL = ["mm_type=0", "la_share=0", "shock=0", *sys.argv[3:]]


def run(seed):
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "r.bin")
        subprocess.run([SIM, str(seed), log, "6.5", "lite", *BASE, *CONTROL], check=True, capture_output=True)
        ev = np.fromfile(log, dtype=DT)
        mid, spread, depth = crashes.series(ev)
        return mid, spread, depth, crashes.detect_B(ev)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else os.cpu_count()
    with ProcessPoolExecutor(workers) as pool:
        days = list(pool.map(run, range(5001, 5001 + n)))

    sigma = crashes.robust_sigma(np.concatenate([crashes.window_returns(d[0]) for d in days]))
    with open(crashes.SIGMA_FILE, "w") as f:
        f.write(f"{sigma:.8g}  # robust SD of 10-minute log returns, control condition, {n} pilot days\n")
    print(f"sigma_ref = {sigma:.6g} ({100 * sigma:.3f}% per 10 minutes), saved to configs/sigma_ref.txt")

    for k in (2, 3, 4):
        ev = [crashes.detect_A(m, s, d, sigma, k) for m, s, d, _ in days]
        cr = [[e for e in day if e["kind"] == "crash"] for day in ev]
        fl = [[e for e in day if e["kind"] == "flare"] for day in ev]
        flash = [[e for e in day if e["flash"]] for day in cr]
        depths = [e["depth_%"] for day in cr for e in day]
        print(f"A k={k}: crashes/day {np.mean([len(x) for x in cr]):.2f} (flash {np.mean([len(x) for x in flash]):.2f}), "
              f"flares/day {np.mean([len(x) for x in fl]):.2f}, median crash depth "
              f"{np.median(depths) if depths else float('nan'):.2f}%")
    b = [day[3] for day in days]
    print(f"B: events/day {np.mean([len(x) for x in b]):.3f} "
          f"(crashes {np.mean([sum(e['kind'] == 'crash' for e in x) for x in b]):.3f})")


if __name__ == "__main__":
    main()
