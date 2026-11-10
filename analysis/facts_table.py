"""Stylized facts of the experimental control market (mechanical MMs, no shock), for Table 1.
Usage: python3 analysis/facts_table.py [n_seeds=100] [extra key=value overrides...]   seeds 5001+ (pilot seeds)"""
import os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from stylized_facts import analyse
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE = open(os.path.join(ROOT, "configs", "baseline.args")).read().split()
EXTRA = [a for a in sys.argv[2:]]


def day(seed):
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "r.bin")
        subprocess.run([os.path.join(ROOT, "build", "sim"), str(seed), log, "6.5", "lite", *BASE,
                        "mm_type=0", "la_share=0", "shock=0", *EXTRA], check=True, capture_output=True)
        return analyse(log)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    with ProcessPoolExecutor() as pool:
        R = list(pool.map(day, range(5001, 5001 + n)))
    gates = [k for k in R[0] if k.startswith("gate_")]
    for k in ("daily_vol_%", "hill_tail_index", "excess_kurtosis", "acf_r_30", "acf_r_60", "acf_r_90",
              "acf_r2_lag1", "acf_r2_30", "acf_r2_90", "mm_quoting_share", "mean_spread_ticks"):
        x = np.array([r[k] for r in R], float)
        print(f"{k:20s} median {np.median(x):9.4g}   IQR [{np.percentile(x, 25):.4g}, {np.percentile(x, 75):.4g}]")
    for g in gates:
        print(f"{g:20s} passes {sum(bool(r[g]) for r in R)}/{n}")
    print(f"all gates            passes {sum(all(r[g] for g in gates) for r in R)}/{n}")
