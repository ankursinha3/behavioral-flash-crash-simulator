# Extend the market-maker robustness variants to seeds 10101-10500 at 0% loss-averse. Resumable.
import sys; sys.path.insert(0, "analysis"); import sweep
MM = ("eta0", "spread0", "level_only", "rate_only", "rest600", "rest2400", "band2")
sweep.ROBUST = [c for c in sweep.ROBUST if c["variant"] in MM and c["la_share"] == 0]
sweep.FIRST_SEED = 10101
sweep.run("robust", 400, int(sys.argv[1]), reverse=len(sys.argv) > 2)
