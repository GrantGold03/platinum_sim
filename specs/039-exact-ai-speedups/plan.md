# Implementation Plan: Exact trainer-AI speedups (constants hoisted, per-decision battler reads)

**Branch**: `039-exact-ai-speedups` | **Date**: 2026-12-03 | **Spec**: [spec.md](spec.md)

## Summary

- **D (US1)**: a helper, `hoisted(C, build)` in `sim/ai/constants.mjs`. It caches one record per (constants table, builder) in a
  WeakMap on the table, and the builder is an object literal of `C.get` calls, so the record has a fixed shape. Users:
  - `calcdamage.mjs` `calcDamage`: the case labels and `TYPE_NORMAL` / `TYPE_MYSTERY` / `ABILITY_KLUTZ`; `moveType`'s names;
  - `adapter.mjs`: `battlerAbility`'s seven names and `moveEffectsMask`'s names, resolved in `createAdapter` from the record (one
    WeakMap read per adapter instead of the names per call);
  - `cmds/battler.mjs`: `battlerSpeed` and `LoadBattlerAbility`;
  - `choose.mjs`: `checkInvalidMoves`.

  Every record field is checked against `C.get` in a test, with a positive control.
- **H (US2)**: in `createAdapter`, `effMaskMemo` and `abilityMemo`, arrays of 4 indexed by battler id. They are filled on first read
  and reset by `beginDecision`. Under `CHECK`, every hit is recomputed (`checkSame`). A test-only `_corruptBattlerMemo` provides
  the positive control.
- **Measurement**: interleaved five pairs per story against the code before it (the 038 `final.sh` pattern, generalised to name
  two code states). At the end, the full T014-style batch against `main`'s code.

## Technical Context

- **Language**: Node v22.
- **Files**: `sim/ai/constants.mjs`, `calcdamage.mjs`, `adapter.mjs`, `cmds/battler.mjs`, `choose.mjs`; tests in a new
  `sim/test/ai_speedups.test.mjs`.
- **Testing**: replay (v1, v2, v4); AI golden; `ai_adapter.test.mjs`'s CHECK and freeze tests; the new test file.
- **Constraint**: byte-identical decisions.
- **Scale**: three stories, about 14 tasks.

## Constitution Check

All of I to VII pass. There is no rule change (I) and no engine change (II); legality is untouched (III); decisions are byte-identical
(IV); the record test and the CHECK mode are the positive controls (V); `Constants.get` and the uncached reads stay as the references,
and times are recorded (VI); the player is unchanged (VII).

## Phase 0 and 1

- **R1, keying records per table**: a WeakMap from the constants instance to a Map from builder to record. The common path is two
  reads per first use per adapter or call. A module-level "last table" fast path avoids the WeakMap on the hot path.
- **R2, H's lifetime**: shadow adapters are made per view and never see `beginDecision` after their one decision. The live and mirror
  adapters call `beginDecision` per decision (`sim/ai/opponent.mjs`, `policy/expectimax2.mjs`), so the memo has the lifecycle of the
  damage-input memo.
- **R3, does the AI write battle state during a decision?**: no. The 015 freeze guard and the CHECK mode already rely on it for the
  battler structs.

No separate data-model or contract files: the entities are the two caches above, and no interface changes. Quickstart: the
`tasks.md` measurement steps.
