"""kPly2=2 on the full panel and kPly2=4 on three teams, each paired with v4 and heavy."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from r0_baseline import SIDES, pair
def load(team, policy):
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", policy)
    p = SIDES / f"{team}__{safe}__2000.json"
    return json.loads(p.read_text()) if p.exists() else None
rows = []
for c, teams in (("expectimax2-v4?kPly2=2", ("b2thr", "b2", "check", "stall", "heal", "rain", "ref", "bench")),
                 ("expectimax2-v4?kPly2=4", ("b2thr", "stall", "rain"))):
    for team in teams:
        e = load(team, c); v4 = load(team, "expectimax2-v4"); hv = load(team, "expectimax2-v4?kRoot=8&kPly2=2&floor=0")
        e["key"] = c; a, b = pair(e, v4), pair(e, hv)
        cnt = e["counts"]; fails = sum(cnt["failed"].values())
        rows.append({"team": team, "candidate": c, "rate": a["a_rate"], "v4_rate": a["b_rate"], "vs_v4": [a["a_only"], a["b_only"], a["p"]],
                     "vs_heavy": [b["a_only"], b["b_only"], b["p"]], "gps": e["gauntlets_per_s"], "v4_gps": v4["gauntlets_per_s"],
                     "failed": cnt["failed"]})
        print(f"| {team} | {c.split('?')[1]} | {a['a_rate']:.4f} | {a['b_rate']:.4f} | {a['a_only']} / {a['b_only']}, p {a['p']:.3g} | "
              f"{b['a_only']} / {b['b_only']}, p {b['p']:.3g} | {e['gauntlets_per_s']:.2f} vs {v4['gauntlets_per_s']:.2f} | {fails} |")
Path(__file__).resolve().parents[2].joinpath("runs/v5-r0/ply2.json").write_text(json.dumps(rows, indent=1))
