"""Phase 3 gate: does the baseline look like a real market?

Usage: python3 analysis/stylized_facts.py run1.bin run2.bin ...

Uses the 100 ms snapshots, resampled to 1-second mid-price log returns (as in Gao et al. 2024).
Gate (from the research plan):
  1. Fat tails: excess kurtosis of returns > 0, Hill tail index finite and small (real markets: roughly 2-5).
  2. No linear predictability: |ACF of returns| at lags 30/60/90 inside the 95% noise band.
  3. Volatility clustering: ACF of squared returns positive at lag 1 and still positive at lag 30.
  4. Market makers are actually present: quoting at least 80% of the time (otherwise the baseline
     only "passes" because liquidity provision has switched itself off).
"""
import sys
import numpy as np

DT = np.dtype([("t", "<i8"), ("type", "u1"), ("side", "u1"), ("agent", "<u4"),
               ("id", "<u8"), ("price", "<i8"), ("qty", "<i8")])
SNAPSHOT, TRADE, MMSTATE = 6, 4, 5
NONE = np.iinfo(np.int64).min


def acf(x, lag, width=1):
    """Mean autocorrelation over lags lag .. lag+width-1 (Gao smooth over 3 neighbouring lags)."""
    x = x - x.mean()
    v = np.dot(x, x)
    return float(np.mean([np.dot(x[:-l], x[l:]) / v for l in range(lag, lag + width)]))


def hill_tail_index(x, frac=0.05):
    a = np.sort(np.abs(x[x != 0]))[::-1]
    k = max(10, int(len(a) * frac))
    return float(1.0 / np.mean(np.log(a[:k] / a[k])))


def mm_quoting_share(ev, n_mm, session_ns):
    """Share of market-maker time spent in the NORMAL (quoting) state."""
    mm = ev[ev["type"] == MMSTATE]
    away = 0
    for a in np.unique(mm["agent"]):
        e = mm[mm["agent"] == a]
        t = np.r_[e["t"], session_ns]
        away += sum(t[i + 1] - t[i] for i in range(len(e)) if e["price"][i] != 0)
    return 1.0 - away / (n_mm * session_ns)


def analyse(path, n_mm=20):
    ev = np.fromfile(path, dtype=DT)
    snap = ev[ev["type"] == SNAPSHOT]
    both = (snap["price"] != NONE) & (snap["qty"] != NONE)
    mid = np.where(both, (snap["price"] + snap["qty"]) / 2.0, np.nan)
    sec = snap["t"] // 1_000_000_000
    # last snapshot of each second, forward-filled across empty-book moments
    last = np.r_[np.nonzero(np.diff(sec))[0], len(sec) - 1]
    m = mid[last]
    for i in range(1, len(m)):
        if np.isnan(m[i]):
            m[i] = m[i - 1]
    r = np.diff(np.log(m[~np.isnan(m)]))
    r2 = r ** 2
    band = 1.96 / np.sqrt(len(r))
    fund = snap["id"][last].astype(float)
    spread = (snap["qty"] - snap["price"])[both]
    k = float(((r - r.mean()) ** 4).mean() / r.var() ** 2 - 3)
    out = {
        "trades": int((ev["type"] == TRADE).sum()),
        "mm_state_changes": int((ev["type"] == MMSTATE).sum()),
        "mm_quoting_share": float(mm_quoting_share(ev, n_mm, int(snap["t"][-1]))),
        "price_min": np.nanmin(m) / 100, "price_max": np.nanmax(m) / 100,
        "daily_vol_%": float(r.std() * np.sqrt(len(r)) * 100),
        "mean_|mid-fund|_ticks": float(np.nanmean(np.abs(m - fund))),
        "mean_spread_ticks": float(spread.mean()),
        "zero_return_share": float((r == 0).mean()),
        "excess_kurtosis": k,
        "hill_tail_index": hill_tail_index(r),
        "acf_r_lag1": acf(r, 1), "acf_r_30": acf(r, 30, 3), "acf_r_60": acf(r, 60, 3), "acf_r_90": acf(r, 90, 3),
        "acf_r2_lag1": acf(r2, 1), "acf_r2_30": acf(r2, 30, 3), "acf_r2_60": acf(r2, 60, 3), "acf_r2_90": acf(r2, 90, 3),
        "noise_band": float(band),
    }
    out["gate_fat_tails"] = k > 0
    out["gate_no_linear_acf"] = all(abs(out[f"acf_r_{l}"]) < band for l in (30, 60, 90))
    out["gate_vol_clustering"] = out["acf_r2_lag1"] > band and out["acf_r2_30"] > band
    out["gate_mm_present"] = out["mm_quoting_share"] >= 0.8
    return out


if __name__ == "__main__":
    results = [analyse(p) for p in sys.argv[1:]]
    keys = list(results[0])
    w = max(len(k) for k in keys)
    for k in keys:
        vals = [r[k] for r in results]
        cells = "  ".join(f"{v!s:>8}" if isinstance(v, (bool, np.bool_)) else f"{v:>8.4g}" for v in vals)
        print(f"{k:<{w}}  {cells}")
    gates = [k for k in keys if k.startswith("gate_")]
    passed = sum(all(r[g] for g in gates) for r in results)
    print(f"\nruns passing all gates: {passed}/{len(results)}")
