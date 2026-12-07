"""043 T004: capture today's (main 9ab976b) MemberCandidates.summary() for Garchomp, Blissey and Gliscor at Lv 55 in a B2-like team,
so the switch-off test can prove `status_offers=False` reproduces them. Run once on the unchanged code.

usage: uv run python specs/043-role-status-offers/scripts/capture_off_summaries.py
"""
import json
from pathlib import Path

from platsim.availability.ledger import build_ledger
from platsim.legality.models import LegalityOptions
from platsim.optimizer import candidates as C

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tests" / "fixtures" / "role_offers_off_summaries.json"
SPECIES = ["garchomp", "blissey", "gliscor"]
TEAM = ["garchomp", "blissey", "gliscor", "milotic", "gardevoir", "lucario"]
LEVEL = 55

led = build_ledger().with_options(LegalityOptions())
team = tuple(C.resolve_species(TEAM, led))
out = {"level": LEVEL, "team": list(team), "summaries": {}}
for c in [x for x in team if x.removeprefix("SPECIES_").lower() in SPECIES]:
    v = C.variants(c, led)[0]
    out["summaries"][c] = C.member_candidates(c, v, LEVEL, led, team=team).summary()
OUT.write_text(json.dumps(out, indent=1, sort_keys=True))
print(f"wrote {OUT} ({len(out['summaries'])} members)")
