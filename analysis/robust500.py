"""H1 at 0% loss-averse for each market-maker robustness variant on seeds 10001-10500, next to the main design.
Writes results/robust/h1_500.md and h1_500.csv (read by figures.py). Usage: python3 analysis/robust500.py"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import stats
ROOT = stats.ROOT
MM = ("eta0", "spread0", "level_only", "rate_only", "rest600", "rest2400", "band2")
main_d = pd.read_csv(f"{ROOT}/results/main/days.csv"); main_e = pd.read_csv(f"{ROOT}/results/main/events_A.csv")
rob_d = pd.read_csv(f"{ROOT}/results/robust/days.csv"); rob_e = pd.read_csv(f"{ROOT}/results/robust/events_A.csv")
sets = [("main", main_d, main_e)] + [(v, rob_d[rob_d.variant == v], rob_e[rob_e.variant == v]) for v in MM]
lines = ["| Variant | Shock | Days per cell | Rate ratio [95% CI] | p | 5th-pct depth, mech vs psych | Difference [95% CI] (pp) |", "|---|---|---|---|---|---|---|"]
rows = []
for name, d, e in sets:
    for sh in (0.0, 1.0):
        dd = d[(d.la_share == 0) & (d.shock_r == sh) & d.seed.between(10001, 10500)]
        ee = e[(e.la_share == 0) & (e.shock_r == sh) & (e.k == 3) & (e.kind == "crash") & e.seed.between(10001, 10500)]
        f = stats.nb_counts(dd, "A3_flash_crashes")["mm_type"]
        q = stats.boot_median_diff(ee, "depth_%", np.random.default_rng(5), q=0.05)
        rows.append({"variant": name, "shock": sh, "irr": f["irr"], "irr_lo": f["ci"][0], "irr_hi": f["ci"][1], "p": f["p"],
                     "q05_mech": q["mm0_median"], "q05_psych": q["mm1_median"], "q05_diff": q["diff"], "q05_lo": q["ci"][0], "q05_hi": q["ci"][1]})
        lines.append(f"| {name} | {sh:g} | {dd.groupby('mm_type').size().min()} | {f['irr']:.2f} [{f['ci'][0]:.2f}, {f['ci'][1]:.2f}] | {f['p']:.2g} | "
                     f"{q['mm0_median']:.2f} vs {q['mm1_median']:.2f} | {q['diff']:+.2f} [{q['ci'][0]:.2f}, {q['ci'][1]:.2f}] |")
pd.DataFrame(rows).to_csv(f"{ROOT}/results/robust/h1_500.csv", index=False)
open(f"{ROOT}/results/robust/h1_500.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
