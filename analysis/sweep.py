"""Phase 6 sweep runner: the full factorial grid, resumable.

Grid (24 configurations, decided with Ankur 2-3 Nov):
  mm_type   0 mechanical, 1 psychological
  la_share  0, 0.10, 0.25, 0.50
  shock     none, 0.25 (2010-like sell program), 1.0 (strong) as the Sell Algorithm's share of volume
Every configuration runs the same experiment seeds (10001, 10002, ...), so differences between
configurations are paired: common random numbers.

Usage:
  python3 analysis/sweep.py run <name> [n_seeds=500] [workers=all cores] [reverse]   # resumable: rerun to continue
  python3 analysis/sweep.py run robust 100 4                               # robustness variants (VARIANTS)
  python3 analysis/sweep.py collate <name>                                  # writes days.csv, events_A.csv, events_B.csv
Results go to results/<name>/ (one small JSON per simulated day; raw logs are deleted after analysis).
"""
import csv, itertools, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import crashes
from stylized_facts import DT, MMSTATE, analyse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SIM = os.path.join(ROOT, "build", "sim")
BASE = open(os.path.join(ROOT, "configs", "baseline.args")).read().split()
FIRST_SEED = 10001  # calibration used 1001+, the pilot 5001+
KS = (2, 3, 4)
GRID = [{"mm_type": m, "la_share": la, "shock_r": sh}
        for m, la, sh in itertools.product((0, 1), (0.0, 0.1, 0.25, 0.5), (0.0, 0.25, 1.0))]
# Robustness (sweep name "robust"): each variant changes one assumption on the corner cells of the main grid.
# k = 2 and 4 need no runs (they come from the main sweep). Prospect-value units need none either: with a
# power value function v(cx) = c^alpha v(x), rescaling units is the same as rescaling la_k (covered below),
# and the PsychMM hold-or-unload comparison does not depend on units at all.
VARIANTS = {
    "eta0": ["eta=0"],                         # no volatility-driven activity (Gao's original model)
    "spread0": ["pain_spread=0"],              # identical pain thresholds for all psychological MMs
    "level_only": ["R_pain=1e12"],             # pain trigger on P&L level only
    "rate_only": ["L_pain=1e12"],              # pain trigger on 60 s loss only
    "rest600": ["mm_rest=600"], "rest2400": ["mm_rest=2400"],  # suspension 10 / 40 min (main: 20)
    "band2": ["unload_band=0.02"],             # wider price protection
    "k_half": ["la_k=2.25"], "k_double": ["la_k=9"],  # loss-aversion strength (equivalently, value units)
    "baucells": ["la_ref_last=0.5"],           # reference point mixes purchase and last price
    "dose5": ["n_pos=300"],                    # H2 with a 5x larger position-trader pool (300 instead of 60)
}
ROBUST = [{"variant": v, "mm_type": m, "la_share": la, "shock_r": sh}
          for v in VARIANTS for m, la, sh in itertools.product((0, 1), (0.0, 0.5), (0.0, 1.0))]


def grid(name):
    return ROBUST if name == "robust" else GRID


def config_id(c):
    return (c["variant"] + "/" if "variant" in c else "") + f"mm{c['mm_type']}_la{c['la_share']:g}_sh{c['shock_r']:g}"


def args(c):
    a = [f"mm_type={c['mm_type']}", f"la_share={c['la_share']}"]
    a += VARIANTS.get(c.get("variant"), [])
    return a + ([f"shock=1", f"shock_r={c['shock_r']}"] if c["shock_r"] > 0 else ["shock=0"])


def simulate(c, seed, sigma):
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "r.bin")
        out = subprocess.run([SIM, str(seed), log, "6.5", "lite", *BASE, *args(c)],
                             check=True, capture_output=True, text=True).stdout
        ev = np.fromfile(log, dtype=DT)
        facts = analyse(log)
    mid, spread, depth = crashes.series(ev)
    exits = ev[(ev["type"] == MMSTATE) & (ev["price"] == 1)]
    hold = {m.group(1): float(m.group(2)) for m in re.finditer(r"(\S+) traders: .*?mean_hold=([\d.]+)s", out)}
    return {
        **c, "seed": seed,
        "daily_vol_%": facts["daily_vol_%"], "mm_quoting_share": facts["mm_quoting_share"],
        "mean_spread_ticks": facts["mean_spread_ticks"], "price_min": facts["price_min"],
        "mm_exits": {str(r): int((exits["id"] == r).sum()) for r in range(1, 6)},
        "hold_loss_averse_s": hold.get("loss-averse"), "hold_neutral_s": hold.get("neutral"),
        "events_A": [{**e, "k": k} for k in KS for e in crashes.detect_A(mid, spread, depth, sigma, k)],
        "events_B": crashes.detect_B(ev),
    }


def job(c, seed, sigma, path):
    rec = simulate(c, seed, sigma)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(rec, f, default=lambda x: x.item() if hasattr(x, "item") else x)
    os.replace(tmp, path)  # atomic: an interrupted run never leaves a half-written result
    return path


def run(name, n_seeds, workers, reverse=False):
    sigma = crashes.sigma_ref()
    todo = []
    for c in grid(name):
        d = os.path.join(ROOT, "results", name, config_id(c))
        os.makedirs(d, exist_ok=True)
        for seed in range(FIRST_SEED, FIRST_SEED + n_seeds):
            p = os.path.join(d, f"{seed}.json")
            if not os.path.exists(p):
                todo.append((c, seed, p))
    if reverse:  # a second machine works from the other end of the queue; results merge by copying
        todo.reverse()
    total = len(grid(name)) * n_seeds
    print(f"{total - len(todo)}/{total} days already done; running {len(todo)} on {workers} workers", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers) as pool:
        futs = [pool.submit(job, c, s, sigma, p) for c, s, p in todo]
        for i, f in enumerate(as_completed(futs), 1):
            f.result()
            if i % 50 == 0 or i == len(futs):
                rate = i / (time.time() - t0)
                print(f"{i}/{len(futs)} days, {rate:.2f}/s, about {(len(futs) - i) / rate / 60:.0f} min left", flush=True)


def collate(name):
    root = os.path.join(ROOT, "results", name)
    days, ea, eb = [], [], []
    for c in grid(name):
        d = os.path.join(root, config_id(c))
        for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not fn.endswith(".json"):
                continue
            r = json.load(open(os.path.join(d, fn)))
            key = {k: r[k] for k in ("variant", "mm_type", "la_share", "shock_r", "seed") if k in r}
            row = {**key, **{k: r[k] for k in ("daily_vol_%", "mm_quoting_share", "mean_spread_ticks",
                                              "price_min", "hold_loss_averse_s", "hold_neutral_s")}}
            row.update({f"mm_exits_reason{k}": v for k, v in r["mm_exits"].items()})
            r["events_A"] = [e for k in KS for e in crashes.merge_events([e for e in r["events_A"] if e["k"] == k])]
            for k in KS:
                A = [e for e in r["events_A"] if e["k"] == k]
                row[f"A{k}_crashes"] = sum(e["kind"] == "crash" for e in A)
                row[f"A{k}_flash_crashes"] = sum(e["kind"] == "crash" and e["flash"] for e in A)
                row[f"A{k}_flares"] = sum(e["kind"] == "flare" for e in A)
            row["B_events"] = len(r["events_B"])
            days.append(row)
            ea += [{**key, **e} for e in r["events_A"]]
            eb += [{**key, **e} for e in r["events_B"]]
    for fn, rows in (("days.csv", days), ("events_A.csv", ea), ("events_B.csv", eb)):
        with open(os.path.join(root, fn), "w", newline="") as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
        print(f"{fn}: {len(rows)} rows")


if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "run":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 500
        w = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()
        run(name, n, w, reverse=len(sys.argv) > 5 and sys.argv[5] == "reverse")
    elif cmd == "collate":
        collate(name)
