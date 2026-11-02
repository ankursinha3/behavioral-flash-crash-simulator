# Behavioral Flash Crash Simulator

Do psychologically realistic market makers and loss-averse traders change the frequency and shape of flash crashes in a high-fidelity limit order book? This repo is the C++ simulator for that research project.

## Status: Phase 3 (baseline validation) in progress

Phase 3 added:

- Fundamental value: Ornstein–Uhlenbeck path on a fixed 1 s grid, owned by the market clock (agent 0), so for a given seed it is identical in every condition
- Market clock: every 100 ms it updates the momentum signals and logs a snapshot (best bid, best ask, fundamental)
- Fundamentalist and momentum traders (Gao Eq. 2 and 3)
- Lite log mode, the default: trades, market maker states and snapshots only, about 10 MB per simulated day instead of 780 MB
- `key=value` parameter overrides on the command line (see `PopulationConfig::set` in `src/agents.hpp`)
- `analysis/stylized_facts.py`: the Phase 3 gate

### Calibration status

`analysis/calibrate.py` does a random search plus local refinement over 9 parameters. Each parameter set is scored by its distance to provisional 1-second stylized-fact targets, plus a constraint that market makers quote at least about 95% of the time. Without that constraint, the search passes the gate by keeping market makers suspended 89% of the day, which defeats the purpose of the study.

Best constrained set so far:

```
mm_quote_rate=2.648 mm_cancel_rate=0.6278 mm_edge=14.33 mm_inv_limit=3364 gamma=76.03
beta_long=0.2649 beta_short=0.08552 zi_rate=0.283 fund_sigma=0.3232
```

Median results on 20 fresh full-day seeds:

| Metric | Value | Target |
|---|---|---|
| Hill tail index | 3.3 | about 3 |
| Excess kurtosis | 9.4 | positive |
| Return autocorrelation, lags 30–90 | about 0 | about 0 |
| Squared-return autocorrelation, lag 1 | 0.14 | positive |
| Squared-return autocorrelation, lag 30 | 0.012 | above the 0.013 noise band |
| Market maker quoting share | 90% | at least 80% |
| Daily volatility | 0.47% | about 1% |

Gate pass rate: 9 of 20 days. Volatility clustering at 30 seconds is borderline, and volatility is low. `mm_edge` sits at the top of its search range.

Phase 2 (simulation core) done:

- Price-time priority matching engine (limit, market, cancel, partial fills)
- Event-driven kernel: one priority queue ordered by (time, sequence number), integer nanosecond clock
- One random generator per agent, seeded from (master seed, agent id), with hand-written distributions so runs reproduce across Mac and Linux
- Zero-intelligence traders (log-normal distance from mid)
- Mechanical market maker after Gao et al. (2024): normal, stressed, suspended
- Binary event log
- Tests: matching engine, byte-identical determinism, market maker state machine

Not yet: fundamental value process, fundamentalist and momentum agents (Phase 3), behavioral agents (Phases 4 and 5), sweep runner and analysis (Phases 6 and 7).

## Build and run

```bash
cmake -S . -B build
cmake --build build -j
./build/tests                 # runs all checks
./build/sim 42 run.bin 6.5    # seed, log path, session hours
./build/sim 42 run.bin 6.5 lite mm_quote_rate=1 mm_cancel_rate=2   # with overrides
python3 analysis/stylized_facts.py run.bin                         # Phase 3 gate (needs numpy)
```

## Log format

Each event is one 38-byte little-endian record:

| Field | Type | Notes |
|---|---|---|
| t | int64 | nanoseconds since the open |
| type | uint8 | 1 add, 2 market, 3 cancel, 4 trade, 5 market maker state |
| side | uint8 | 0 buy, 1 sell; for trades, the aggressor |
| agent | uint32 | owner; for trades, the buyer |
| id | uint64 | order id; for trades, the seller's agent id |
| price | int64 | ticks (1 tick = 0.01); for state records, the new state (0 normal, 1 stressed, 2 suspended) |
| qty | int64 | quantity; for state records, the inventory |

Type 6 records are 100 ms snapshots: price = best bid, qty = best ask (INT64_MIN when that side is empty), id = fundamental value in ticks. In lite mode (the default), only types 4, 5 and 6 are written.

Read it in Python:

```python
import numpy as np
dt = np.dtype([("t","<i8"),("type","u1"),("side","u1"),("agent","<u4"),
               ("id","<u8"),("price","<i8"),("qty","<i8")])
events = np.fromfile("run.bin", dtype=dt)
```

## Parameter sources

Gao, Vytelingum, Weston, Luk, Guo (2024), *High-frequency financial market simulation and flash crash scenarios analysis*, JASSS 27(2) 8. Per-step probabilities from their 100 ms steps are converted to Poisson rates with rate = −ln(1 − p) / 0.1 s.
