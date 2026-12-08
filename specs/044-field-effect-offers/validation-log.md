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

## T003 to T016 Implementation (11:00 AM to 1:40 PM EST)

- T003: `OptimizeRequest.field_offers` (default True), `--no-field-offers`; in the fingerprint and `provenance.optimizer.request`
  only when False; passed through `_build_cands` (pass A and B) and the allocation's `_rebuild`. The web form builds requests from
  the defaults (as for 043), so web jobs get the offers.
- T004: `scripts/capture_off_summaries.py` run at 11:02 AM on `main`'s code (`git diff main -- src` empty):
  `tests/fixtures/field_offers_off_summaries.json` (Garchomp, Floatzel, Rotom in B2; Blissey in the check team; Lv 55) and
  `tests/fixtures/move_values_main.json` (458 attack values for the B2, check and six other species).
- T005 to T010 (candidates.py): `move_value(..., weather=)` on a separate code path (the `None` path is unchanged: the 458 values
  are bit-identical); `_field_offers` (weather attacks for n = 1 to 4 per weather by `_best_attacks` over the weather's own
  `pool_by_marginal`, the 043 role sets' rule; weather sets; screen options); `league_weather_terms`, `screen_values`, `team_chip`,
  `field_plan`. Deviation from research R3's wording: the sets come from `_best_attacks` (exhaustive best subset of the weather
  pool, repaired) rather than `rank_sets` / `choose_sets` with k = 1: the same rule 043's role sets use, and equal to the top
  ranked set after repair. `weather_attacks` holds the best 1 to 4 attacks (data-model.md said four) so a teammate with status
  moves gets its best remaining-slot subset, not a truncation.
- Probe (B2, Lv 55): rain leads (best value 0.350: Floatzel +0.326, Rotom +0.167 under rain), then hail (0.153), then sun (0.047);
  sand has no positive setter (the team's chip outweighs the League's). Rotom is the only screen setter (both screens, value 0.5,
  loss 0: Thunderbolt and Shadow Ball already give its full coverage). Check team: rain (0.386, Milotic first), hail, sun; screen
  setter Gardevoir (both screens, 0.381), then Blissey (Light Screen). League terms: rain +0.026 (Flint's Fire moves), sun -0.017,
  hail chip 0.5 (no League mon immune), sand chip 0.328. Candidate build with offers on: 2.1 s against 1.4 s off (B2), 1.6 s
  against 1.3 s (check team).
- Every B2 rain learner learns Rain Dance only by TM18 (one copy): no two-setter rain team can be built on B2 (test).
- Sandstorm: legal for exactly Steelix, Garchomp and Probopass among the 88 final-stage species (R1's three level-up learners;
  TM37 0 copies). Hippowdon (Sand Stream) is never a sand setter.
- T011 to T015 (run.py): `weather_team`, `_field_phase`, the `play` closure inside `_role_check` (043's sequential rule, seeds
  `<seed>|setup` from run index b*N, the current team's outcome cache), phase-1 adoptions tracked; module docstring stage 5 (and
  the stale "expectimax2-v2" and "4 x confirm_min" wording fixed: the strong player is `req.player_policy`, default v4; the
  confirm cap is max(DEFAULT_MAX_RUNS, 4 x confirm_min) with the straddle extension capped by `borderline_max_runs`); the
  heuristics sentence (on only). Item sources: an adopted rock and Light Clay get their source label (test).
- T016, first run (11:10 AM to 12:28 PM): `uv run pytest -q tests/unit tests/integration/test_optimize_small.py
  tests/integration/test_optimize_adaptive.py`: **3 failed, 607 passed, 4 xfailed in 4,662 s**. (1) `test_marginal_coverage`'s
  fake `member_candidates` lacked the new keyword (fixed in the test). (2, 3) both determinism tests: result.json differed
  between runs. Cause: the field entries carried their wall time (`seconds`), and the role-check entries are copied into
  result.json's provenance. Fixed: the time stays in state.json's `setup_check_entries_s` only (one per played entry, as 043);
  the acceptance script reads it from there; a unit test asserts no entry carries `seconds`.
- T016, second run (12:30 to 1:42 PM): the two integration tests: `test_optimize_adaptive` passed (result.json identical across
  worker counts under adaptive confirmation); `test_optimize_small` passed its byte-identity check (16 and 7 workers) and then
  failed 043's own assertion that every role-check entry has kind `setup` or `role`. The assertion is extended to the field kinds
  (field entries after the role sets', none carrying `seconds`); the rest of that test (the final team's legality) runs at the
  full gate (T022). The unit files: `test_field_offers.py` and `test_marginal_coverage.py` 44 passed.

## T017 The switch-off (1:43 to 2:13 PM EST)

- `acceptance.py --side branch-off` (B2, `--no-field-offers`): 52/51/50/50/50/53, clear 0.9280, average 51.69, 787 s.
- `acceptance.py --side check-off`: 58/57/58/59/58/55, clear 0.9200, average 58.06, 976 s (Milotic's role set adopted as on main).
- `--compare`: **SC-003 b2-branch-off vs b2-main: identical; check-branch-off vs check-main: identical** (without the volatile
  fields; exit 0). FR-008's second half: `tests/unit/test_role_offers.py` (043's `--no-status-offers` switch-off among them) 61
  passed.

## T018, T019 Acceptance with the offers on (2:13 to 2:43 PM EST)

- `acceptance.py --side branch` (B2): 52/51/50/50/50/53, clear 0.9280, average 51.69, 785 s (level search 229.8 s against 176.5 s
  on main). Phase 1 as on main (twelve sets, none adopted). Field phase, seven entries, 100 paired runs each, none adopted: rain on
  Staraptor (value 0.355; Return, Aerial Ace, Close Combat, Rain Dance) and Rotom (0.355; Thunder, Shadow Ball, Charge Beam, Rain
  Dance), both indistinguishable; hail on Floatzel (0.155) indistinguishable and Weavile (0.133) current better; sun on Infernape
  (0.052) and Staraptor, current better; Rotom's screens (Thunderbolt, Shadow Ball, Light Screen, Reflect, Light Clay; 0.5)
  indistinguishable. Field entries' play time 45.3 s in all (6.3 to 6.6 s each).
- `acceptance.py --side check`: 58/57/58/59/58/55, clear 0.9200, average 58.06, 970 s (level search 357.2 s against 295.5 s).
  Phase 1 as on main (Milotic's Recover/Toxic set adopted). Field phase: rain on Milotic skipped (adopted in phase 1), then Blissey
  (0.430; Ice Beam, Water Pulse, Thunder, Rain Dance) and Roserade (0.428), indistinguishable; hail on Milotic skipped, Blissey
  (0.186) indistinguishable after 4 batches (400 runs); sun on Roserade (Solar Beam set) current better and Blissey
  indistinguishable; Gardevoir's screens (0.400) indistinguishable. Field play time 69.3 s.
- `--compare`: SC-003 identical on both teams; **FR-013 pass** (winner, levels, moves and items identical; no field set adopted;
  51.69 against 51.69). Extra run time (FR-014, SC-005): about 45 s of field tests on B2 (+53 s level search) and 69 s on the check
  team (+62 s level search), one quick run each on a shared machine, so the level-search deltas carry run-to-run noise.
- Finding (search tuning, R4): a setter whose own attacks lose nothing ties with the members the weather helps, since the team
  value counts everyone's gain; ties go to the lower slot, so Staraptor (gain 0) was B2's first rain setter ahead of Rotom and
  Floatzel. The role check decides adoption either way; noted for the retune.
- Copies in `evidence/` (b2-branch, b2-branch-off, check-branch, check-branch-off, the acceptance records).

## T020, T021 Docs (2:40 to 2:44 PM EST)

- README: the 044a section (offers, weather teams, screens, the field phase, the scoring rule as search tuning, what is not valued,
  the measured result and cost, `--no-field-offers`, the v1/v2 note), the flag in the commands table, the 043 bullet's "not offered"
  list updated, a Known-limitations bullet. FUTURE-FEATURES: 044a done, next 044b; a retune note. RUN-STATE: START HERE.

## T022 Gates (2:44 to 4:41 PM EST)

- `git diff main -- sim/`: empty (FR-012; greedy and the player unchanged, FR-009).
- `(cd sim && npm test)`: **535 tests, 535 pass, 0 fail, exit 0** (2:44 to 2:46 PM).
- `uv run pytest -q --durations=25`: **794 passed, 4 xfailed, 1 warning in 6,908 s (1 h 55 min), exit 0** (2:46 to 4:41 PM). The
  warning is a third-party deprecation (`fastapi/testclient.py`: Starlette's httpx client). 794 = 770 at 043's gate plus 24 new
  tests in `test_field_offers.py`. Record: `evidence/gates.txt`.

## T023 Merge

- FR-013, SC-003 and both gates pass: `main` fast-forwarded to the branch and pushed (owner's standing merge rule).
