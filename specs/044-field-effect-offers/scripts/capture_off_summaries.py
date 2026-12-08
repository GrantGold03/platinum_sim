"""044a T004: capture today's (main d135027, status offers on) MemberCandidates.summary() for Garchomp, Floatzel, Rotom and
Blissey at Lv 55, and move_value for every attack of the standing teams' species, so the switch-off tests can prove that
`field_offers=False` and `move_value(weather=None)` reproduce them. Run once on the unchanged code.

usage: uv run python specs/044-field-effect-offers/scripts/capture_off_summaries.py
"""
import json
from pathlib import Path

from platsim.availability.ledger import build_ledger
from platsim.decomp.moves import load_moves
from platsim.legality.models import LegalityOptions
from platsim.optimizer import candidates as C

REPO = Path(__file__).resolve().parents[3]
OUT_S = REPO / "tests" / "fixtures" / "field_offers_off_summaries.json"
OUT_V = REPO / "tests" / "fixtures" / "move_values_main.json"
LEVEL = 55
B2 = ["garchomp", "infernape", "staraptor", "rotom", "floatzel", "weavile"]
CHECK = ["roserade", "blissey", "gliscor", "milotic", "gardevoir", "lucario"]
OTHERS = ["lucario", "gyarados", "togekiss", "luxray", "heracross", "roserade"]  # extra coverage of types and categories

led = build_ledger().with_options(LegalityOptions())
out = {"level": LEVEL, "team": [], "summaries": {}}
b2 = tuple(C.resolve_species(B2, led))
chk = tuple(C.resolve_species(CHECK, led))
out["team"] = list(b2)
for c in b2:
    if c in ("SPECIES_GARCHOMP", "SPECIES_FLOATZEL", "SPECIES_ROTOM"):
        out["summaries"][c] = C.member_candidates(c, C.variants(c, led)[0], LEVEL, led, team=b2).summary()
out["check_team"] = list(chk)
out["check_summaries"] = {"SPECIES_BLISSEY": C.member_candidates("SPECIES_BLISSEY", C.variants("SPECIES_BLISSEY", led)[0],
                                                                 LEVEL, led, team=chk).summary()}
OUT_S.write_text(json.dumps(out, indent=1, sort_keys=True))
mv = load_moves()
vals = {}
for c in sorted(set(b2) | set(chk) | set(C.resolve_species(OTHERS, led))):
    for v in C.variants(c, led):
        for m in C.legal_moves(v, 100, led):
            if C.is_attack(mv[m]) or m in C.OFFERED_VARIABLE:
                vals[f"{c}|{m}"] = C.move_value(c, m, LEVEL)
OUT_V.write_text(json.dumps({"level": LEVEL, "values": vals}, sort_keys=True))
print(f"wrote {OUT_S.name} ({len(out['summaries']) + 1} members) and {OUT_V.name} ({len(vals)} values)")
