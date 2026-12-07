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

## T003 to T018 Implementation (6:30 to 6:55 PM EST)

- T003: `OptimizeRequest.status_offers` (default True), `--no-status-offers`; in the fingerprint and the result's request only when
  False. `src/platsim/web/` has no request-options list (only the result view reads `battle_style`): nothing to add there.
- T005 to T013: `role_of`, `status_group`, `status_value`, `offered_status_moves`, `ROLE_SHAPES`, `_role_sets` in `candidates.py`;
  `member_candidates(..., status_offers=True)`; the allocation's gain probes build without role sets (same attack lists, less work).
  **Amendment to R3** (recorded in research.md): with the leaf status penalty alone, Sing (55% x 0.25) scored above Toxic (90% x 0.12)
  for Blissey; the inflict value now adds the residual damage over a 4-turn stay (poison and burn 4/8, bad poison 10/16). The unit
  test that caught it is kept.
- Role sets on the two teams at Lv 52: B2's six are Attackers (setup set; Toxic; Stealth Rock or Thunder Wave as the third shape);
  Blissey (Support) first Softboiled, Toxic, Protect, Stealth Rock; Gliscor (Bulky) Roost + Toxic, Roost + Swords Dance, ...;
  Milotic (Bulky) Recover + Toxic, ...; Lucario has only a Toxic set (no setup move it can learn before the Champion scores).
- T014 to T016: `_paired(start=)`, `sequential_verdict`, `role_set_item` (R7), `_role_check`; per-entry wall times in state.json
  (`timing.setup_check_entries_s`), not in result.json. Off: the loop before 043, verbatim.
- T017: `EvaluationReport.member_roles` (in result.json only when set); the CSV and the spreadsheet gain a `Role` column after
  `Species` only then; the heuristics sentence names the role rule as search tuning.
- T018: `tests/unit/test_role_offers.py` 61 passed; the unit suite **584 passed, 4 xfailed in 254 s, exit 0** (6:45 to 6:49 PM).
  One existing test changed: `tests/unit/test_marginal_coverage.py`'s fake `member_candidates` accepts the new keyword.
  `tests/integration/test_optimize_small.py` asserts every setup-check entry carries `kind` (runs in the full gate).
  Team build time with offers on: 5.7 s and 5.8 s (B2, check team; at most as before).
