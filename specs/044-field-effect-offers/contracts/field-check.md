# Contract: the field phase of the role check

Runs inside the level search's role check, after 043's loop (phase 1), when `req.status_offers` and `req.field_offers` are both on.

## Inputs

- the team after phase 1 (`winner`), its levels, its current outcomes on master `<seed>|setup` (the cache phase 1 built);
- the six members' candidates (with the fields of data-model.md);
- the request (policy, battle style, budget's `ability_screen` count N).

## Order

1. For each weather in descending order of its best value (R4); while no weather has been adopted:
   1. setter A (the best-placed, not adopted in phase 1, buildable): its weather team (R6) against the current team;
   2. setter B (the next-placed): its weather team against the current team; if A was adopted, the team holds both setters (each with
      the move and the rock) and the teammates re-ranked once under the weather.
   After an adoption the remaining weathers are recorded as skipped.
2. Screens: the best-placed screen setter that is not a weather setter adopted above and not adopted in phase 1: its best screen
   option with Light Clay against the current team.

## Test

043's sequential test: batch b on run indices [b*N, (b+1)*N) of master `<seed>|setup`; the current team's outcomes extended as needed
and replaced by the challenger's on adoption; adopt at McNemar exact p < 0.05 with the challenger ahead, stop at p >= 0.5, when not
ahead, or after 4 batches.

## Invariants

1. With `field_offers` off, or `status_offers` off, the role check's entries and the winner equal `main`'s.
2. With it on, phase 1's entries equal `main`'s entries, in the same order, before any field entry.
3. A team keeps at most one weather, at most two setters of it, and at most one screen setter.
4. Every tested team is realized under the copy limits and passes the independent validator before it plays.
5. Every entry is recorded, including skips and kept teammates.
6. The seeds depend only on the request seed and the entry's batches, so results do not depend on the worker count.
