"""041 T002: the check team (research R3): B4 (037's b4-bigroot.json) with Roserade on Leech Seed / Ingrain / Giga Drain /
Sludge Bomb (Big Root), Milotic with Aqua Ring for Waterfall, Bronzong replaced by Gardevoir 60 (Wish, Hypnosis, Dream Eater,
Psychic; Sitrus Berry). Rebuilt through realize and checked by the independent validator."""
import json, sys
from pathlib import Path
from platsim.availability.ledger import build_ledger
from platsim.optimizer import resources as R
from platsim.legality.validator import validate, format_violations
from platsim.evaluate import load_and_validate

src = json.load(open('runs/037-evidence/teams/b4-bigroot.json'))
led = build_ledger()
plan = {
    'roserade': (['leech_seed', 'ingrain', 'giga_drain', 'sludge_bomb'], 'big_root', 'ABILITY_NATURAL_CURE', 60),
    'milotic': (['aqua_ring', 'hydro_pump', 'ice_beam', 'aqua_tail'], 'sitrus_berry', 'ABILITY_MARVEL_SCALE', 59),
    'bronzong': None,
}
specs, levels = [], []
for b in src['builds']:
    sp = b['species']
    if sp == 'bronzong':
        specs.append(R.MemberSpec('SPECIES_GARDEVOIR', 'own', ('MOVE_WISH', 'MOVE_HYPNOSIS', 'MOVE_DREAM_EATER', 'MOVE_PSYCHIC'),
                                  'sitrus_berry', 'ABILITY_SYNCHRONIZE', 'tie_default'))
        levels.append(60)
        continue
    moves, item, ab, lv = plan.get(sp) or ([m['move'] for m in b['moves']], b.get('held_item'), b['ability'], b['start_level'])
    specs.append(R.MemberSpec(f"SPECIES_{sp.upper()}", 'own', tuple(f"MOVE_{m.upper()}" for m in moves), item, ab,
                              b.get('ability_reason')))
    levels.append(lv)
real = R.realize(tuple(specs), levels, led)
if isinstance(real, R.Refusal):
    sys.exit(f"refused: {real.reason}")
v = validate(real.team, led, None)
if v:
    sys.exit("validator: " + format_violations(v))
out = Path('runs/041-evidence/teams/check.json')
out.write_text(json.dumps(real.team.to_dict(), indent=1))
team, l2 = load_and_validate(out)
for b in json.load(open(out))['builds']:
    print(b['species'], b['start_level'], b.get('held_item'), b['ability'], [(m['move'], m['detail']) for m in b['moves']])
print('resource_use', json.load(open(out)).get('resource_use'))
