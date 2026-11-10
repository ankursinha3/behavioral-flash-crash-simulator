"""When do market makers leave, relative to crashes? Direct test of the synchronized-withdrawal reading.

For each crash episode (Definition A, k = 3, merged) on days with 0% loss-averse traders it records, from the
market-maker state log: how many of the 20 MMs were quoting (NORMAL) at the crash start and at its low, and how many
distinct MMs withdrew (entered STRESSED) between start and low, by reason. Per day it also records the largest
number of distinct MMs that withdrew on the rate trigger within any 60 s window.

Usage: python3 analysis/exit_timing.py run [n_seeds=300] [workers]     results/timing/<cell>/<seed>.json, resumable
       python3 analysis/exit_timing.py report                            results/timing/report.md
       python3 analysis/exit_timing.py --selftest
"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import crashes
from stylized_facts import DT, MMSTATE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SIM = os.path.join(ROOT, "build", "sim")
FIRST_SEED = 10001
CELLS = [(m, sh) for m in (0, 1) for sh in (0.0, 1.0)]
REASON = {1: "limit", 2: "level", 3: "rate", 4: "rate", 5: "cap"}  # 4 = level and rate together


def mm_table(ev):
    """State changes as arrays: time (s), agent, new state, reason."""
    m = ev[ev["type"] == MMSTATE]
    return m["t"] / 1e9, m["agent"].astype(int), m["price"].astype(int), m["id"].astype(int)


def quoting_at(t, agent, state, when, n_mm):
    """Number of MMs in NORMAL (state 0) at time `when`; all start in NORMAL."""
    last = {}
    for ti, a, s in zip(t, agent, state):
        if ti > when:
            break
        last[a] = s
    return n_mm - sum(s != 0 for s in last.values())


def episode_stats(t, agent, state, reason, e, n_mm=20):
    a, b = e["t_start"], e["t_extreme"]
    sel = (state == 1) & (t >= a) & (t <= b)
    out = {"depth_%": float(e["depth_%"]), "flash": bool(e["flash"]), "speed_s": e["speed_s"],
           "quoting_start": quoting_at(t, agent, state, a, n_mm), "quoting_low": quoting_at(t, agent, state, b, n_mm),
           "withdrew": len(set(agent[sel]))}
    for r in ("limit", "level", "rate", "cap"):
        out["withdrew_" + r] = len({x for x, c in zip(agent[sel], reason[sel]) if REASON.get(c) == r})
    return out


def max_rate_cluster(t, agent, state, reason, window=60.0):
    """Largest number of distinct MMs entering STRESSED on the rate trigger within any `window` seconds."""
    sel = (state == 1) & np.isin(reason, (3, 4))
    ts, ag = t[sel], agent[sel]
    best = 0
    for i in range(len(ts)):
        best = max(best, len(set(ag[(ts >= ts[i]) & (ts < ts[i] + window)])))
    return best


def one_day(m, sh, seed, path):
    base = open(os.path.join(ROOT, "configs", "baseline.args")).read().split()
    shock = ["shock=1", f"shock_r={sh}"] if sh > 0 else ["shock=0"]
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "r.bin")
        subprocess.run([SIM, str(seed), log, "6.5", "lite", *base, f"mm_type={m}", "la_share=0", *shock],
                       check=True, capture_output=True)
        ev = np.fromfile(log, dtype=DT)
    mid, spread, depth = crashes.series(ev)
    eps = crashes.merge_events(crashes.detect_A(mid, spread, depth, crashes.sigma_ref(), 3))
    t, agent, state, reason = mm_table(ev)
    rec = {"mm_type": m, "shock_r": sh, "seed": seed,
           "max_rate_cluster_60s": max_rate_cluster(t, agent, state, reason),
           "crashes": [episode_stats(t, agent, state, reason, e) for e in eps if e["kind"] == "crash"]}
    with open(path + ".tmp", "w") as f:
        json.dump(rec, f, default=lambda x: x.item() if hasattr(x, "item") else x)
    os.replace(path + ".tmp", path)


def run(n, workers):
    todo = []
    for m, sh in CELLS:
        d = os.path.join(ROOT, "results", "timing", f"mm{m}_sh{sh:g}")
        os.makedirs(d, exist_ok=True)
        todo += [(m, sh, s, p) for s in range(FIRST_SEED, FIRST_SEED + n)
                 if not os.path.exists(p := os.path.join(d, f"{s}.json"))]
    print(f"running {len(todo)} days on {workers} workers", flush=True)
    with ProcessPoolExecutor(workers) as pool:
        for i, _ in enumerate(pool.map(one_day, *zip(*todo)), 1) if todo else ():
            if i % 100 == 0 or i == len(todo):
                print(f"{i}/{len(todo)}", flush=True)


def report():
    import pandas as pd
    days, eps = [], []
    for m, sh in CELLS:
        d = os.path.join(ROOT, "results", "timing", f"mm{m}_sh{sh:g}")
        for fn in sorted(os.listdir(d)):
            if fn.endswith(".json"):
                r = json.load(open(os.path.join(d, fn)))
                days.append({k: r[k] for k in ("mm_type", "shock_r", "seed", "max_rate_cluster_60s")})
                eps += [{"mm_type": m, "shock_r": sh, "seed": r["seed"], **c} for c in r["crashes"]]
    D, E = pd.DataFrame(days), pd.DataFrame(eps)
    E["size"] = np.where(E["depth_%"] <= -1, "deep (>1%)", "shallow")
    # shortcut: withdrew, withdrew_level count a market maker that is below its level threshold and re-exits the
    # instant its suspension ends, so they are not reported; rate withdrawals (reasons 3 and 4) are unaffected.
    g = E.groupby(["shock_r", "mm_type", "size"])
    T = g.agg(crashes=("depth_%", "size"), quoting_start=("quoting_start", "mean"), quoting_start_median=("quoting_start", "median"),
              quoting_low=("quoting_low", "mean"), by_rate=("withdrew_rate", "mean")).round(2)
    n = D.groupby(["mm_type", "shock_r"]).size().min()
    lines = [f"# Market-maker withdrawals during crashes ({n} days per cell, 0% loss-averse)\n",
             "Means per crash episode; 20 market makers. by_rate = distinct MMs entering STRESSED on the rate trigger "
             "(alone or together with the level trigger) between crash start and low.\n",
             T.reset_index().to_markdown(index=False), ""]
    P = E[E.mm_type == 1]
    rng = np.random.default_rng(3)
    for sh, e in P.groupby("shock_r"):
        rho = e[["depth_%", "withdrew_rate"]].corr(method="spearman").iloc[0, 1]
        seeds = e.seed.unique()
        bs = []
        for _ in range(1000):  # seed-cluster bootstrap of the deep-minus-shallow difference in rate withdrawals
            b = pd.concat([e[e.seed == s] for s in rng.choice(seeds, len(seeds))])
            bs.append(b[b["size"] != "shallow"].withdrew_rate.mean() - b[b["size"] == "shallow"].withdrew_rate.mean())
        deep = e[e["size"] != "shallow"]
        diff = deep.withdrew_rate.mean() - e[e["size"] == "shallow"].withdrew_rate.mean()
        lines.append(f"Psychological MMs, shock {sh:g}: Spearman correlation of crash depth with rate withdrawals {rho:.2f}. "
                     f"Deep minus shallow, MMs withdrawing on the rate trigger: {diff:.2f} [{np.nanpercentile(bs, 2.5):.2f}, {np.nanpercentile(bs, 97.5):.2f}].")
        for lab, x in (("thin at start (<=4 quoting)", deep[deep.quoting_start <= 4]), ("full at start (>=15 quoting)", deep[deep.quoting_start >= 15])):
            lines.append(f"  deep crashes, {lab}: {len(x) / len(deep):.0%} of {len(deep)}; rate withdrawals {x.withdrew_rate.mean():.1f}, quoting at low {x.quoting_low.mean():.1f}")
    dd = E[E["depth_%"] <= -1].groupby(["mm_type", "shock_r", "seed"]).size().rename("deep").reset_index()
    X = D.merge(dd, how="left").fillna({"deep": 0})
    X = X[X.mm_type == 1].assign(cluster=lambda x: x.max_rate_cluster_60s >= 5)
    lines += ["", "Psychological MMs: days with a rate cluster (5+ distinct MMs withdrawing on the rate trigger within 60 s) and days with a deep crash:",
              X.groupby(["shock_r", "cluster"]).agg(days=("seed", "size"), days_with_deep_crash=("deep", lambda x: int((x > 0).sum()))).reset_index().to_markdown(index=False)]
    c = D.groupby(["shock_r", "mm_type"]).max_rate_cluster_60s
    lines += ["", "Largest number of distinct MMs withdrawing on the rate trigger within 60 s, per day:",
              pd.DataFrame({"mean": c.mean().round(2), "median": c.median(), "share of days with 5+": c.apply(lambda x: (x >= 5).mean()).round(3),
                            "max": c.max()}).reset_index().to_markdown(index=False)]
    out = "\n".join(lines) + "\n"
    open(os.path.join(ROOT, "results", "timing", "report.md"), "w").write(out)
    E.to_csv(os.path.join(ROOT, "results", "timing", "episodes.csv"), index=False)
    D.to_csv(os.path.join(ROOT, "results", "timing", "days.csv"), index=False)
    print(out)


def selftest():
    t = np.array([10.0, 20.0, 25.0, 30.0, 500.0, 2000.0]); agent = np.array([1, 2, 3, 1, 2, 4])
    state = np.array([1, 1, 1, 2, 0, 1]); reason = np.array([3, 4, 2, 0, 0, 3])
    assert quoting_at(t, agent, state, 5, 20) == 20 and quoting_at(t, agent, state, 26, 20) == 17
    assert quoting_at(t, agent, state, 600, 20) == 18          # MM 2 came back, MM 1 suspended, MM 3 stressed
    assert max_rate_cluster(t, agent, state, reason) == 2       # MMs 1 and 2 within 60 s; MM 3 is a level exit
    e = {"t_start": 0, "t_extreme": 40, "depth_%": -2.0, "flash": True, "speed_s": 40}
    s = episode_stats(t, agent, state, reason, e)
    assert (s["withdrew"], s["withdrew_rate"], s["withdrew_level"], s["quoting_start"], s["quoting_low"]) == (3, 2, 1, 20, 17)
    print("exit-timing selftest passed")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest()
    elif sys.argv[1] == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 300, int(sys.argv[3]) if len(sys.argv) > 3 else os.cpu_count())
    else:
        report()
