"""Crash detector (decision D1): both definitions are co-primary.

Definition A (volatility-scaled, after Karvik et al. 2018 / Gao et al. 2024): the 1-second log mid falls
(crash) or rises (flare) by more than k * sigma_ref from its extreme over the previous 10 minutes, where
sigma_ref is the robust SD of 10-minute log returns in the control condition, frozen in configs/sigma_ref.txt.
  - Drawdown from a trailing extreme, not topographic prominence: prominence needs the price to come back,
    so it cannot see L-shaped drops, which are exactly what H2 is about.
  - The threshold uses 10-minute returns to match the 10-minute window; with 1-minute returns, ordinary
    noise over 10 minutes (about 3.2 x larger) crosses 3 sigma constantly.
  - Every such move is recorded with its shape metrics.
  - `flash` = it also recovers at least half the move within 10 minutes (the frequency count for H1).
Definition B (fixed, after Johnson et al. 2012/2013): at least 10 consecutive trade-price ticks in one
direction, cumulative move above 0.8%, first to last tick within 1.5 s.

Usage:  python3 analysis/crashes.py run.bin [k=3]      prints events
        python3 analysis/crashes.py --selftest
"""
import os, sys
import numpy as np
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, os.path.dirname(__file__))
from stylized_facts import DT, NONE

TRADE, SNAPSHOT, DEPTH = 4, 6, 7
W = 600          # seconds: prominence window on each side, and recovery horizon
SIGMA_FILE = os.path.join(os.path.dirname(__file__), "..", "configs", "sigma_ref.txt")


def series(ev):
    """1-second mid, spread (ticks) and top-of-book depth, forward-filled across empty-book moments."""
    s = ev[ev["type"] == SNAPSHOT]
    both = (s["price"] != NONE) & (s["qty"] != NONE)
    sec = s["t"] // 1_000_000_000
    last = np.r_[np.nonzero(np.diff(sec))[0], len(sec) - 1]
    mid = np.where(both, (s["price"] + s["qty"]) / 2.0, np.nan)[last]
    spread = np.where(both, (s["qty"] - s["price"]).astype(float), np.nan)[last]
    for i in range(1, len(mid)):
        if np.isnan(mid[i]):
            mid[i] = mid[i - 1]
    d = ev[ev["type"] == DEPTH]
    depth = np.full(len(mid), np.nan)
    idx = np.minimum(d["t"] // 1_000_000_000, len(mid) - 1)
    depth[idx] = (d["price"] + d["qty"]) / 2.0
    return mid, spread, depth


def window_returns(mid):
    return np.diff(np.log(mid[::W]))


def robust_sigma(r):
    return float(1.4826 * np.median(np.abs(r - np.median(r))))


def sigma_ref():
    return float(open(SIGMA_FILE).read().split()[0])


def trailing_max(x, w):
    """max of x[i-w .. i] for every i."""
    return maximum_filter1d(x, size=w + 1, origin=w // 2, mode="nearest")


def merge_events(events):
    """One episode per move: when the drawdown hovers around the threshold it crosses in and out, which
    splits one move into several overlapping events. Merge events of the same kind whose
    [t_start, t_extreme] intervals overlap, keeping the largest. Idempotent, so it is also applied to
    stored sweep results."""
    out = []
    for kind in ("crash", "flare"):
        group = None
        for e in sorted((e for e in events if e["kind"] == kind), key=lambda e: e["t_start"]):
            if group and e["t_start"] <= group["end"]:
                group["end"] = max(group["end"], e["t_extreme"])
                if e["size_sigmas"] > group["best"]["size_sigmas"]:
                    group["best"] = e
            else:
                if group: out.append(group["best"])
                group = {"end": e["t_extreme"], "best": e}
        if group: out.append(group["best"])
    return sorted(out, key=lambda e: e["t_extreme"])


def detect_A(mid, spread, depth, sigma, k=3.0):
    lm = np.log(mid)
    thr = k * sigma
    out = []
    for sign, kind in ((-1, "crash"), (1, "flare")):
        x = -sign * lm                      # crashes: x = lm (drawdown from max); flares: x = -lm
        dd = trailing_max(x, W) - x
        hit = np.r_[False, dd > thr, False]
        starts, ends = np.nonzero(np.diff(hit.astype(int)) == 1)[0], np.nonzero(np.diff(hit.astype(int)) == -1)[0]
        for a, b in zip(starts, ends):      # one event per contiguous run above threshold
            i = a + int(np.argmax(dd[a:b]))           # the extreme of the move
            lo = max(0, i - W)
            pre = lo + int(np.argmax(x[lo:i + 1]))    # where the move started
            start, ext = mid[pre], mid[i]
            after = mid[i:i + W + 1]
            frac = (after - ext) / (start - ext)
            half = np.nonzero(frac >= 0.5)[0]
            win = slice(pre, min(len(mid), i + 61))
            out.append({
                "kind": kind, "t_start": int(pre), "t_extreme": int(i),
                "depth_%": round(100 * (ext - start) / start, 3),
                "size_sigmas": round(float(dd[i]) / sigma, 2),
                "speed_s": int(i - pre),
                "half_recovery_s": int(half[0]) if len(half) else None,
                "recovered_10min_frac": round(float(frac[-1]), 3) if len(after) > W else None,
                "flash": bool(len(half)),
                "max_spread_ticks": float(np.nanmax(spread[win])),
                "min_depth": float(np.nanmin(depth[win])) if np.isfinite(depth[win]).any() else None,
            })
    return merge_events(out)


def detect_B(ev, min_ticks=10, min_move=0.008, max_s=1.5):
    tr = ev[ev["type"] == TRADE]
    p, t = tr["price"].astype(float), tr["t"] / 1e9
    keep = np.r_[True, np.diff(p) != 0]
    p, t = p[keep], t[keep]
    sgn = np.sign(np.diff(p))
    out, i = [], 0
    while i < len(sgn):
        j = i
        while j + 1 < len(sgn) and sgn[j + 1] == sgn[i]:
            j += 1
        n = j - i + 1  # ticks in the run; run spans prices p[i] .. p[j+1]
        move = (p[j + 1] - p[i]) / p[i]
        dur = t[j + 1] - t[i]
        if n >= min_ticks and abs(move) > min_move and dur <= max_s:
            out.append({"kind": "crash" if move < 0 else "flare", "t_start": float(t[i]), "ticks": int(n),
                        "depth_%": round(100 * move, 3), "duration_s": round(float(dur), 3)})
        i = j + 1
    return out


def analyse_day(path, sigma, k=3.0):
    ev = np.fromfile(path, dtype=DT)
    mid, spread, depth = series(ev)
    return detect_A(mid, spread, depth, sigma, k), detect_B(ev)


def selftest():
    rng = np.random.default_rng(0)
    n = 6 * 3600
    lm = np.log(100) + np.cumsum(rng.normal(0, 2e-5, n))  # calm 1-s log price, ~0.15% per minute
    lm[10000:10060] -= np.linspace(0, 0.03, 60)          # -3% over a minute ...
    lm[10060:10240] -= 0.03 * np.linspace(1, 0.2, 180)    # ... then recovers 80% in 3 minutes (V-shaped)
    lm[10240:] -= 0.03 * 0.2
    lm[15000:15030] -= np.linspace(0, 0.03, 30)           # -3% that never recovers (L-shaped)
    lm[15030:] -= 0.03
    mid = np.exp(lm)
    sig = robust_sigma(window_returns(mid))
    ev_A = [e for e in detect_A(mid, np.ones(n), np.ones(n), sig, k=3) if e["kind"] == "crash"]
    v = [e for e in ev_A if abs(e["t_extreme"] - 10060) < 30]
    l = [e for e in ev_A if 15000 < e["t_extreme"] < 15030 + W]
    assert len(v) == 1 and v[0]["flash"] and -3.3 < v[0]["depth_%"] < -2.7, v
    assert len(l) == 1 and not l[0]["flash"] and l[0]["recovered_10min_frac"] < 0.2, l
    assert len(ev_A) == 2, ev_A  # no false alarms in the calm stretches

    # A drop that hovers around the threshold is one episode, not several.
    w = np.log(100) + np.zeros(4000)
    w[1000:1100] -= np.linspace(0, 3 * sig, 100)
    w[1100:1700] -= 3 * sig + 0.3 * sig * np.sin(np.arange(600) / 15)   # wobbles across 3 sigma
    w[1700:] -= 3.3 * sig
    hover = [e for e in detect_A(np.exp(w), np.ones(4000), np.ones(4000), sig, k=3) if e["kind"] == "crash"]
    assert len(hover) == 1, hover

    # Definition B: 12 down-ticks of 10 ticks each in 1 s (-1.2%) is one event; slower or smaller runs are not.
    def trades(prices, dt):
        a = np.zeros(len(prices), dtype=DT)
        a["type"], a["price"], a["qty"] = TRADE, prices, 100
        a["t"] = (np.arange(len(prices)) * dt * 1e9).astype(np.int64)
        return a
    fast = trades(10000 - 10 * np.arange(13), 1 / 12)
    slow = trades(10000 - 10 * np.arange(13), 0.5)
    small = trades(10000 - 5 * np.arange(13), 1 / 12)
    assert len(detect_B(fast)) == 1 and detect_B(fast)[0]["ticks"] == 12
    assert detect_B(slow) == [] and detect_B(small) == []
    print("crash detector self-test passed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    else:
        k = float(sys.argv[2].split("=")[1]) if len(sys.argv) > 2 else 3.0
        A, B = analyse_day(sys.argv[1], sigma_ref(), k)
        for e in A: print("A", e)
        for e in B: print("B", e)
