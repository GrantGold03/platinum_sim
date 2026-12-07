import json, re, sys, time
from collections import defaultdict
from platsim.availability.ledger import build_ledger
from platsim.legality import movesources as MS
from platsim.optimizer import candidates as C
from platsim.decomp.moves import load_moves
src=open("sim/policy/expectimax2.mjs").read()
def table(name):
    m=re.search(r"const %s = \{(.*?)\};"%name, src, re.S); return set(re.findall(r"(\w+):\s*\{", m.group(1)))
SELF=table("SELF_BOOSTS"); DROPS=table("FOE_DROPS")
DROPS2={e for e in DROPS if e.endswith("_2")}
STATUS={"STATUS_SLEEP","STATUS_PARALYZE","STATUS_POISON","STATUS_BADLY_POISON","STATUS_BURN","STATUS_SLEEP_NEXT_TURN"}
HEAL={"RESTORE_HALF_HP","HEAL_HALF_MORE_IN_SUN","HEAL_HALF_REMOVE_FLYING_TYPE","REST"}
GROUP={}
for e in SELF|{"MAX_ATK_LOSE_HALF_MAX_HP"}: GROUP[e]="setup"
for e in STATUS: GROUP[e]="inflict"
for e in HEAL: GROUP[e]="heal"
GROUP["PROTECT"]="protect"; GROUP["STEALTH_ROCK"]="rocks"; GROUP["TOXIC_SPIKES"]="tspikes"
for e in DROPS2: GROUP[e]="drop2"
mv=load_moves()
offered={k:GROUP[r.effect.removeprefix("BATTLE_EFFECT_")] for k,r in mv.items() if r.category=="CLASS_STATUS" and r.effect.removeprefix("BATTLE_EFFECT_") in GROUP}
print("one-stage drops not offered:", sorted(DROPS-DROPS2))
led=build_ledger(); bc=MS.by_constant()
allowed=[c for c in bc if c.startswith("SPECIES_") and c!="SPECIES_NONE" and C.unavailable_reason(c, led) is None]
preds=MS._preds(); has_evo={p for sp,l in preds.items() for p,_ in l}
final=[c for c in allowed if c not in has_evo]
t=time.time()
learners=defaultdict(list)
for sp in final:
    for m in offered:
        if MS.sources(sp, m, 100, led): learners[m].append(sp)
print("secs", round(time.time()-t,1))
by=defaultdict(list)
for m,g in offered.items(): by[g].append((len(learners[m]), m))
for g in sorted(by):
    print(f"\n{g}: "+", ".join(f"{m[5:].title()} {n}" for n,m in sorted(by[g],reverse=True) if n))
    z=[m[5:].title() for n,m in by[g] if not n]
    if z: print("  no final-stage learner:", ", ".join(sorted(z)))
json.dump({m:learners[m] for m in offered}, open("/tmp/claude-1000/s/599879628998/scratchpad/learners043.json","w"))
