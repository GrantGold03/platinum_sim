# Validation log: feature 039, exact trainer-AI speedups (D, H)

Branch `039-exact-ai-speedups` from `main` a4ec8d8 (038 merged), in the main checkout. Times are US Eastern, read from the clock.

## Spec Kit stages (2026-12-03, 2:20 PM EST on)

- specify, from the v4 profile's callers (`evidence/profile-D-callers.txt`, `profile-H-callers.txt`).
- clarify: no critical ambiguity, so no question was asked (recorded in the spec).
- plan and tasks.
- analyze: 0 critical. 1 low, applied in T004: the adapter's record also covers the names `createAdapter` resolves at setup, as the
  spec's US1 lists.

## T001 Before-values

- `sim_code_hash` sha256:854622d6042afd2b6801d284e8007b03c82f3c9e62b924c86388a5719c4c85ee (038's).
- Ledger sha256:4e4ef950762e7d6d.
- The diff against `main` is empty.
- T002: `runs/039-evidence/bench/ab.sh` takes interleaved pairs of whole `sim/ai` snapshots, restores the working copy and verifies
  it.

## T003 to T006, US1 D: constants hoisted (2:30 to 2:45 PM EST)

- **Helper**: `constants.mjs` `hoisted(C, build)` caches one frozen record per (table, builder), with a last-table fast path.
- **Codemod** (`evidence/codemod39.py`): inside the chosen functions it rewrites each literal-name lookup (`K(ai, 'X')`, `mv('X')`,
  `C('X')`, `K(ctx, 'X')`, `K('X')`) to `KR.X`, and it generates each module's builder as an object literal.
  - `calcdamage.mjs`: `calcDamage` and `moveType`, 27 names.
  - `choose.mjs`: `battlerHeldItemEffect`, `moveImprisoned` and `checkInvalidMoves`, 17 names.
  - `cmds/battler.mjs`: `battlerSpeed` and `LoadBattlerAbility`, 25 names.
  - `adapter.mjs`: all of `createAdapter`, 78 names, resolved once per adapter. This includes its setup names (the analyze fix).

  Non-literal lookups, such as `K(ctx, n)` over a name list, are unchanged.
- **Tests**:
  - replay, AI golden, adapter and AI damage-command tests: 55 of 55 pass;
  - `sim/test/ai_speedups.test.mjs`: 2 of 2. After one Aaron battle per policy, the four records are built and every field equals
    `Constants.get`, 147 or more fields. A second table gets its own record. Positive control: a wrong field is caught.
- **A/B against `main`'s code**, five interleaved pairs:
  - `main`: 2.1817, 2.2287, 2.2139, 2.164, 2.1897;
  - D: 2.3309, 2.3001, 2.3346, 2.322, 2.317.

  Pair ratios 1.0684, 1.032, 1.0545, 1.073, 1.0581; **median 1.0581**, all pairs won. Digest `3c589a27…`. **Kept.**
