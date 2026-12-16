import json, sys
sys.path.insert(0, "research/v5-retune"); sys.path.insert(0, "src")
import r0_baseline as R
from platsim.sim.seeds import derive_seed
out = sys.argv[1]
for team in ["stall", "heal", "bench", "ref", "rain"]:
    seeds = [derive_seed(f"v5-r0|{team}", i, 0) for i in range(2000)]
    json.dump({"team": R.team_requests(team), "seeds": seeds, "opp": R.OPPONENT}, open(f"{out}/{team}_reqs.json", "w"))
    print(team, len(seeds), seeds[0])
