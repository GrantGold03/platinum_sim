# Validation log: 032 seeds-test timestamp flake

Times are US Eastern, read from `date`.

## T001 Baseline (2026-11-30, 12:03:31 PM to 12:06:11 PM EST, alone on the machine)

- `main` = HEAD = `50133742d5a2300599d8a0305c6164e9b6344bcc`; `git diff main --stat -- sim src pyproject.toml`: empty.
- Hashes: `sim_code_hash` sha256:d305a55582d8a59722f853216eb8e82489d7cf924f3a14c218656671425f7e4a,
  `platsim_code_hash` sha256:1ba2df1f7529ab03fce2e13d5db56b6a6d105dc6f084aa501126d36692d6bc74 (both equal 031's gate values).
- Node suite `cd sim && npm test`: exit 0, `# tests 417`, `# pass 417`, `# fail 0`, 155 s.
- **417 vs the 418 recorded at 031's gate, same code.** Diffing the test names of 031's saved run
  (`specs/031-h4-kings-rock/evidence/us1/node.log`) against today's: the only difference is an entry `test/ai_fixtures.mjs`, a
  helper module (no tests) that a bare `node --test` picks up as a test file and counts once. `npm test` (`node --test
  test/*.test.mjs`) does not. So the real tests are the same 417; the count depends on the invocation. This feature's gates
  use `npm test`; the baseline for SC-002 is therefore 417 (the spec's "418" is that same set counted the other way).

## T002 to T004 The change and its proof (12:06 to 12:07 PM EST)

- T002: `play()` returns `stripTimestamps(battle.log).join('\n')` (imported from `../gauntlet.mjs`); header comment says why.
  The same-seed equality, the different-seed control and the `|turn|` check now all see the stripped log.
- T003: new test "timestamp lines are the only lines the comparison ignores" (hand-made logs; raw differ, stripped equal;
  exact kept lines including `|-message|see |t:|5`; a log with no `|t:|` lines unchanged).
- T004 (SC-001), scripts and logs in `evidence/t004/`:
  - `selfcheck_old.test.mjs`, the self-check with the old raw comparison: **exit 1**, `not ok`, diff on `|t:|100` vs
    `|t:|101` / `|t:|102` only.
  - Reproducing the real flake: `Date.now` shifted +1 s between the two same-seed replays. `main`'s test
    (`old_seeds.test.mjs`): **exit 1**, `not ok 2 - Showdown accepts a derived seed and replays identically`, the diff is
    only `|t:|1796058435` vs `|t:|1796058436` lines. The new test under the same shift (`new_seeds.test.mjs`): **exit 0**,
    3/3 pass. This confirms the cause (R1) and that the fix removes it.
  - The real file: `node --test test/seeds.test.mjs` exit 0, 3 tests, 3 pass, 0 fail.

## T008 Scope and hashes (12:08 PM EST)

- `git diff main --stat -- sim src pyproject.toml`: only `sim/test/seeds.test.mjs` (20 insertions, 1 deletion). Engine diff
  empty (FR-006).
- `sim_code_hash` sha256:d305a555…f7e4a, `platsim_code_hash` sha256:1ba2df1f…bc74: both equal the T001 values (SC-004).

## T006, T007 Gates (12:07:53 PM to 12:32:22 PM EST, alone; `evidence/gates/`)

- T006 Node `npm test`, five runs in a row: each exit 0, `# tests 418`, `# pass 418`, `# fail 0` (417 baseline + the new
  self-check), 2 m 30 s to 2 m 40 s each (SC-002). No `not ok` line in any run log.
- T007 fast pytest `uv run pytest -m "not battle_sim" -q`: exit 0, **650 passed, 32 deselected, 4 xfailed** in 687 s (SC-003).
  650 + 32 = 682, equal to 031's full run. Under the owner's new rule this is the merge gate (the battle worker is not affected).

## T009 Docs (12:33 PM EST)

README (Node command `npm test`, merge rule rewritten, fast-mode and Node counts, battle set 32, flake note replaced),
FUTURE-FEATURES item 7 marked done, RUN-STATE START HERE rewritten for 032 and the new gate rule; the flake trap dropped.
