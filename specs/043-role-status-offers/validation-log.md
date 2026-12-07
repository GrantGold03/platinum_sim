# Validation log: 043 the optimizer offers status moves by each species' role

## T001 Start (6:08 PM EST, 2026-12-07)

- Branch `043-role-status-offers` = `main` 9ab976b plus docs; `git diff --stat main -- sim src data pokemon-showdown` empty.
- Hashes: sim sha256:74665117..., platsim sha256:ea869bd6...; ledger sha256:5fb6fea51f6ce310 (85 entries).
- Scripts: `acceptance.py` (new, from 042's: sides `main`, `branch`, `branch-off`, `check-main`, `check`; `--compare` for SC-003 and
  FR-014); `paired_policies.py` and `build_check_team.py` copied from 042; `capture_off_summaries.py` (T004's fixture, run on the
  unchanged code: `tests/fixtures/role_offers_off_summaries.json`, Garchomp, Blissey, Gliscor at Lv 55).
- Research scripts kept in `evidence/`: `offer043.py` (R1's groups and learner counts), `power043.py` (clarify Q3's simulation).

## T002 Pre-feature runs (unchanged code; 6:08 to 6:30 PM EST)

- `acceptance.py --side main`: B2 quick winner Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at 52/51/50/50/50/53, clear
  0.9280 (n 500), expected average final level 51.69, 661 s (screen 375, level search 135.5, confirm 88.4). The same winner and levels
  as 042's acceptance. Setup check: six sets, all indistinguishable, none adopted.
- `acceptance.py --side check-main` (Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario; seed `043-check`): 57/56/59/59/58/59,
  clear 0.9680 (n 500), average final 58.54, 646 s (level search 130.3). Setup check: Roserade +Growth, Blissey +Defense Curl, Gliscor
  +Swords Dance indistinguishable; Gardevoir +Calm Mind "current better"; none adopted.
- Copies in `evidence/pre/` (result.json, state.json, the acceptance records).
- Note for the design: today a Bulky or Support member's setup set (e.g. Blissey's Defense Curl) is tested; under 043 a non-Attacker's
  sets are its role shapes (Bulky keeps a heal + setup shape; Support has none), so that test is replaced, not repeated.
