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

## T020 to T021 The stall gap (6:52 to 7:10 PM EST)

- Stall team (`scripts/build_stall_team.py`, `runs/043-evidence/teams/stall.json`): 042's check team, Blissey Lv 58 Sitrus Berry
  Natural Cure with Softboiled (Chansey Lv 12), Toxic (TM06), Protect (TM17), Stealth Rock (TM76) in place of Ice Beam, Fire Blast,
  Thunderbolt, Stealth Rock. realize and the independent validator accept it.
- Pairing control: 300 pairs, the check team twice, 0 / 0 discordant: OK.
- **2,000 paired gauntlets** (Shift, expectimax2-v4, master `043-stall`, 6:53 to 6:58 PM): **stall 0.7125 [0.6923, 0.7319] against
  the attack set 0.8855 [0.8708, 0.8987]**; 147 / 493 discordant pairs, McNemar exact p 1.4e-44: the attack set is better.
  Losses: stall Cynthia 562, Lucian 13; attack set Cynthia 222, Lucian 7.
- Blissey's moves: stall Protect 2,854, Soft-Boiled 2,169 (265 failed at full HP), Toxic 1,012 (26 failed), Stealth Rock 736 (26
  failed); attack set Fire Blast 4,880, Ice Beam 2,819, Stealth Rock 2,368 (390 failed), Thunderbolt 534.
- Reading: with today's two-turn player, the Support set costs about 17 points of clear rate, almost all at Cynthia. Protect is the
  most used move (the look-ahead sees one safe turn, not the plan), Toxic is used about once per battle Blissey plays. The role check
  can only adopt it if it measures better, so it will not on these teams; the gap is evidence for the retune (FR-012).
- Instrument note: the first two runs counted no Blissey moves (the log writes `BLISSEY`, and Showdown names the move `Soft-Boiled`);
  the counter was fixed and the run repeated three times on the same seeds, with identical outcomes each time.

## T019, T022, T023 Acceptance (7:10 to 7:46 PM EST)

- **branch-off** (`--no-status-offers`, 7:10 to 7:21): the B2 winner Garchomp, Infernape, Staraptor, Rotom, Floatzel, Weavile at
  52/51/50/50/50/53, clear 0.9280, average 51.69, 644 s; six setup entries as main's, none adopted. `--compare`: **SC-003 identical**
  to main once the volatile fields are removed.
- **branch** (offers on, 7:21 to 7:32): the same winner and levels, clear 0.9280, average 51.69, 678 s (level search 169.0 s against
  136.1 s: twelve entries, each Attacker's setup set and its Toxic set, about 5.5 s each after the first). None adopted (all
  indistinguishable, one batch each). **FR-014: pass** (winner identical, 0 role sets adopted, 51.69 against 51.69).
- **check** (offers on, Roserade, Blissey, Gliscor, Milotic, Gardevoir, Lucario; seed `043-check`; 7:32 to 7:46; 835 s, level search
  269 s against main's 130 s):
  - Roles: attacker, support, bulky, bulky, attacker, attacker.
  - Blissey (Support): Softboiled / Toxic / Protect / Stealth Rock "current better" (one batch); Ice Beam with Softboiled / Toxic /
    Protect and with Softboiled / Toxic / Stealth Rock indistinguishable. Gliscor (Bulky): three sets indistinguishable.
  - **Milotic (Bulky): Hydro Pump / Ice Beam / Recover / Toxic, Sitrus Berry, adopted after three batches** (15/10 p 0.42; 32/19
    p 0.092; 51/29 p 0.018; 0.887 against 0.813 over 300 pairs; 32.1 s).
  - Gardevoir: Calm Mind "current better"; its Toxic set and Lucario's are not buildable (TM06, one copy, now Milotic's): skipped.
  - The descent from the new winner reached lower levels (56/55/56/57/56/53, then confirm stepped up to 58/57/58/59/58/55, 0.846). At
    confirmation the existing runner-up comparison (unchanged since before 043) found the runner-up better at those levels (0.920
    against 0.846, 500 pairs, p 0.0006), so **the reported team is the runner-up and carries no status move**. Main did the same (its
    winner 0.846 against the runner-up 0.968). Result: 58/57/58/59/58/55, clear 0.9200, average final **58.06 against main's 58.54**.
  - Reading: the role check works as specified (an adoption only on paired evidence; the copy limit resolved by skipping), but on this
    team the adopted set did not survive the final comparison, and the lower levels come from the runner-up riding the new winner's
    descent. Whether a status set should be carried into the runner-up comparison is not in 043's scope; noted for 044.

## T026 Gates (7:48 to 9:35 PM EST), T027 merge

- `git diff main -- sim/`: empty (FR-015, FR-009).
- Node `npm test` (in `sim/`): **535 pass, 0 fail, exit 0** (7:48 to 7:50 PM).
- Full `uv run pytest -q --durations=25`: **770 passed, 4 xfailed, 1 warning in 1 h 44 min, exit 0** (7:50 to 9:35 PM).
  Record: `evidence/gates.txt`, `evidence/pytest-gate.txt`.
- Merge rule: FR-014 passed (T022) and both gates passed: merged to `main`.
