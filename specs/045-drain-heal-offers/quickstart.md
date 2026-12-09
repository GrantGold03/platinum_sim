# Quickstart: validating 045

Run alone (`pgrep -a -x node; pgrep -a pytest` empty first).

1. Candidates and the phase, no battle: `uv run pytest -q tests/unit/test_heal_offers.py tests/unit/test_field_offers.py
   tests/unit/test_role_offers.py`. Expect the offers, the scoring, the set rule, the phase on a fake pool (order, Big Root fallback,
   two-attack rule) and all three switch-offs to pass.
2. Acceptance (each a quick optimization, about 11 to 14 minutes): on `main` before any code change,
   `uv run python specs/045-drain-heal-offers/scripts/acceptance.py --side main` and `--side check-main`; on the branch `--side
   branch`, `--side branch-off`, `--side check`, `--side check-off`; then `--compare`. Expect SC-003 on both teams, FR-012 on B2, and
   the heal entries listed with their run time (FR-013).
3. Gates: `(cd sim && npm test)` and `uv run pytest -q --durations=25`.
