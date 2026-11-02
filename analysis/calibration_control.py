"""Calibration control (research plan): mechanical and psychological market makers must give the same
liquidity in calm markets, so any crash difference comes from behavior under stress.

Usage: python3 analysis/calibration_control.py <n_seeds=20> [extra key=value overrides...]
Runs both market maker types on the same seeds with the calibrated baseline and no shock, then compares
median spread, top-of-book depth, market maker quoting share and daily volatility. Medians, because one
endogenous crash day can dominate a mean.
"""
import os, subprocess, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from stylized_facts import DT, NONE, analyse

ROOT = os.path.join(os.path.dirname(__file__), "..")
SIM = os.path.join(ROOT, "build", "sim")
BASE = open(os.path.join(ROOT, "configs", "baseline.args")).read().split()
DEPTH, MMSTATE = 7, 5
REASONS = {1: "inventory limit", 2: "pain level", 3: "pain rate", 4: "both pain", 5: "hard cap"}


def liquidity(path):
    ev = np.fromfile(path, dtype=DT)
    d = ev[ev["type"] == DEPTH]
    exits = ev[(ev["type"] == MMSTATE) & (ev["price"] == 1)]
    m = analyse(path)
    return {
        "spread_ticks": m["mean_spread_ticks"],
        "depth_at_best": float((d["price"] + d["qty"]).mean() / 2),
        "mm_quoting_share": m["mm_quoting_share"],
        "daily_vol_%": m["daily_vol_%"],
        "exits": {r: int((exits["id"] == r).sum()) for r in REASONS},
    }


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    extra = sys.argv[2:]
    res = {0: [], 1: []}
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(1, n + 1):
            for t in (0, 1):
                log = os.path.join(tmp, f"{t}_{seed}.bin")
                subprocess.run([SIM, str(seed), log, "6.5", "lite", *BASE, f"mm_type={t}", *extra],
                               check=True, capture_output=True)
                res[t].append(liquidity(log))
    print(f"{'metric':18s} {'mechanical':>11s} {'psych':>11s} {'diff %':>8s}")
    for k in ("spread_ticks", "depth_at_best", "mm_quoting_share", "daily_vol_%"):
        a = np.array([r[k] for r in res[0]]); b = np.array([r[k] for r in res[1]])
        ma, mb = np.median(a), np.median(b)
        print(f"{k:18s} {ma:11.4g} {mb:11.4g} {100 * (mb - ma) / ma:+8.1f}")
    for t, name in ((0, "mechanical"), (1, "psych")):
        tot = {REASONS[r]: sum(x["exits"][r] for x in res[t]) for r in REASONS}
        print(f"{name} withdrawals per day by reason: " +
              ", ".join(f"{k} {v / n:.2f}" for k, v in tot.items() if v))


if __name__ == "__main__":
    main()
