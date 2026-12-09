# 045 research (2026-12-09): the drain and over-time heal moves, Dream Eater, the sleep moves and Big Root; learners among the 88
# final-stage allowed species. Run: uv run python specs/045-drain-heal-offers/evidence/offer045.py (writes learners045.json to the session scratchpad).
from collections import defaultdict
from platsim.availability.ledger import build_ledger
from platsim.legality import movesources as MS
from platsim.optimizer import candidates as C
from platsim.decomp.moves import load_moves
from platsim.decomp.items import load_items
mv=load_moves()
targets=["MOVE_LEECH_SEED","MOVE_INGRAIN","MOVE_AQUA_RING","MOVE_WISH","MOVE_DREAM_EATER"]
for t in targets: r=mv[t]; print(t, r.effect, r.category, r.power, r.accuracy, r.pp)
sleep=[k for k,r in mv.items() if r.category=="CLASS_STATUS" and r.effect in ("BATTLE_EFFECT_STATUS_SLEEP","BATTLE_EFFECT_STATUS_SLEEP_NEXT_TURN")]
print("sleep moves", [(k, mv[k].accuracy, mv[k].effect) for k in sleep])
led=build_ledger()
for it in load_items().values():
    if it.hold_effect=="HOLD_EFFECT_LEECH_BOOST": print("item", it.const, it.key, it.effect_param, "copies", led.item_copies(it.const))
bc=MS.by_constant()
allowed=[c for c in bc if c.startswith("SPECIES_") and c!="SPECIES_NONE" and C.unavailable_reason(c, led) is None]
preds=MS._preds(); has_evo={p for sp,l in preds.items() for p,_ in l}
final=[c for c in allowed if c not in has_evo]
print("final-stage allowed", len(final))
L=defaultdict(list)
for sp in final:
    for m in targets+sleep:
        if MS.sources(sp, m, 100, led): L[m].append(sp)
for m in targets+sleep:
    print(m, len(L[m]), dict(collections.Counter(C.role_of(s)["role"] for s in L[m])))
de=set(L["MOVE_DREAM_EATER"]); anysleep=set().union(*(set(L[m]) for m in sleep))
both=sorted(de & anysleep); print("Dream Eater + own sleep move:", len(both), both)
print("DE sources sample", [(s, [str(x) for x in MS.sources(s,"MOVE_DREAM_EATER",100,led)][:2]) for s in sorted(de)[:4]])
for m in targets+sleep:
    print(m, "sample sources", [str(x) for x in MS.sources(L[m][0], m, 100, led)][:3] if L[m] else None)
# League: any sleep-immune / Insomnia; League mons using sleep moves or Grass types (Leech Seed fails on Grass)
mons=C._league_mons()
print("League mons", len(mons), "grass", sum(1 for o in mons if "TYPE_GRASS" in o.types), "insomnia/vital", [o.species for o in mons if o.ability in ("ABILITY_INSOMNIA","ABILITY_VITAL_SPIRIT")], "liquid ooze", [o.species for o in mons if o.ability=="ABILITY_LIQUID_OOZE"], "magic guard", [o.species for o in mons if o.ability=="ABILITY_MAGIC_GUARD"])
json.dump({m:L[m] for m in targets+sleep}, open("/tmp/claude-1000/s/467657096261/scratchpad/learners045.json","w"), indent=0)
