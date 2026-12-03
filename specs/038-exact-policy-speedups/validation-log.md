# Validation log: feature 038, exact battle-player speedups (F, E, I)

Branch `038-exact-policy-speedups` from `main` ec8b49f, main checkout. Times US Eastern, read from the clock.

## Spec Kit stages (2026-12-02)

- The profile came first: `evidence/profile-REPORT5.md`.
- specify.
- clarify, with one question: an item that gains under 1% on its own is reverted.
- plan, then tasks.
- analyze, with 2 findings applied:
  - the control mode runs on one battle per policy, as FR-005 requires;
  - v2 is timed at the start and the end only.

## T001 Setup (4:58 PM EST)

The diff against `main` (`sim src data`) is empty. Before-values:
- `sim_code_hash` sha256:d68c96b8d10ac414a845578797afe32cf20834dd9806e7f8280848f6ea7858e7;
- `platsim_code_hash` sha256:b32198e67915886ea8e2f4254200d7b5c53e436924bf2e788f56e46b463245d5;
- ledger sha256:4e4ef950762e7d6d.

## T002 Baseline on `main`'s code (4:59:10 to 5:02 PM EST, alone; `evidence/bench/measure.sh main full`)

| Run | Result |
|---|---|
| v4, single process (`node sim/bench.mjs --policy expectimax2-v4`) | 1.9175, 1.9455, 1.9684, 1.9413, 1.9095 gauntlets/s; **median 1.9413**; 5.8 to 5.9 ms per decision |
| v2, single process | 1.2224 gauntlets/s, 10.05 ms per decision |
| `platsim bench --workers 16 --no-single` (v4) | 40 gauntlets in 7.03 s, 5.691 gauntlets/s |
| Profile harness under Shift (v4) | 1.9479 gauntlets/s |

- **Digests**: v4 `3c589a27…` and v2 `db6d20cf…`, both equal to the replay fixture. The pool's log digest `a54ad5b8…` equals the
  single-process log digest. Under Shift the digest is `ebf93dca…`, the profile's.
- **Noise**: the five v4 runs span 3.1% (1.9095 to 1.9684), more than the 1% bar.
- **Method change**: each decision uses **five runs per side and their medians** (`measure.sh` now runs five), not three as the
  tasks said.

## T003 to T006, US1 F: the bucketed merge (5:02 to 5:05 PM EST)

- **Scaffolding and F in one commit**. T003 and T004 were folded together because the control mode's first user is F.
  - `PLATSIM_X2_CHECK`, `X2_CHECK_STATS` and `x2Mismatch` are in place, and `mergeReference` is today's merge, rewritten so it does
    not write (it returns `{b, p}`).
  - `bench.mjs` reports `x2_check_stats`.
  - `dmgKeyReference` comes with US3.
- **Control smoke**: `PLATSIM_X2_CHECK=1 node bench.mjs --policy expectimax2-v4 --n 2`: mergeChecks 20,786, mismatches 0.
- **Tests**: `sim/test/policy_speedups.test.mjs` passes 4 of 4 (the constructed cases, 500 random lists against the reference, and
  the control mode on one Aaron battle per policy with the freeze guard on). Replay: 3 of 3 pass (v1, v2, v4), with the fixture
  unchanged.
- **Timing**, five v4 runs: 2.1492, 2.101, 2.089, 2.0463, 2.0435 gauntlets/s; **median 2.089, 1.0761× the baseline's 1.9413**.
  Digest `3c589a27…`. **Kept**: the 1% bar is met. The gain is larger than the profile's 3 to 4% estimate.

## T007 to T010, US2 E: the damage-outcome memo, **reverted** (5:06 to 5:10 PM EST)

- **Callers checked (T007)**: `execMove` (line ~883) and `matchupScore`'s `best` (line ~1354) only read the list. `applyHit` gets
  `o.dmg` and `o.berry` by value.
- **Built**: `X.outcomes` per decision, keyed per table entry `d`, then by `t.hp|t.maxhp|eff|berry`; the fixed-damage path was left
  uncached; deep-frozen under `PLATSIM_AI_FREEZE=1`; control mode and a corrupted-memo positive control.
- **Checks**: the tests passed 7 of 7. Replay passed 3 of 3, and 3 of 3 again under `PLATSIM_AI_FREEZE=1`.
- **Timing**, five v4 runs: 2.0929, 2.0919, 2.0887, 2.0628, 2.0632; **median 2.0887, 0.9999× US1's 2.089**. It is under the 1% bar,
  so it is **reverted** (clarification). The code was never committed. The patch is kept as `evidence/us2-E-reverted.patch`.
- **Why it doesn't pay**: building the four-part string key and the two Map lookups costs about as much as the 32-weight bucketing
  it skips.

## T011 to T013, US3 I: the damage-table key (5:10 to 5:18 PM EST)

- **Form (a)**, one short string with the stages, flags and slots packed into one integer:
  - control smoke: keyChecks 44,492, mismatches 0;
  - five runs: median **2.0968, 1.0037× US1**, under the bar.
- **Form (b)**, as the tasks prescribe when (a) misses: `X.dmg` maps the packed integer (stages base 13, five flag bits, both slots;
  below 2^53) to a Map from the short rest string (move, statuses, items, Metronome count).
  - Control: keyChecks 44,492, mismatches 0.
  - Replay: 3 of 3.
  - Five runs: median **2.1302, 1.0197× US1**, but spread over 6.7% (2.0481 to 2.1859).
- **Interleaved A/B** (5:15 to 5:18 PM EST), to separate the gain from drift: five pairs alternating the US1 code and form (b).
  - US1 median 2.0176; form (b) median 2.0699.
  - Form (b) won **every pair**: 1.0297, 1.0368, 1.0412, 1.0175, 1.0099; **median ratio 1.0297**.
  - **Kept**. US1's own figure also moved between sessions (2.089 at 5:04, 2.018 at 5:16), so pairs are the fairer test. The final
    measurement (T014) uses interleaving against `main` as well.
- **Tests**: `policy_speedups.test.mjs` passes 6 of 6, with the E tests removed:
  - every part of today's key distinguishes the new key, across 30 variants, through the one-to-one check;
  - the packed number stays a safe integer at its maxima;
  - positive control: a key that drops the stages is caught;
  - the child-process control on one Aaron battle per policy has `keyChecks > 0`.

  Replay passes 3 of 3 on the final code.

## T014 Final measurement, interleaved against `main`'s code (5:20:03 to 5:26:04 PM EST, alone; `evidence/bench/final.sh`)

Method: the two changed `sim` files were swapped between `main`'s version and the branch's version for each run. The batch restored
the branch's files and `cmp` verified them.

| Run | `main` | 038 | Ratio |
|---|---|---|---|
| v4 single process, 5 pairs | 1.8531, 1.8332, 1.8251, 1.8378, 1.8305 (median **1.8332**, 6.21 ms per decision) | 2.0797, 2.0774, 2.1206, 2.0822, 2.1041 (median **2.0822**, 5.29 ms per decision) | pairs 1.1223, 1.1332, 1.1619, 1.1330, 1.1495; **median 1.1332** |
| v2 single process | 1.1572 | 1.3030 | 1.126 |
| v4 pool, 16 workers | 7.211 s, 5.547 gauntlets/s | 6.640 s, 6.024 gauntlets/s | 1.086 |
| v4 under Shift (profile harness) | 1.8816 | 2.1399 | 1.137 |

- **Digests**: v4 `3c589a27…` and v2 `db6d20cf…` on both sides, equal to the fixture. The pool's log digest `a54ad5b8…` equals the
  single-process one. Under Shift the digest is `ebf93dca…` on both sides.
- **Control mode**: `PLATSIM_X2_CHECK=1`, v4 on the full set: mergeChecks 187,421, keyChecks 414,735, **mismatches 0**. The digest is
  unchanged.
- **SC-003 met**: 1.133× against the bar of 1.05×, and the pool is faster.
- **Gains by item**: F 1.076× and I 1.030×. Together they come to about 1.11×. The remaining 2% is session drift; the interleaved
  pairs are the figure of record.

## T015 Docs

- README: the 038 table.
- FUTURE-FEATURES section 7: 038 done, E killed, D and H left for 039.
- RUN-STATE: START HERE.

## T016 Gates (5:27 PM to 7:16 PM EST, alone; `evidence/gates.txt`)

- **Diffs**: the vendored engine diff against `main` is empty. The `sim` diff is three files: `bench.mjs`, `policy/expectimax2.mjs` and
  the new test file.
- **Hashes**:
  - `sim_code_hash` sha256:854622d6042afd2b6801d284e8007b03c82f3c9e62b924c86388a5719c4c85ee (was d68c96b8…);
  - `platsim_code_hash` unchanged at b32198e6…;
  - ledger unchanged at sha256:4e4ef950762e7d6d.
- **Node `npm test`, first run (5:27 PM)**: exit 1, 477 pass, **1 fail**. The failure was the 017 test "damage inputs from the root
  adapter's memo". It counted entries with `X.dmg.size`, which after I counts only the outer groups (18). The test was fixed to sum
  the inner maps. This changes a test only, and `sim_code_hash` is unchanged, because the test files are not in it.
- **Node `npm test`, rerun**: exit 0, **478 pass**, 0 fail.
- **Full `uv run pytest -q --durations=25`** (5:29 PM to 7:14 PM EST): exit 0, **708 passed**, 4 xfailed, in 1:45:09, against 037's
  1:47:14.
- **Fast mode**: not run separately, because the full run contains every fast-mode test.
