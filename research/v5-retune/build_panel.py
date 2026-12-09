"""v5 retune R0: build the measurement panel's team files (docs/v4-retune-research.md, sections 4 and 5).

usage: uv run python research/v5-retune/build_panel.py

Writes runs/v5-r0/teams/<name>.json (TeamCandidate dicts, each realized under the copy limits and checked by the independent
validator) and runs/v5-r0/teams/panel.json (name -> path and how it was built). No battle is run here; the threshold team is
calibrated separately (calibrate_threshold.py).

  bench    tests/fixtures/policy_benchmark_team.json (018's benchmark; worker-shaped, copied as is)
  ref      tests/fixtures/reference_team.json (018's reference; Gardevoir knows Wish: 041's heal team)
  b2       the 045 B2 quick winner at its levels (runs/045-evidence/b2-branch)
  check    the 045 check-team winner at its levels (Milotic Recover + Toxic; runs/045-evidence/check-branch)
  stall    043's stall team (Blissey Softboiled / Toxic / Protect / Stealth Rock; runs/043-evidence/teams/stall.json)
  rain     the B2 winner as 044a's rain weather team with Rotom the setter (Thunder, Rain Dance, Damp Rock; every teammate
           re-ranked under rain), at the B2 levels
  heal     the check winner with 045's sets: Roserade Leech Seed + Big Root, Blissey Sing + Dream Eater (043's item), Gardevoir
           Wish, at the check levels
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "runs" / "v5-r0" / "teams"


def winner_and_levels(run_dir: Path):
    from platsim.optimizer import resources as R

    st = json.loads((run_dir / "state.json").read_text())
    res = json.loads((run_dir / "result.json").read_text())
    winner = R.spec_from_json(st["stages"]["level_search"]["winner_after_setup"])
    levels = [b["start_level"] for b in res["team"]["builds"]]
    return winner, levels, res


def realize_write(specs, levels, led, name: str, note: str, panel: dict) -> None:
    from platsim.legality.validator import validate
    from platsim.optimizer import resources as R

    r = R.realize(tuple(specs), list(levels), led)
    if isinstance(r, R.Refusal):
        raise SystemExit(f"{name}: not buildable: {r.reason}")
    v = validate(r.team, led)
    if v:
        raise SystemExit(f"{name}: validator: {v}")
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(r.team.to_dict(), indent=1))
    panel[name] = {"path": str(path.relative_to(REPO)), "how": note, "levels": list(levels),
                   "moves": [[m for m in s.moves] for s in specs], "items": [s.item for s in specs]}
    print(f"{name}: {[(s.species[8:], s.item) for s in specs]} at {levels}", flush=True)


def main() -> int:
    from platsim.availability.ledger import build_ledger
    from platsim.legality.models import LegalityOptions
    from platsim.optimizer import candidates as C
    from platsim.optimizer import resources as R
    from platsim.optimizer import run as RUN

    OUT.mkdir(parents=True, exist_ok=True)
    led = build_ledger().with_options(LegalityOptions())
    panel: dict = {}
    shutil.copy(REPO / "tests/fixtures/policy_benchmark_team.json", OUT / "bench.worker.json")
    panel["bench"] = {"path": "tests/fixtures/policy_benchmark_team.json", "how": "018's benchmark team (worker-shaped)"}
    panel["ref"] = {"path": "tests/fixtures/reference_team.json", "how": "018's reference team; Gardevoir knows Wish (041)"}

    for name, d in (("b2", "b2-branch"), ("check", "check-branch")):
        winner, levels, res = winner_and_levels(REPO / "runs/045-evidence" / d)
        path = OUT / f"{name}.json"
        path.write_text(json.dumps(res["team"], indent=1))
        panel[name] = {"path": str(path.relative_to(REPO)), "how": f"045 {d} winner at its levels", "levels": levels}
        print(f"{name}: {[b['species'] for b in res['team']['builds']]} at {levels}", flush=True)
    shutil.copy(REPO / "runs/043-evidence/teams/stall.json", OUT / "stall.json")
    panel["stall"] = {"path": str((OUT / "stall.json").relative_to(REPO)), "how": "043's stall team (042's check team, Blissey stall set)"}

    def wteam(specs, lv):
        r = R.realize(tuple(specs), list(lv), led)
        return None if isinstance(r, R.Refusal) else r

    # rain: the B2 winner as a weather team, Rotom the setter (044a's slot-4 rain entry)
    winner, levels, _ = winner_and_levels(REPO / "runs/045-evidence/b2-branch")
    consts = tuple(s.species for s in winner)
    cands, _ = RUN._build_cands(consts, led, min(levels) - 5)
    rotom = next(i for i, s in enumerate(winner) if s.species == "SPECIES_ROTOM")
    built = RUN.weather_team(winner, cands, "rain", (rotom,), levels, led, consts, wteam)
    if built is None:
        raise SystemExit("rain team not buildable")
    realize_write(built[0], levels, led, "rain", "B2 winner as a rain weather team, Rotom setter (044a R6)", panel)

    # heal: the check winner with 045's sets
    winner, levels, _ = winner_and_levels(REPO / "runs/045-evidence/check-branch")
    consts = tuple(s.species for s in winner)
    cands, _ = RUN._build_cands(consts, led, min(levels) - 5)
    alt = list(winner)
    for sp, br_free in (("SPECIES_ROSERADE", True), ("SPECIES_BLISSEY", False), ("SPECIES_GARDEVOIR", False)):
        i = next(j for j, s in enumerate(winner) if s.species == sp)
        s = winner[i]
        hs = RUN.heal_set(s, cands[i][s.variant], None, br_free, levels[i])
        if "result" in hs:
            raise SystemExit(f"heal team: {sp} {hs['result']}")
        item = RUN.heal_item(s, hs["moves"], hs["raised"], br_free, led, consts, levels[i])
        alt[i] = R.MemberSpec(s.species, s.variant, tuple(hs["moves"]), item, s.ability, s.ability_reason)
    realize_write(alt, levels, led, "heal", "check winner with 045's sets: Roserade Leech Seed + Big Root, Blissey Sing + "
                  "Dream Eater, Gardevoir Wish", panel)
    (OUT / "panel.json").write_text(json.dumps(panel, indent=1))
    print(f"wrote {OUT / 'panel.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
