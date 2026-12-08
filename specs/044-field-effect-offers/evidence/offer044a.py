# 044a research (2026-12-08): field moves, their items and copies, and learners among the 88 final-stage allowed species.
# Run: uv run python specs/044-field-effect-offers/evidence/offer044a.py (writes learners044a.json to the session scratchpad).
import json, time
from collections import defaultdict
from platsim.availability.ledger import build_ledger
from platsim.legality import movesources as MS
from platsim.optimizer import candidates as C
from platsim.decomp.moves import load_moves
from platsim.decomp.items import load_items
mv=load_moves()
eff={}
for k,r in mv.items():
    if r.category=="CLASS_STATUS" and any(x in r.effect for x in ("WEATHER","REFLECT","LIGHT_SCREEN","RAIN","SUN","SANDSTORM","HAIL")):
        eff[k]=r.effect
print("moves:", json.dumps(eff, indent=0))
led=build_ledger()
items=load_items()
for it in items.values():
    if any(x in it.hold_effect for x in ("WEATHER","RAIN","SUN","SAND","HAIL","SCREEN","EXTEND")) or it.key in ("light_clay","heat_rock","damp_rock","smooth_rock","icy_rock"):
        print("item", it.const, it.key, it.hold_effect, "param", it.effect_param, "copies", led.item_copies(it.const))
bc=MS.by_constant()
allowed=[c for c in bc if c.startswith("SPECIES_") and c!="SPECIES_NONE" and C.unavailable_reason(c, led) is None]
preds=MS._preds(); has_evo={p for sp,l in preds.items() for p,_ in l}
final=[c for c in allowed if c not in has_evo]
print("final-stage allowed", len(final))
learners=defaultdict(list)
for sp in final:
    for m in eff:
        if MS.sources(sp, m, 100, led): learners[m].append(sp)
for m in eff:
    print(m, len(learners[m]), "roles:", dict(__import__("collections").Counter(C.role_of(s)["role"] for s in learners[m])))
# tm copies for these moves
from platsim.decomp.items import tm_moves
tm=tm_moves() if callable(tm_moves) else tm_moves
print("tm map type", type(tm))
try:
    for t,m in (tm.items() if isinstance(tm,dict) else []):
        if m in eff: print(t, m, "copies", led.tm_copies(t))
except Exception as e: print("tm err", e)
json.dump({m:learners[m] for m in eff}, open("/tmp/claude-1000/s/467657096261/scratchpad/learners044a.json","w"), indent=0)
