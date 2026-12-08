"""043 T020: the stall team (research R10): 042's check team with Blissey's set replaced by its first Support role set
(Softboiled, Toxic, Protect, Stealth Rock). Rebuilt through realize and checked by the independent validator.

usage: uv run python specs/043-role-status-offers/scripts/build_stall_team.py
"""
import json
import sys
from pathlib import Path

from platsim.availability.ledger import build_ledger
from platsim.evaluate import load_and_validate
from platsim.legality.validator import format_violations, validate
from platsim.optimizer import resources as R

REPO = Path(__file__).resolve().parents[3]
src = json.loads((REPO / "runs/042-evidence/teams/check.json").read_text())
led = build_ledger()
STALL = ("MOVE_SOFTBOILED", "MOVE_TOXIC", "MOVE_PROTECT", "MOVE_STEALTH_ROCK")
specs, levels = [], []
for b in src["builds"]:
    sp = b["species"]
    moves = STALL if sp == "blissey" else tuple(f"MOVE_{m['move'].upper()}" for m in b["moves"])
    specs.append(R.MemberSpec(f"SPECIES_{sp.upper()}", "own", moves, b.get("held_item"), b["ability"],
                              b.get("ability_reason") or "tie_default"))
    levels.append(b["start_level"])
real = R.realize(tuple(specs), levels, led)
if isinstance(real, R.Refusal):
    sys.exit(f"refused: {real.reason}")
v = validate(real.team, led, None)
if v:
    sys.exit("validator: " + format_violations(v))
out = REPO / "runs/043-evidence/teams/stall.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(real.team.to_dict(), indent=1))
load_and_validate(out)
for name, path in (("check", REPO / "runs/042-evidence/teams/check.json"), ("stall", out)):
    for b in json.loads(path.read_text())["builds"]:
        if b["species"] == "blissey":
            print(name, b["species"], b["start_level"], b.get("held_item"), b["ability"],
                  [(m["move"], m["source_kind"], m["detail"]) for m in b["moves"]])
