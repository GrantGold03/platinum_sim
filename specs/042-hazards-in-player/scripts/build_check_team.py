"""042 T002: the check team (research R3): 041's check team with Blissey's Water Pulse replaced by Stealth Rock (TM76) and
Roserade's Ingrain by Toxic Spikes (Roselia Lv 28). Rebuilt through realize and checked by the independent validator."""
import json, sys
from pathlib import Path
from platsim.availability.ledger import build_ledger
from platsim.optimizer import resources as R
from platsim.legality.validator import validate, format_violations
from platsim.evaluate import load_and_validate

src = json.load(open('runs/041-evidence/teams/check.json'))
led = build_ledger()
swap = {('blissey', 'water_pulse'): 'stealth_rock', ('roserade', 'ingrain'): 'toxic_spikes'}
specs, levels, done = [], [], set()
for b in src['builds']:
    sp = b['species']
    moves = []
    for m in b['moves']:
        k = (sp, m['move'])
        moves.append(swap.get(k, m['move']))
        if k in swap:
            done.add(k)
    reason = b.get('ability_reason') or 'tie_default'
    specs.append(R.MemberSpec(f"SPECIES_{sp.upper()}", 'own', tuple(f"MOVE_{m.upper()}" for m in moves), b.get('held_item'),
                              b['ability'], reason))
    levels.append(b['start_level'])
if done != set(swap):
    sys.exit(f"swaps not applied: {set(swap) - done}")
real = R.realize(tuple(specs), levels, led)
if isinstance(real, R.Refusal):
    sys.exit(f"refused: {real.reason}")
v = validate(real.team, led, None)
if v:
    sys.exit("validator: " + format_violations(v))
out = Path('runs/042-evidence/teams/check.json')
out.write_text(json.dumps(real.team.to_dict(), indent=1))
team, l2 = load_and_validate(out)
for b in json.load(open(out))['builds']:
    print(b['species'], b['start_level'], b.get('held_item'), b['ability'], [(m['move'], m['detail']) for m in b['moves']])
print('resource_use', json.load(open(out)).get('resource_use'))
