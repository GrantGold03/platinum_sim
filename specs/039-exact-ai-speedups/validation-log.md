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

## T003 to T006, US1 D: constants hoisted (A/B 2:25:01 to 2:28:05 PM EST; commit 6c9e273 at 2:28 PM)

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

## T007 to T009, US2 H: battler reads per decision (A/B 2:29:47 to 2:32:53 PM EST; commit 24838ae at 2:33 PM)

- **Built**: in `createAdapter`, `battlerAbility(b)` and `moveEffectsMask(b)` read through `readMemo`, arrays over battler ids 0..3
  that hold numbers only. `beginDecision` resets them. The uncached methods are kept as `battlerAbilityFresh` and
  `moveEffectsMaskFresh`, the references. `PLATSIM_AI_CHECK=1` recomputes every hit through `checkSame`. `cacheStats.readHits` counts
  the hits.
- **CHECK smoke** (`--n 2`, v4): checks 2,154,739, mismatches 0.
- **Tests**: 49 of 49 across `ai_speedups`, replay, `ai_adapter`, `ai_golden` and `ai_choose`. The new tests:
  - Ingrain and Gastro Acid added mid-decision are not seen, and are seen after `beginDecision`;
  - an empty slot is handled;
  - CHECK runs on one Aaron battle per policy with the freeze guard on (0 mismatches);
  - positive control: a corrupted read memo is reported under CHECK and ignored without it.
- **A/B against D**, five interleaved pairs:
  - D: 2.1905, 2.1041, 2.1594, 2.2128, 2.1887;
  - H: 2.298, 2.2859, 2.3283, 2.3033, 2.3393.

  Pair ratios 1.0491, 1.0864, 1.0782, 1.0409, 1.0688; **median 1.0688**, all pairs won. Digest `3c589a27…`. **Kept.**

**Correction**: the US1 and US2 headings first carried estimated times (2:30 to 3:00 PM). They now carry the times read from
`evidence/bench/ab.status` and the commit times.

## T010 Final measurement, interleaved against `main`'s code (2:33:13 to 2:39:44 PM EST, alone; `evidence/bench/final.sh`)

| Run | `main` (a4ec8d8, after 038) | 039 | Ratio |
|---|---|---|---|
| v4 single process, 5 pairs | 2.1133, 2.0905, 2.0998, 2.0923, 2.0618 (median **2.0923**, 5.27 ms per decision) | 2.2168, 2.3184, 2.3405, 2.3478, 2.2955 (median **2.3184**, 4.64 ms per decision) | pairs 1.049, 1.109, 1.1146, 1.1221, 1.1133; **median 1.1133** |
| v2 single process | 1.3147 | 1.6204 | 1.233 |
| v4 pool, 16 workers | 6.524 s, 6.132 gauntlets/s | 6.243 s, 6.408 gauntlets/s | 1.045 |
| v4 under Shift (profile harness) | 2.1733 | 2.4057 | 1.107 |

- **Digests**: v4 `3c589a27…` and v2 `db6d20cf…` on both sides. The pool's log digest `a54ad5b8…` equals the single-process one.
  Under Shift the digest is `ebf93dca…` on both sides.
- **CHECK on the full set** (`PLATSIM_AI_CHECK=1`, v4): 20,155,793 checks, **0 mismatches**, digest unchanged.
- **SC-003 met**: 1.113× against the bar of 1.03×, and the pool is faster (1.045×). v2 gains more (1.23×) because it makes 2.5× more AI
  calls per decision.
- **Gains by item**: D 1.058× and H 1.069× came to about 1.13× in their separate A/Bs; the final pairs give 1.11×.
- **Same-session drift**: today's `main` (2.09 gauntlets/s) is faster than yesterday's measurements of the same code (038's final
  2.08). The pairs are the figure of record.

## T012 Gates (2:40 PM to 4:30 PM EST, alone; `evidence/gates.txt`)

- **Diffs**: the vendored engine diff against `main` is empty.
- **Hashes**: `sim_code_hash` sha256:58db96a7b31448053d9546fe567955fdc05f556259212762c8ab3ea5a2922570; `platsim_code_hash` unchanged; ledger
  unchanged.
- **Node `npm test`, first run**: exit 1, 480 pass, **2 fail**, both in `ai_cmds_battler.test.mjs`: "IfMoveEffect / IfNotMoveEffect:
  Leech Seed" and "LoadBattlerAbility".
  - **Cause**: both reuse one adapter while the battle moves on, without calling `beginDecision`, so H's per-decision memo returned
    the effects mask from before the change.
  - This breaks the adapter contract since 015: an owner that keeps an adapter across battle changes calls `beginDecision` per
    decision. Every game path does: the full-set CHECK and the replay passed.
  - **Fix**: the test's `ctxFor`, which builds the context for one AI decision, now calls `ai.beginDecision()`. Test-only;
    `sim_code_hash` is unchanged.
- **Node `npm test`, rerun**: exit 0, **482 pass**, 0 fail.
- **Full `uv run pytest -q --durations=25`** (2:42:50 PM to 4:28:15 PM): exit 0, **708 passed**, 4 xfailed, in 1:45:22.
