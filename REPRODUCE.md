# Reproducing the paper

Every number in the paper comes from the commands below. Runs are deterministic: the same seed gives a
byte-identical log on macOS and Linux.

## 1. Build and test (about 1 minute)

```bash
g++ -std=c++20 -O2 src/main.cpp -o build/sim        # or: cmake -S . -B build && cmake --build build -j
g++ -std=c++20 -O2 tests/tests.cpp -o build/tests && (cd build && ./tests)
pip install -r requirements.txt
python3 analysis/crashes.py --selftest
python3 analysis/stats.py --selftest
```

## 2. Frozen inputs (already in the repo; rerun only to check them)

| File | Made by | Seeds |
|---|---|---|
| `configs/baseline.args` | `analysis/calibrate.py` (random search) | 1001+ |
| `configs/sigma_ref.txt` | `python3 analysis/pilot.py 100` | 5001-5100 |

## 3. Experiments

| Run | Command | Days | Time on 4 cores |
|---|---|---|---|
| Main sweep | `python3 analysis/sweep.py run main 500` | 12,000 | about 1.5 h |
| Robustness | `python3 analysis/sweep.py run robust 100` | 8,000 | about 1 h |

Both are resumable: rerun the same command after an interruption. Results are one JSON per day in
`results/<name>/<config>/<seed>.json`; raw logs are deleted after analysis.

## 4. Tables and figures

```bash
python3 analysis/sweep.py collate main && python3 analysis/stats.py main       # results/main/stats.md
python3 analysis/sweep.py collate robust && python3 analysis/stats.py robust   # results/robust/stats.md
python3 analysis/figures.py main robust                                        # paper/figures/
```

## 5. Baucells confirmation (400 extra seeds for one variant)

```bash
python3 -c "import sys; sys.path.insert(0,'analysis'); import sweep; \
sweep.ROBUST=[c for c in sweep.ROBUST if c['variant']=='baucells']; sweep.run('robust', 500, 4)"
```

Seeds 10101-10500 are the confirmation set; 10001-10100 were the discovery set. The interaction did not
replicate (see `paper/results/baucells_confirmation.txt`).

## 6. Extensions (market-maker variants at 500 seeds; five-fold position-trader pool)

```bash
python3 analysis/extend_robust.py 4          # 7 market-maker variants, 0% loss-averse, seeds 10101-10500 (11,200 days)
python3 -c "import sys; sys.path.insert(0,'analysis'); import sweep; \
sweep.ROBUST=[c for c in sweep.ROBUST if c['variant']=='dose5']; sweep.run('robust', 500, 4)"   # 4,000 days
python3 analysis/sweep.py collate robust && python3 analysis/stats.py robust
python3 analysis/robust500.py                # results/robust/h1_500.md and .csv (Table 6, Figure 5)
python3 analysis/figures.py main robust
```

## 7. Withdrawal timing and the experimental market's stylized facts

```bash
python3 analysis/exit_timing.py run 300 && python3 analysis/exit_timing.py report   # 1,200 days; results/timing/report.md (Table 5)
python3 analysis/facts_table.py 100                                                 # Table 1, experimental-market column
```
