"""Pair each budget candidate with v4 and with heavy on the decomposition teams (R0 supplement)."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from r0_baseline import SIDES, pair
def load(team, policy):
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", policy)
    return json.loads((SIDES / f"{team}__{safe}__2000.json").read_text())
C = ["expectimax2-v4?kRoot=8", "expectimax2-v4?kPly2=2", "expectimax2-v4?floor=0", "expectimax2-v4?kRoot=8&floor=0"]
rows = []
for team in ("b2thr", "b2", "rain"):
    v4 = load(team, "expectimax2-v4"); hv = load(team, "expectimax2-v4?kRoot=8&kPly2=2&floor=0")
    for c in C:
        e = load(team, c); e["key"] = c
        a, b = pair(e, v4), pair(e, hv)
        rows.append({"team": team, "candidate": c, "rate": a["a_rate"], "vs_v4": [a["a_only"], a["b_only"], a["p"]],
                     "vs_heavy": [b["a_only"], b["b_only"], b["p"]], "gps": e["gauntlets_per_s"]})
        print(f"| {team} | {c.split('?')[1]} | {a['a_rate']:.4f} | {a['a_only']} / {a['b_only']}, p {a['p']:.3g} | "
              f"{b['a_only']} / {b['b_only']}, p {b['p']:.3g} | {e['gauntlets_per_s']:.2f} |")
Path(__file__).resolve().parents[2].joinpath("runs/v5-r0/decomposition.json").write_text(json.dumps(rows, indent=1))
