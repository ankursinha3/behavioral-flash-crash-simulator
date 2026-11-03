"""Paper figures from the collated sweep (results/<name>/days.csv, events_A.csv) and stats.json.

Usage: python3 analysis/figures.py <name> [robust_name]      writes paper/figures/*.png and *.pdf
  fig1_frequency     flash crashes per day vs loss-averse share, by MM type, one panel per shock
  fig2_depth         distribution of crash depth at 0% loss-averse, by MM type, one panel per shock
  fig3_recovery      fraction recovered 10 min after the low vs loss-averse share
  fig4_example       one shocked day, same seed, mechanical vs psychological MMs (runs build/sim)
  fig5_robustness    H1 frequency rate ratio across robustness variants (needs the robust sweep)
"""
import json, os, subprocess, sys, tempfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FormatStrFormatter, NullFormatter

sys.path.insert(0, os.path.dirname(__file__))
import crashes
from stylized_facts import DT

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "paper", "figures")
K = 3
# Reference palette (dataviz skill), categorical slots 1-2, in fixed order: mechanical, psychological
COL = {0: "#2a78d6", 1: "#eb6834"}
NAME = {0: "Mechanical MMs", 1: "Psychological MMs"}
MARK = {0: "o", 1: "s"}  # second encoding, so identity is never color alone
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
SHOCK = {0.0: "No shock", 0.25: "Sell program 25% of volume", 1.0: "Sell program 100% of volume"}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2,
                     "legend.frameon": False, "savefig.dpi": 200, "figure.facecolor": "#fcfcfb",
                     "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb"})


def plain_log(axis, ticks):
    """Log axis labelled with plain numbers (0.5, 1, 2), not 10^0."""
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FormatStrFormatter("%g"))
    axis.set_minor_formatter(NullFormatter())


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def seed_ci(df, col, rng, B=1000):
    """Mean and 95% CI by resampling seeds."""
    x = df.groupby("seed")[col].mean().values if "seed" in df else df[col].values
    if len(x) == 0:
        return np.nan, np.nan, np.nan
    bs = [rng.choice(x, len(x)).mean() for _ in range(B)]
    return x.mean(), *np.percentile(bs, [2.5, 97.5])


def by_la(days, col, rng, ylabel, name, title):
    shocks = sorted(days.shock_r.unique())
    fig, axes = plt.subplots(1, len(shocks), figsize=(3.2 * len(shocks), 2.8), sharey=True)
    for ax, sh in zip(np.atleast_1d(axes), shocks):
        for m in (0, 1):
            d = days[(days.shock_r == sh) & (days.mm_type == m)]
            pts = [(la, *seed_ci(g, col, rng)) for la, g in d.groupby("la_share")]
            if not pts:
                continue
            la, mu, lo, hi = map(np.array, zip(*pts))
            ax.fill_between(100 * la, lo, hi, color=COL[m], alpha=0.15, linewidth=0)
            ax.plot(100 * la, mu, color=COL[m], marker=MARK[m], markersize=5, label=NAME[m])
        ax.set_title(SHOCK.get(sh, f"shock {sh:g}"), fontsize=9, color=INK)
        ax.set_xlabel("Loss-averse traders (%)")
    np.atleast_1d(axes)[0].set_ylabel(ylabel)
    np.atleast_1d(axes)[0].legend(loc="best")
    fig.suptitle(title, fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    save(fig, name)


def fig_depth(ev):
    shocks = sorted(ev.shock_r.unique())
    fig, axes = plt.subplots(1, len(shocks), figsize=(3.2 * len(shocks), 2.8), sharey=True)
    for ax, sh in zip(np.atleast_1d(axes), shocks):
        for m in (0, 1):
            x = np.sort(-ev[(ev.shock_r == sh) & (ev.mm_type == m) & (ev.la_share == 0)]["depth_%"].values)
            if len(x):
                ax.step(x, 1 - np.arange(len(x)) / len(x), where="post", color=COL[m], label=f"{NAME[m]} (n={len(x)})")
        ax.set_xscale("log")
        ax.set_yscale("log")
        plain_log(ax.xaxis, [0.3, 0.5, 1, 2, 5, 10])
        plain_log(ax.yaxis, [0.001, 0.01, 0.1, 1])
        ax.set_title(SHOCK.get(sh, f"shock {sh:g}"), fontsize=9, color=INK)
        ax.set_xlabel("Crash depth (% below start, log)")
        ax.legend(loc="lower left", fontsize=7)
    np.atleast_1d(axes)[0].set_ylabel("Share of crashes at least this deep")
    fig.suptitle("Crash depth, 0% loss-averse traders (Definition A, k = 3)", fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout()
    save(fig, "fig2_depth")


def fig_example(seed):
    base = open(os.path.join(ROOT, "configs", "baseline.args")).read().split()
    fig, ax = plt.subplots(figsize=(6.5, 2.8))
    for m in (0, 1):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "r.bin")
            subprocess.run([os.path.join(ROOT, "build", "sim"), str(seed), log, "6.5", "lite", *base,
                            f"mm_type={m}", "la_share=0", "shock=1", "shock_r=1.0"], check=True, capture_output=True)
            mid, _, _ = crashes.series(np.fromfile(log, dtype=DT))
        t = 9.5 + np.arange(len(mid)) / 3600  # 1 s grid from 09:30
        sel = t >= 14
        ax.plot(t[sel], mid[sel] / 100, color=COL[m], linewidth=1.5, label=NAME[m])
    ax.axvline(14.5, color=MUTED, linewidth=1, linestyle="--")
    ax.text(14.52, ax.get_ylim()[1], "sell program starts", color=MUTED, fontsize=7, va="top")
    ax.set_xlabel("Time of day (hours)")
    ax.set_ylabel("Mid price")
    ax.legend(loc="lower left")
    ax.set_title(f"Seed {seed}, 100% sell program: the day where the two market-maker types differ most", fontsize=10, color=INK, loc="left")
    fig.tight_layout()
    save(fig, "fig4_example")


def fig_robust(stats_main, stats_rob):
    # Only variants that change the market makers: the loss-averse variants (k_half, k_double, baucells) leave
    # the H1 coefficient (MM effect at 0% loss-averse) untouched by construction.
    mm_variants = ("eta0", "spread0", "level_only", "rate_only", "rest600", "rest2400", "band2")
    rows = [("Main (500 seeds)", stats_main["main"]["results"])] + [(v, stats_rob[v]["results"]) for v in mm_variants if v in stats_rob]
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 0.28 * len(rows) + 1.2), sharey=True)
    for ax, sh in zip(axes, ("0", "1")):
        for i, (lab, r) in enumerate(rows):
            q = r.get(sh, {}).get("frequency", {}).get("mm_type")
            if q:
                ax.plot(q["ci"], [i, i], color=COL[1], linewidth=2)
                ax.plot(q["irr"], i, marker="o", color=COL[1], markersize=5)
        ax.axvline(1, color=MUTED, linewidth=1)
        ax.set_xscale("log")
        plain_log(ax.xaxis, [0.5, 1, 2, 5, 10])
        ax.set_title(SHOCK[float(sh)], fontsize=9, color=INK)
        ax.set_xlabel("Rate ratio, psych / mech flash crashes")
    axes[0].set_yticks(range(len(rows)), [lab for lab, _ in rows])
    axes[0].invert_yaxis()
    fig.tight_layout()
    save(fig, "fig5_robustness")


def main(name, robust=None):
    root = os.path.join(ROOT, "results", name)
    days = pd.read_csv(os.path.join(root, "days.csv"))
    ev = pd.read_csv(os.path.join(root, "events_A.csv"))
    ev = ev[(ev.k == K) & (ev.kind == "crash")]
    rng = np.random.default_rng(7)
    by_la(days, f"A{K}_flash_crashes", rng, "Flash crashes per day", "fig1_frequency",
          "Flash crash frequency (Definition A, k = 3; band: 95% seed-bootstrap CI)")
    fig_depth(ev)
    by_la(ev.dropna(subset=["recovered_10min_frac"]), "recovered_10min_frac", rng,
          "Recovered 10 min after low (fraction)", "fig3_recovery", "Recovery after crashes (Definition A, k = 3)")
    shocked = ev[(ev.shock_r == 1.0) & (ev.la_share == 0)]
    deep = shocked.groupby("seed")["depth_%"].min()  # a seed where the two MM types differ most
    both = shocked.pivot_table(index="seed", columns="mm_type", values="depth_%", aggfunc="min")
    seed = int((both[1] - both[0]).abs().idxmax()) if both.shape[1] == 2 and len(both.dropna()) else int(deep.idxmin()) if len(deep) else 10001
    fig_example(seed)
    if robust:
        fig_robust(json.load(open(os.path.join(root, "stats.json"))),
                   json.load(open(os.path.join(ROOT, "results", robust, "stats.json"))))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
