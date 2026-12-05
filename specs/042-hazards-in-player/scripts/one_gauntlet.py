"""042 (from 041). 041 T003/T012 (from 040): one full-log gauntlet of a team (seed derive_seed(master, 0, 0)), written as JSON, for the switch-off check."""
import json, sys
from pathlib import Path
from platsim.evaluate import load_and_validate, worker_team
from platsim.sim.pool import WorkerPool
from platsim.sim.seeds import derive_seed

team_file, policy, master, out = sys.argv[1:5]
team, led = load_and_validate(Path(team_file))
req = {"op": "gauntlet", "id": "one", "team": worker_team(team, led), "seed": derive_seed(master, 0, 0), "player_policy": policy,
       "opponent_policy": "decomp-ai", "stop_on_loss": True, "log": "full", "battle_style": "shift"}
with WorkerPool(1) as pool:
    r = pool.map([req])[0]
    r["sim_code_hash"] = pool.sim_code_hash
if not r.get("ok"):
    sys.exit(f"failed: {r.get('error')}")
Path(out).write_text(json.dumps(r))
print(policy, "cleared", r["cleared"], "battles", len(r["log"]), "lines", sum(len(l) for l in r["log"]), "hash", r["sim_code_hash"])
