# Behavioral Flash Crash Simulator

Do psychologically realistic market makers and loss-averse traders change the frequency and shape of flash crashes in a high-fidelity limit order book? This repo is the C++ simulator for that research project.

## Status: Phase 7 (statistics, robustness, paper)

Reproduce everything with [REPRODUCE.md](REPRODUCE.md). Licensed under MIT ([LICENSE](LICENSE)).

### Phase 7: statistics and robustness

- `analysis/stats.py <name>`: negative binomial frequency models, seed-cluster bootstrap for depth and speed, recovery regressions and interactions, Holm-corrected, written to `results/<name>/stats.md` and `stats.json`. `--selftest` checks it finds planted effects.
- `analysis/sweep.py run robust 100`: 10 variants, each changing one assumption on the 8 corner cells (MM type × 0 or 50% loss-averse × no shock or 100% shock), 100 seeds each, paired with the main sweep's seeds.

| Variant | Change |
|---|---|
| `eta0` | no volatility-driven activity (Gao's original) |
| `spread0` | identical pain thresholds for all psychological MMs |
| `level_only`, `rate_only` | only one pain trigger |
| `rest600`, `rest2400` | MM suspension 10 or 40 min (main: 20) |
| `band2` | 2% price protection (main: 1%) |
| `k_half`, `k_double` | loss-averse exit sensitivity ÷2 or ×2; equivalent to rescaling prospect-value units |
| `baucells` | reference point = average of purchase price and last reviewed price (`la_ref_last=0.5`) |

New overrides, both defaulting to the main-sweep behavior (byte-identical logs checked): `mm_rest` (seconds) and `la_ref_last`.

- `analysis/figures.py main robust`: paper figures in `paper/figures/`.

### Phase 6: experiment setup

**Market-structure fix: price protection.** Stressed market makers (both types) unload with immediate-or-cancel orders no worse than 1% below the mid at the moment unloading began (`unload_band`). Without it, forced sales swept an empty book: one day crashed 37% and another 15%. A band around the *current* mid never binds, because in an empty book the mid follows the falling last trade.

**Shock: Sell Algorithm** (`shock=1`, after Gao's institutional trader). From 14:30 it sells `shock_r` × the previous minute's volume every 12 s, up to 100,000 units. Shock strength is a factor: at Gao's 9% the market absorbs it.

**Background: spiking traders** (D7 pilot, `n_spike=2 spike_size=100`, Gao Appendix D) are in `configs/baseline.args`. Without them the control condition had 0.16 flash crashes per day; with them, 0.71. Larger spikes broke the stylized-facts gate (0 of 20 days at 500). With spikes the gate passes on 16 of 20 days.

**Crash detector** (`analysis/crashes.py`, self-test: `--selftest`):

- **Definition A** (decides the hypotheses): drawdown or run-up from the 10-minute trailing extreme larger than k × σ_ref, where σ_ref = 0.118% is the robust SD of 10-minute returns over 100 control pilot days (`configs/sigma_ref.txt`). Every event is recorded with depth, speed, half-recovery time, recovery fraction after 10 minutes, maximum spread and minimum depth. `flash` = recovers half the move within 10 minutes. Unrecovered (L-shaped) moves are kept for H2.
- **Definition B** (secondary): Johnson's ≥10 ticks, >0.8%, ≤1.5 s. It essentially never fires in this market (0 per day in the control).

**Sweep** (`analysis/sweep.py`): 24 configurations, the same seeds (10001+) in every configuration, resumable.

| Factor | Levels |
|---|---|
| Market maker type | mechanical, psychological |
| Loss-averse share | 0, 10, 25, 50% |
| Shock | none, 25%, 100% of volume |

```bash
python3 analysis/sweep.py run main 500     # 12,000 days; rerun the same command to resume
python3 analysis/sweep.py collate main     # results/main/days.csv, events_A.csv, events_B.csv
```

## Phase 5: psychological market maker

### Phase 5: psychological market maker

Select it with `mm_type=1` (0 = mechanical). It is identical to the mechanical market maker except when it leaves the market:

- **At the inventory limit:** it compares "unload now" with "hold one more minute" using the prospect value of its session P&L. When profitable, it unloads like the mechanical market maker. When losing, it keeps absorbing inventory to get back to even, up to a hard cap of 2 × the limit.
- **Pain triggers (either one):** P&L below −L_pain, or a loss larger than R_pain within 60 s. The reference point is the P&L at session start, kept after suspensions.

Every withdrawal is logged with its reason, in the `id` field of the MMState record: 1 inventory limit, 2 pain level, 3 pain rate, 4 both, 5 hard cap.

**Individual thresholds:** each psychological market maker draws its own thresholds as median × exp(0.3 z), so they don't all panic at once (`pain_spread=0` gives identical thresholds, kept as a robustness check). The draw uses a separate generator, so each market maker's trading random stream still matches its mechanical counterpart.

**Pain thresholds** (median L_pain = 575, R_pain = 163 points per lot) are the 5th percentiles of mechanical market makers' deepest intraday P&L and worst 60 s loss over 400 market-maker-days. A psychological market maker therefore capitulates on about the worst 5% of days a mechanical one experiences.

**Calibration control** (`analysis/calibration_control.py`), no shock, 20 paired seeds:

| Metric | Result |
|---|---|
| Median spread, top-of-book depth, quoting share, daily volatility | Within 0.3% between the two types |
| Calm days (16 of 20) | Indistinguishable |
| Crash days | Psychological: 3 (lows of 63.60, 77.27, plus one upward flare); mechanical: 1 (low of 85.41), which the psychological market makers rode out |

This is preliminary: 20 days, and not a test of H1.

A 1-second depth record (type 7: quantity at the best bid and best ask) was added to the log for this control.

## Phase 4: loss-averse trader

### Phase 4: loss-averse traders and their neutral twins

A pool of 60 position traders (`n_pos`) is always present. Each holds one position of 100 at a time, entered at random with a market order and reviewed every 30 s on average. `la_share` sets how many of them are loss-averse; the rest are neutral twins, so only the exit rule changes between experimental conditions.

- **Neutral twin:** exits with constant probability 0.098 per review.
- **Loss-averse:** reference point = purchase price (VWAP of entry fills). Exit propensity = `0.07 * exp(4.5 * (v(g) - [v(g+d) + v(g-d)] / 2))`, comparing "sell now" with "hold one more review". Here v is the Tversky–Kahneman value function (α = 0.88, λ = 2.25), g the paper gain per unit in points, and d the expected move over one review, taken from the market clock's recent volatility.

Calibration, 4 seeds on the Phase 3 baseline:

| Measure | Loss-averse | Neutral | Reference |
|---|---|---|---|
| PGR / PLR ratio | 1.58 | 1.02 | Odean (1998): 14.8% / 9.8% = 1.51 |
| Mean holding time | 306 s | 298 s | matched by design |

Stylized-facts gate with the pool added: 19 of 20 days pass at `la_share=0`, and 20 of 20 at `la_share=0.5`.

`./build/sim` prints PGR, PLR and mean holding time for each trader type after the run.

## Phase 3: baseline passes the gate on 19 of 20 days

### Calibrated baseline

Run every experiment with the calibrated baseline in `configs/baseline.args`:

```bash
./build/sim 42 run.bin 6.5 lite $(cat configs/baseline.args)
```

Median results on 20 fresh full-day seeds:

| Metric | Value | Target |
|---|---|---|
| Daily volatility | 0.96% | about 1% |
| Hill tail index | 3.4 | about 3 |
| Excess kurtosis | 3.2 | positive |
| Return autocorrelation, lags 30–90 | about 0 | about 0 |
| Squared-return autocorrelation, lags 1 / 30 / 90 | 0.12 / 0.041 / 0.039 | positive, slowly decaying |
| Market maker quoting share | 98.8% | at least 80% |

Gate pass rate: 19 of 20 days.

### Model extension: volatility-driven activity

With Gao et al.'s agent types alone, volatility clustering died out within about 5 seconds. The only way the calibration could prolong it was by keeping market makers suspended most of the day.

The fix is one added assumption. The market clock tracks recent variance of 100 ms returns (EWMA over `tau_fast` seconds) against long-run variance (`tau_slow` = 1800 s). Noise traders' arrival rate and momentum traders' order probability are multiplied by `(recent / long-run)^eta`, clamped to [0.2, 5]. With `eta = 0` the model is exactly Gao's. The motivation is that order flow is self-exciting (Hawkes-type intensity), so busy periods follow busy periods. Market makers are not affected, because they are the experimental treatment.

### How it was calibrated

`analysis/calibrate.py` runs a random search plus local refinement over 11 parameters. Each set is scored by its distance to provisional 1-second stylized-fact targets, plus a constraint that market makers quote about 95% of the time. Without that constraint the search "passes" by keeping them suspended 89% of the day. The targets are provisional values, not fitted to real data.

### Phase 3 added

- Fundamental value: Ornstein–Uhlenbeck path on a fixed 1 s grid, owned by the market clock (agent 0), so for a given seed it is identical in every condition
- Market clock: every 100 ms it updates the momentum and volatility signals and logs a snapshot (best bid, best ask, fundamental)
- Fundamentalist and momentum traders (Gao Eq. 2 and 3)
- Volatility-driven activity (above)
- Lite log mode, the default: trades, market maker states and snapshots only, about 10 MB per simulated day
- `key=value` parameter overrides (see `PopulationConfig::set` in `src/agents.hpp`)
- `analysis/stylized_facts.py` (the gate) and `analysis/calibrate.py`

### Phase 2 (simulation core)

- Price-time priority matching engine (limit, market, cancel, partial fills)
- Event-driven kernel: one priority queue ordered by (time, sequence number), integer nanosecond clock
- One random generator per agent, seeded from (master seed, agent id), with hand-written distributions so runs reproduce across Mac and Linux
- Zero-intelligence traders and the mechanical market maker after Gao et al. (2024)
- Binary event log
- Tests: matching engine, byte-identical determinism, market maker state machine, fundamental path independence, activity wiring

Not yet: behavioral agents (Phases 4 and 5), sweep runner and analysis (Phases 6 and 7).

## Build and run

```bash
cmake -S . -B build
cmake --build build -j
./build/tests                                            # runs all checks
./build/sim 42 run.bin 6.5 lite $(cat configs/baseline.args)
python3 analysis/stylized_facts.py run.bin               # Phase 3 gate (needs numpy)
```

Arguments: seed, log path, session hours, log mode (`lite` or `full`), then any `key=value` overrides.

## Log format

Each event is one 38-byte little-endian record:

| Field | Type | Notes |
|---|---|---|
| t | int64 | nanoseconds since the open |
| type | uint8 | 1 add, 2 market, 3 cancel, 4 trade, 5 market maker state, 6 snapshot |
| side | uint8 | 0 buy, 1 sell; for trades, the aggressor |
| agent | uint32 | owner; for trades, the buyer |
| id | uint64 | order id; for trades, the seller's agent id; for snapshots, the fundamental in ticks |
| price | int64 | ticks (1 tick = 0.01); for state records, the new state (0 normal, 1 stressed, 2 suspended); for snapshots, the best bid |
| qty | int64 | quantity; for state records, the inventory; for snapshots, the best ask |

Empty book sides are written as INT64_MIN. In lite mode (the default), only types 4, 5 and 6 are written.

Read it in Python:

```python
import numpy as np
dt = np.dtype([("t","<i8"),("type","u1"),("side","u1"),("agent","<u4"),
               ("id","<u8"),("price","<i8"),("qty","<i8")])
events = np.fromfile("run.bin", dtype=dt)
```

## Parameter sources

Gao, Vytelingum, Weston, Luk, Guo (2024), *High-frequency financial market simulation and flash crash scenarios analysis*, JASSS 27(2) 8. Per-step probabilities from their 100 ms steps are converted to Poisson rates with rate = −ln(1 − p) / 0.1 s. Calibrated values in `configs/baseline.args` replace Gao's where the two differ.
