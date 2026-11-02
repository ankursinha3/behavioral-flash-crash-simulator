# Behavioral Flash Crash Simulator

Do psychologically realistic market makers and loss-averse traders change the frequency and shape of flash crashes in a high-fidelity limit order book? This repo is the C++ simulator for that research project.

## Status: Phase 2 (simulation core)

Done:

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

Read it in Python:

```python
import numpy as np
dt = np.dtype([("t","<i8"),("type","u1"),("side","u1"),("agent","<u4"),
               ("id","<u8"),("price","<i8"),("qty","<i8")])
events = np.fromfile("run.bin", dtype=dt)
```

## Parameter sources

Gao, Vytelingum, Weston, Luk, Guo (2024), *High-frequency financial market simulation and flash crash scenarios analysis*, JASSS 27(2) 8. Per-step probabilities from their 100 ms steps are converted to Poisson rates with rate = −ln(1 − p) / 0.1 s.
