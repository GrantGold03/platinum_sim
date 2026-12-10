"""046 acceptance: the hitClear knob on the v5 R0 panel (research R5).

usage: uv run python specs/046-move-hit-clear/scripts/acceptance.py identity   # SC-002: v4 on b2 and stall, 200 each, vs main's R0 sides
       uv run python specs/046-move-hit-clear/scripts/acceptance.py panel      # SC-003..005: reference and candidate, 8 teams, 2,000 each
       uv run python specs/046-move-hit-clear/scripts/acceptance.py report

Reuses research/v5-retune/r0_baseline.py (its panel, seeds "v5-r0|<team>", run_side and pair) with its cache folder moved to
runs/046-evidence/sides/, so R0's main-hash caches in runs/v5-r0/sides/ are never overwritten.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "research" / "v5-retune"))
import r0_baseline as R0  # noqa: E402

OUT = REPO / "runs" / "046-evidence"
R0.SIDES = OUT / "sides"  # never the R0 folder
REF = "expectimax2-v4?kPly2=2"
CAND = "expectimax2-v4?kPly2=2&hitClear=1"
PANEL = R0.TEAM_ORDER


def identity(pool) -> bool:
    ok = True
    for team in ("b2", "stall"):
        e = R0.run_side(pool, team, R0.team_requests(team), "v4", 200)
        main = json.loads((REPO / "runs/v5-r0/sides" / f"{team}__expectimax2-v4__2000.json").read_text())
        seeds_eq = e["first_seeds"] == main["first_seeds"][:200]
        disc = sum(a != b for a, b in zip(e["cleared"], main["cleared"][:200]))
        print(f"identity {team}: first_seeds equal {seeds_eq}; discordant {disc} of 200 "
              f"(branch {sum(e['cleared'])}, main {sum(main['cleared'][:200])}); branch hash {e['sim_code_hash']} main {main['sim_code_hash']}",
              flush=True)
        ok &= seeds_eq and disc == 0
    return ok


def load(team: str, policy: str) -> dict:
    import re

    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", policy)
    return json.loads((R0.SIDES / f"{team}__{safe}__2000.json").read_text())


def report() -> int:
    rows, md = [], ["# 046 panel: reference vs reference + hitClear", "", f"Written {R0.eastern_now()}; 2,000 paired gauntlets per side.", "",
                    "| team | reference | + hitClear | only cand / only ref | p | verdict | failed moves ref / cand | gauntlets/s ref / cand |",
                    "|---|---|---|---|---|---|---|---|"]
    tot = {"ref": [0, 0.0], "cand": [0, 0.0]}
    for team in PANEL:
        r, c = load(team, REF), load(team, CAND)
        r["key"], c["key"] = "ref", "cand"
        p = R0.pair(c, r)
        rows.append({**p, "ref_gps": r["gauntlets_per_s"], "cand_gps": c["gauntlets_per_s"],
                     "ref_failed": r["counts"]["failed"], "cand_failed": c["counts"]["failed"]})
        for k, e in (("ref", r), ("cand", c)):
            tot[k][0] += e["n"]
            tot[k][1] += e["wall_s"]
        md.append(f"| {team} | {p['b_rate']:.4f} | {p['a_rate']:.4f} | {p['a_only']} / {p['b_only']} | {p['p']:.3g} | {p['verdict']} | "
                  f"{sum(r['counts']['failed'].values())} / {sum(c['counts']['failed'].values())} | {r['gauntlets_per_s']:.2f} / {c['gauntlets_per_s']:.2f} |")
    rate = {x["team"]: x for x in rows}
    gap_ref = rate["check"]["b_rate"] - rate["stall"]["b_rate"]
    gap_cand = rate["check"]["a_rate"] - rate["stall"]["a_rate"]
    speed = {k: n / w for k, (n, w) in tot.items()}
    md += ["", f"Stall gap (check - stall): reference {gap_ref:.4f}, + hitClear {gap_cand:.4f}.",
           f"Speed over the panel: reference {speed['ref']:.2f}, + hitClear {speed['cand']:.2f} gauntlets/s "
           f"({100 * (speed['cand'] / speed['ref'] - 1):+.1f}%)."]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.json").write_text(json.dumps({"pairs": rows, "stall_gap": {"ref": gap_ref, "cand": gap_cand}, "speed": speed,
                                                 "end": R0.eastern_now()}, indent=1))
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


def main(argv=None) -> int:
    mode = (argv or sys.argv[1:] or ["report"])[0]
    if mode == "report":
        return report()
    R0.assert_idle()
    from platsim.sim.pool import WorkerPool

    with WorkerPool(16) as pool:
        R0.log(f"046 {mode}: start {R0.eastern_now()}; pool {pool.size}, sim_code_hash {pool.sim_code_hash}")
        if mode == "identity":
            return 0 if identity(pool) else 1
        if mode == "panel":
            for team in PANEL:
                reqs = R0.team_requests(team)
                for pol in (REF, CAND):
                    R0.run_side(pool, team, reqs, pol, 2000)
            R0.log(f"046 panel: end {R0.eastern_now()}")
            return 0
    raise SystemExit(f"unknown mode {mode}")


if __name__ == "__main__":
    sys.exit(main())
