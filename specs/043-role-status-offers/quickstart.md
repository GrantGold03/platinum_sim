# Quickstart: validating 043

Run measurements alone (`pgrep -a -x node; pgrep -a pytest` empty first). Times in Eastern from `date`.

1. **Unit tests** (no battles): `uv run pytest tests/unit/test_role_offers.py -q` — roles of Garchomp, Blissey, Gliscor,
   Azumarill, Medicham; Blissey's first Support set is Softboiled, Toxic, Protect, Stealth Rock; the invariants of
   [contracts/role-check.md](contracts/role-check.md); the switch-off summary equals today's; the sequential test's rule on constructed
   outcomes (adopt, stop at p >= 0.5, stop when behind, four batches at most).
2. **Stall gap** (research R10): `uv run python specs/043-role-status-offers/scripts/stall_gap.py --pairs 2000 --seed 043-stall
   --workers 16` — Blissey's Support set against 042's check team; writes `runs/043-evidence/stall/` and prints clear rates, p,
   the per-trainer tally and the move-use counts.
3. **Acceptance** (US4): `uv run python specs/043-role-status-offers/scripts/acceptance.py --side main --workers 16` on `main`,
   then `--side branch` and `--side branch-off` (with `--no-status-offers`) on the branch. Expected: the off run equals main without the
   volatile fields; the on run satisfies FR-014 (identical, or an adopted role set and a final average level not higher).
4. **Time**: the acceptance script prints each role-check entry's runs and wall time; a quick run on the check team's six species
   (`--side check`) records the cost with Support and Bulky members.
5. **Gates**: `npm test` (Node suite) and `uv run pytest -q --durations=25` (about 1 h 40 min).
