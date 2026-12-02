# Research: exact battle-player speedups

## R1 F, the bucketed merge

- **Today** (`resolveTurn`, end): for each branch `b` in `out` with `b.p > 0`, take `k = signature(b.S)`; if `k` is already in the
  Map, add `b.p` to the first branch with that key, otherwise insert. The result is the Map's values in first-insertion order.
- **Necessary condition**: `signature(S)` contains `S.turn`, each side's `active`, and every mon's `hp` and `status`. So equal
  signatures imply equal pre-keys `(turn, active0, hp0, status0, active1, hp1, status1)` for the active mons. A branch whose pre-key
  is unique in the call cannot merge with any other branch.
- **Order**: the output must list, in order of first appearance over the live branches:
  - each branch with a unique pre-key, as itself;
  - each full-key group, as its first branch with the weights summed in today's order.

  Floating-point addition is order-dependent, so the summation order within a group must stay today's (live-branch order).
  Implementation: one pass computes pre-keys and counts. A second pass walks the live branches in order. A branch with a count-1
  pre-key is pushed. Otherwise its signature is computed and looked up in a Map from full key to output entry, which is either added
  to or pushed. This gives the same sequence as today, because today's Map insertion order is the order of first appearance.
- **Measured**: 681,046 live branches in 183,585 calls, of which 48,447 (7.1%) share a pre-key. The pre-key's cost (a short string
  per branch, or a numeric hash) must stay well below the signature's ~200-character build. Measure both forms if the first gains
  under 1%.
- **Single live branch**: returned as is today too (one signature, one insert). Skipping the signature is exact.

## R2 E, the damage-outcome memo

- `damageOutcomes(X, S, u, t, rec)` reads:
  - `d = damageTable(...)`, memoised per decision in `X.dmg`;
  - for fixed damage, `t.hp`;
  - otherwise `HITS[eff(rec)]`, `d.rolls`, `d.crolls`, `d.critP`, `t.hp`, `t.maxhp`, and `berry = resistBerryApplies(X, t, d)`.

  It returns fresh objects `{p, dmg, berry}`.
- **Key**: `(entry id of d, t.hp, t.maxhp, eff(rec), berry)`. `berry` is computed before the lookup, so the berry's consumption state
  is covered. `eff(rec)` decides the hit distribution; the same `d` under a different move is a different entry anyway.
- **Callers must not mutate the list or its objects**: to be checked in `execMove`, `applyHit` and the matchup code (line ~1290) at
  implementation. If a caller writes (for example `o.dmg` adjusted for a berry), the memo stores the list and hands out shallow
  copies, or that caller is changed to copy. The freeze guard (`PLATSIM_AI_FREEZE=1` deep-freezes memoised lists) proves it either
  way.
- **Measured**: 396,500 calls, 55% repeat within a decision, on a 3.9% self time; about 2% expected.

## R3 I, the damage-table key

- **Today's key**: a template string of about 100 characters: side, index, `rec.key`, ten stages, two statuses, the pinch flag, two
  items, two screen flags, two fresh flags, the Metronome count. It is built on every call, hits included. `damageTable` self time is
  2.7%.
- **Options**, to be measured at implementation:
  - (a) a shorter string of integers: stages packed as 4-bit fields into one number per side, statuses and items mapped to small
    integers through per-decision interning maps, the move by its numeric data id;
  - (b) nested Maps (by attacker/target slot, then move, then a numeric state key).

  Choose the faster of the two that passes the one-to-one control.
- **One-to-one control**: per decision, a Map from new key to old key and a Map from old key to new key; any conflict throws.
- **Future parts**: `dmgKeyParts(u, t, S, rec)` lists every part in one place, and the control test fails if a distinction is
  lost.

## R4 Measurement

Following 015 to 017:
- `node sim/bench.mjs --policy expectimax2-v4` (and `-v2`) single process, three runs per side, alone, same session, on `main`
  first, then after each story's commit;
- `uv run platsim bench --policy expectimax2-v4 --workers 16` on `main` and on the final branch;
- the profile harness (`evidence/run_gauntlets.mjs --policy expectimax2-v4`, Shift) before and after.

An item is kept when its commit's median single-process v4 figure is at least 1.01× the figure before it (clarified). Otherwise the
commit is reverted with a new commit and recorded.

## R5 The control mode in the default suite

015 to 017 run the adapter's `PLATSIM_AI_CHECK` in a child process on one battle per policy (`ai_adapter.test.mjs`). The same
pattern applies to `PLATSIM_X2_CHECK=1` and `PLATSIM_AI_FREEZE=1`. A positive control corrupts one memo entry through a test-only
hook in a child process and expects the throw.
