# Validation log: 044a the optimizer offers the field-effect moves with their items

## T001 Start (10:33 AM EST, 2026-12-08)

- Branch `044-field-effect-offers` = `main` d135027 plus docs; `git diff --stat main -- sim src data pokemon-showdown` empty.
- Hashes: sim sha256:7466511727d3782..., platsim sha256:28a4f6542ce6da9...; ledger sha256:5fb6fea51f6ce310 (85 entries).
- Scripts: `acceptance.py` (new, from 043's: sides `main`, `branch`, `branch-off`, `check-main`, `check`, `check-off`; `--compare`
  for SC-003 on both teams and FR-013). Research script kept in `evidence/offer044a.py` (R1's learner counts).

## T002 Pre-feature runs (unchanged code; 10:33 to 10:59 AM EST)

- `acceptance.py --side main`: B2 quick winner Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/51/50/50/50/53, clear
  0.9280 (n 500), expected average final level 51.69, 701 s (screen 368, level search 176.5, confirm 93.2). The same winner and
  levels as 043's acceptance. Role check: twelve sets (setup and Toxic per member), all indistinguishable, none adopted; 5.3 to 11.5 s
  each.
- `acceptance.py --side check-main` (Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario; seed `043-check`): 58/57/58/59/58/55,
  clear 0.9200 (n 500), average final 58.06, 891 s (level search 295.5). Role check: Milotic's Hydro Pump, Ice Beam, Recover, Toxic
  adopted (300 paired runs, 37.5 s); Gardevoir's and Lucario's Toxic sets not buildable (TM06 taken); the rest not adopted. So the
  check team exercises the rule "a member adopted in phase 1 is not a field setter" (Milotic learns Rain Dance and Hail).
- Copies in `evidence/pre/` (result.json, state.json, the acceptance records).
