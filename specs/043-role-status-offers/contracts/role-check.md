# Contract: role offers and the role check (043)

## CLI

`platsim optimize ... [--no-status-offers]`

- Default (on): roles computed, role sets built and tested by the role check.
- `--no-status-offers`: today's behaviour. The result equals `main` (9ab976b) on the same request once the volatile fields (code
  versions, timings, `total_s_this_session`) are removed. The flag appears in the result's request block only when given.

## result.json (when on)

- `provenance.optimizer.stages.prune.members[slot][variant]` gains `role` {role, offence, bulk_max, doubled_by}, `role_sets`
  [{shape, moves}] and `status_values` {move: value}.
- `provenance.optimizer.stages.level_search.setup_check[]`: entries as in data-model.md; order = members in slot order, each member's
  sets in shape order; skipped (not buildable) entries carry `result` and no statistics, as today.
- `provenance.optimizer.heuristics` gains one sentence naming the role rule, the shapes and the scoring rule as search tuning.
- Member rows (the team table) gain `role`.

## Determinism

The role sets depend only on the game data, the ledger, the request and the pass-B reference level. The role check's seeds are
`derive_seed(f"{seed}|setup", i, 0)`; batch b covers i in [b·N, (b+1)·N) with N = `preset.ability_screen`. Identical requests give
identical results for any worker count (SC-004 of 001).

## Invariants (tests)

1. Attacker sets carry at most 1 status move and at least 3 attacks (FR-003; 4 moves when the member has 4 legal moves).
2. Bulky attacker sets carry at most 2 status moves; Support sets at most 4.
3. No offered status move has an effect outside R1's groups; no one-stage drop; no Roar / Whirlwind; no 044 move.
4. Every role set is legal at the reference level (`MS.sources` non-empty for every move); the final team passes the validator.
5. Sets tested for one member differ in at least one status move; at most `ROLE_BOUND[role]` tested (skips not counted).
6. With `status_offers=False`: `MemberCandidates.summary()` and the setup-check entries equal today's.
