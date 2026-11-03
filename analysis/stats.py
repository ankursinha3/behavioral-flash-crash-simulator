"""Phase 7 statistics for H1-H3, on the collated sweep tables (results/<name>/days.csv, events_A.csv, events_B.csv).

  H1  psychological MMs (mm_type=1) change crash frequency, depth and speed
      frequency: negative binomial regression of flash crashes per day on mm_type * la_share, per shock level,
                 standard errors clustered by seed (the same seed runs in every configuration)
      depth, speed: mm1 - mm0 difference in median over crash events at la_share = 0, 95% CI from a
                 seed-cluster bootstrap, plus a two-sample KS test
  H2  more loss-averse traders slow recovery: OLS of the fraction recovered 10 min after the low on la_share
      (crash events, seed-clustered SEs), per MM type and shock level; also the share of L-shaped crashes
  H3  interaction: the mm_type:la_share term in the frequency and recovery models
Every p-value in the primary family is Holm-corrected. Crash events use Definition A at k = 3; k = 2 and 4
and Definition B are reported as sensitivity.

Usage: python3 analysis/stats.py <name> [k=3]     writes results/<name>/stats.md and stats.json
       python3 analysis/stats.py --selftest
"""
import json, os, sys, warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
B = 2000
warnings.filterwarnings("ignore")  # statsmodels convergence chatter; failures are reported explicitly below


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def nb_counts(days, y):
    """Negative binomial y ~ mm_type * la_share, seed-clustered; Poisson if NB fails (reported).
    Terms whose factor does not vary (an incomplete cell set) are left out and reported as None."""
    terms = [t for t in ("mm_type", "la_share") if days[t].nunique() > 1]
    out = {"model": None, "mm_type": None, "la_share": None, "mm_type:la_share": None}
    if not terms:
        return out
    f = f"{y} ~ " + " * ".join(terms)
    fits = (("NB", lambda: smf.negativebinomial(f, days).fit(disp=0, maxiter=200, cov_type="cluster",
                                                              cov_kwds={"groups": days["seed"]})),
            ("Poisson", lambda: smf.poisson(f, days).fit(disp=0, cov_type="cluster", cov_kwds={"groups": days["seed"]})))
    for model, fit in fits:
        try:
            m = fit()
            if model == "NB" and not m.mle_retvals.get("converged", True):
                continue
            break
        except Exception:
            continue
    else:
        return out
    out["model"] = model
    for term in m.params.index.intersection(["mm_type", "la_share", "mm_type:la_share"]):
        out[term] = {"irr": float(np.exp(m.params[term])), "coef": float(m.params[term]),
                     "ci": [float(np.exp(v)) for v in m.conf_int().loc[term]], "p": float(m.pvalues[term])}
    return out


def boot_median_diff(ev, col, rng, q=0.5):
    """quantile q of col, mm1 minus mm0 (median by default), CI by resampling seeds (pairs stay together)."""
    a, b = ev[ev.mm_type == 1], ev[ev.mm_type == 0]
    if len(a) < 5 or len(b) < 5:
        return None
    est = float(a[col].quantile(q) - b[col].quantile(q))
    ga, gb = dict(tuple(a.groupby("seed")[col])), dict(tuple(b.groupby("seed")[col]))
    seeds = np.array(sorted(set(ga) | set(gb)))
    draws = []
    for _ in range(B):
        s = rng.choice(seeds, len(seeds))
        xa = [ga[i].values for i in s if i in ga]
        xb = [gb[i].values for i in s if i in gb]
        if xa and xb:
            draws.append(np.quantile(np.concatenate(xa), q) - np.quantile(np.concatenate(xb), q))
    lo, hi = np.percentile(draws, [2.5, 97.5])
    # floor at 2/B: the smallest two-sided p a bootstrap of B draws can resolve (not p = 0)
    p_boot = max(2 / B, min(1.0, 2 * min(np.mean(np.array(draws) <= 0), np.mean(np.array(draws) >= 0))))
    return {"mm1_median": float(a[col].quantile(q)), "mm0_median": float(b[col].quantile(q)), "diff": est,
            "ci": [float(lo), float(hi)], "p_boot": float(p_boot),
            "p_ks": float(stats.ks_2samp(a[col], b[col]).pvalue), "n": [int(len(a)), int(len(b))]}


def recovery(ev):
    ev = ev.dropna(subset=["recovered_10min_frac"])
    out = {}
    for m in (0, 1):
        e = ev[ev.mm_type == m]
        if e.la_share.nunique() < 2 or len(e) < 10:
            continue
        fit = smf.ols("recovered_10min_frac ~ la_share", e).fit(cov_type="cluster", cov_kwds={"groups": e["seed"]})
        out[f"mm{m}"] = {"slope": float(fit.params["la_share"]), "ci": [float(v) for v in fit.conf_int().loc["la_share"]],
                         "p": float(fit.pvalues["la_share"]),
                         "l_share_by_la": {f"{la:g}": float((g.recovered_10min_frac < 0.5).mean())
                                           for la, g in e.groupby("la_share")}}
    if ev.mm_type.nunique() == 2 and ev.la_share.nunique() >= 2:
        fit = smf.ols("recovered_10min_frac ~ mm_type * la_share", ev).fit(cov_type="cluster", cov_kwds={"groups": ev["seed"]})
        out["interaction"] = {"coef": float(fit.params["mm_type:la_share"]),
                              "ci": [float(v) for v in fit.conf_int().loc["mm_type:la_share"]],
                              "p": float(fit.pvalues["mm_type:la_share"])}
    return out


def analyse(days, evA, k, rng):
    y = f"A{k}_flash_crashes"
    crashes = evA[(evA.k == k) & (evA.kind == "crash")]
    res = {}
    for sh, d in days.groupby("shock_r"):
        e = crashes[crashes.shock_r == sh]
        e0 = e[e.la_share == 0]
        res[f"{sh:g}"] = {
            "n_days": int(len(d)),
            "frequency": nb_counts(d, y),
            "frequency_all_crashes": nb_counts(d, f"A{k}_crashes"),
            "depth_%": boot_median_diff(e0, "depth_%", rng),
            "speed_s": boot_median_diff(e0, "speed_s", rng),
            # exploratory, added after seeing the main sweep (not in the Holm family): the deep tail of crashes
            "depth_q05_exploratory": boot_median_diff(e0, "depth_%", rng, q=0.05),
            "recovery": recovery(e),
        }
    return res


def primary_family(res):
    """(label, p, estimate text, ci) for every primary test; Holm is applied over all of them."""
    fam = []
    for sh, r in res.items():
        if q := r["frequency"]["mm_type"]:
            fam.append((f"H1 frequency, shock {sh}", q["p"], f"IRR {q['irr']:.3f} ({r['frequency']['model']})", q["ci"]))
        for col in ("depth_%", "speed_s"):
            if q := r[col]:
                fam.append((f"H1 {col}, shock {sh}", q["p_boot"],
                            f"{q['diff']:+.3g} ({q['mm1_median']:.3g} vs {q['mm0_median']:.3g})", q["ci"]))
        for m in ("mm0", "mm1"):
            if q := r["recovery"].get(m):
                fam.append((f"H2 recovery slope {m}, shock {sh}", q["p"], f"{q['slope']:+.3f}", q["ci"]))
        if q := r["frequency"]["mm_type:la_share"]:
            fam.append((f"H3 frequency interaction, shock {sh}", q["p"], f"IRR {q['irr']:.3f}", q["ci"]))
        if q := r["recovery"].get("interaction"):
            fam.append((f"H3 recovery interaction, shock {sh}", q["p"], f"{q['coef']:+.3f}", q["ci"]))
    return fam


def describe(days, evA, k):
    crashes = evA[(evA.k == k) & (evA.kind == "crash")]
    g = days.groupby(["mm_type", "la_share", "shock_r"])
    t = pd.DataFrame({
        "days": g.size(),
        "flash/day": g[f"A{k}_flash_crashes"].mean().round(3),
        "crashes/day": g[f"A{k}_crashes"].mean().round(3),
        "B/day": g["B_events"].mean().round(3),
        "hold_LA_s": g["hold_loss_averse_s"].mean().round(0),
        "hold_neutral_s": g["hold_neutral_s"].mean().round(0),
    })
    c = crashes.groupby(["mm_type", "la_share", "shock_r"])
    t["median_depth_%"] = c["depth_%"].median().round(2)
    t["median_speed_s"] = c["speed_s"].median()
    t["median_recovered"] = c["recovered_10min_frac"].median().round(2)
    return t.reset_index()


def fmt(x, d=3):
    return "n/a" if x is None else f"{x:.{d}g}"


def report(name, k=3):
    root = os.path.join(ROOT, "results", name)
    days = pd.read_csv(os.path.join(root, "days.csv"))
    evA = pd.read_csv(os.path.join(root, "events_A.csv"))
    groups = days.groupby("variant") if "variant" in days else [(None, days)]
    out, md = {}, [f"# Statistics: {name} (Definition A, k = {k})\n"]
    for var, d in groups:
        e = evA[evA.variant == var] if var is not None else evA
        rng = np.random.default_rng(20261103)
        res = analyse(d, e, k, rng)
        fam = primary_family(res)
        adj = holm([f[1] for f in fam])
        out[var or "main"] = {"results": res, "holm": {f[0]: float(a) for f, a in zip(fam, adj)},
                              "sensitivity_k": {kk: {f"{sh:g}": nb_counts(dd, f"A{kk}_flash_crashes")["mm_type"]
                                                     for sh, dd in d.groupby("shock_r")} for kk in (2, 3, 4) if kk != k},
                              "table": describe(d, e, k).to_dict("records")}
        md.append(f"\n## {'Variant ' + var if var else 'Main sweep'}\n")
        md.append(describe(d, e, k).to_markdown(index=False))
        md.append("\n\n| Test | Estimate | 95% CI | p | Holm p |\n|---|---|---|---|---|")
        for (lab, p, est, ci), a in zip(fam, adj):
            md.append(f"| {lab} | {est} | [{fmt(ci[0])}, {fmt(ci[1])}] | {p:.3g} | {a:.3g} |")
        md.append("\nExploratory, not in the Holm family (chosen after seeing the main sweep): 5th percentile of crash depth, psych minus mech, 0% loss-averse.\n")
        md.append("| Shock | Estimate (psych vs mech) | 95% CI | p (bootstrap) |\n|---|---|---|---|")
        for sh, r in res.items():
            if q := r["depth_q05_exploratory"]:
                md.append(f"| {sh} | {q['diff']:+.3g} ({q['mm1_median']:.3g} vs {q['mm0_median']:.3g}) | [{fmt(q['ci'][0])}, {fmt(q['ci'][1])}] | {q['p_boot']:.3g} |")
        md.append("")
    with open(os.path.join(root, "stats.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    with open(os.path.join(root, "stats.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


def selftest():
    """Planted effects are found, and nulls are not."""
    rng = np.random.default_rng(1)
    rows, ev = [], []
    for seed in range(300):
        u = rng.gamma(2, 0.5)  # seed effect shared by all configurations (common random numbers)
        for m in (0, 1):
            for la in (0.0, 0.5):
                n = rng.poisson(u * (0.5 if m else 1.0))  # psych MMs halve flash crashes
                rows.append({"mm_type": m, "la_share": la, "shock_r": 0.0, "seed": seed, "A3_flash_crashes": n,
                             "A3_crashes": n, "A2_flash_crashes": n, "A4_flash_crashes": n, "B_events": 0,
                             "hold_loss_averse_s": 300, "hold_neutral_s": 300})
                for _ in range(n):
                    ev.append({"mm_type": m, "la_share": la, "shock_r": 0.0, "seed": seed, "k": 3, "kind": "crash",
                               "depth_%": -rng.exponential(2.0 if m else 1.0), "speed_s": rng.integers(10, 100),
                               "recovered_10min_frac": float(np.clip(rng.normal(0.8 - 0.6 * la, 0.2), -1, 2))})
    days, evA = pd.DataFrame(rows), pd.DataFrame(ev)
    r = analyse(days, evA, 3, np.random.default_rng(2))["0"]
    assert abs(r["frequency"]["mm_type"]["irr"] - 0.5) < 0.1 and r["frequency"]["mm_type"]["p"] < 1e-3, r["frequency"]
    assert r["frequency"]["mm_type:la_share"]["p"] > 0.01  # no interaction planted
    assert r["depth_%"]["diff"] < 0 and r["depth_%"]["p_boot"] < 0.01  # deeper with psych MMs
    assert r["speed_s"]["p_boot"] > 0.01                                # no speed effect planted
    assert r["recovery"]["mm0"]["slope"] < -0.4 and r["recovery"]["mm0"]["p"] < 1e-3
    assert np.allclose(holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    print("stats selftest passed")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest()
    else:
        report(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3)
