# Data Model: exact battle-player speedups

These are the per-decision structures on the decision context `X` (created by `makeContext`, dropped with it). None of them enters
`signature()`.

- **`X.outcomes`** (new, E): a Map from the key `entryId|t.hp|t.maxhp|effect|berry` to the outcome list. Lists are deep-frozen under
  `PLATSIM_AI_FREEZE=1`.
- **Damage-table entry id** (new, E): a small integer per stored `X.dmg` entry, stored on the entry (or in a WeakMap). `null` tables
  get none.
- **`X.dmg` key** (changed, I): the compact form of today's parts (R3), built in `dmgKeyParts`.
- **Merge** (changed, F): no stored state. Pre-key counts and the full-key Map are local to one `resolveTurn` call.
- **`X2_CHECK_STATS`** (new, exported): `{ mergeChecks, outcomeChecks, keyChecks, mismatches }`, process-wide, reported by `bench.mjs`
  when `PLATSIM_X2_CHECK=1`.
