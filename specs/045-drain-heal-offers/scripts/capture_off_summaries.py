"""045 T004: capture today's (main d1a7f5d, status and field offers on) MemberCandidates.summary() for the check team's Milotic,
Blissey, Gardevoir and Roserade and B2's Garchomp at Lv 55, so the switch-off tests can prove that `heal_offers=False` reproduces
them. Run once on the unchanged code.

usage: uv run python specs/045-drain-heal-offers/scripts/capture_off_summaries.py
"""
import json
from pathlib import Path

from platsim.availability.ledger import build_ledger
from platsim.legality.models import LegalityOptions
from platsim.optimizer import candidates as C

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "tests" / "fixtures" / "heal_offers_off_summaries.json"
LEVEL = 55
B2 = ["garchomp", "infernape", "staraptor", "rotom", "floatzel", "weavile"]
CHECK = ["roserade", "blissey", "gliscor", "milotic", "gardevoir", "lucario"]

led = build_ledger().with_options(LegalityOptions())
b2 = tuple(C.resolve_species(B2, led))
chk = tuple(C.resolve_species(CHECK, led))
out = {"level": LEVEL, "team": list(b2), "check_team": list(chk), "summaries": {}, "check_summaries": {}}
out["summaries"]["SPECIES_GARCHOMP"] = C.member_candidates("SPECIES_GARCHOMP", C.variants("SPECIES_GARCHOMP", led)[0], LEVEL,
                                                           led, team=b2).summary()
for c in ("SPECIES_MILOTIC", "SPECIES_BLISSEY", "SPECIES_GARDEVOIR", "SPECIES_ROSERADE"):
    out["check_summaries"][c] = C.member_candidates(c, C.variants(c, led)[0], LEVEL, led, team=chk).summary()
OUT.write_text(json.dumps(out, indent=1, sort_keys=True))
print(f"wrote {OUT.name} (5 members)")
