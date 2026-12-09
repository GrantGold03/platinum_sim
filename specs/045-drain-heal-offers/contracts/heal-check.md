# Contract: the heal phase of the role check

Runs inside the level search's role check, after 043's loop (phase 1) and 044a's field phase (phase 2, when on), when
`req.status_offers` and `req.heal_offers` are both on.

## Inputs

- the team after phases 1 and 2, its levels, its current outcomes on master `<seed>|setup` (the cache the earlier phases built);
- the six members' candidates (data-model.md), and the weather adopted in phase 2, if any;
- the request (policy, battle style, budget's `ability_screen` count N).

## Order

1. For each member, its best set (R3, R4) built on its current set; members with no offer, or whose set keeps fewer than two attacks,
   are recorded as skipped.
2. Members in descending order of their set's score, ties to the lower slot. For each: the item (R5: Big Root if free and raised,
   else 043's rule without Big Root); the team built under the copy limits (a refusal is recorded as not buildable); the set played
   against the current team; on adoption the current team and its outcomes are replaced.
3. Each member is tested at most once.

## Test

043's sequential test, as in 044a's contract: batch b on run indices [b*N, (b+1)*N) of master `<seed>|setup`; adopt at McNemar exact
p < 0.05 with the challenger ahead, stop at p >= 0.5, when not ahead, or after 4 batches.

## Invariants

1. With `heal_offers` off, or `status_offers` off, the role check's entries and the winner equal `main`'s.
2. With it on, the phase-1 and phase-2 entries equal `main`'s, in the same order, before any heal entry.
3. At most one member holds Big Root; every tested team is realized under the copy limits and passes the validator.
4. Every set keeps at least two attacks (Dream Eater counts); Dream Eater appears only beside its member's own sleep move.
5. Every entry is recorded, skips included; no entry carries a wall time.
6. The seeds depend only on the request seed and the entry's batches.
