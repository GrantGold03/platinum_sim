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
