# Quickstart: validating 044a

Run alone (`pgrep -a -x node; pgrep -a pytest` empty first).

1. Candidates, no battle: `uv run pytest -q tests/unit/test_field_offers.py tests/unit/test_role_offers.py`. Expect the valuation,
   weather sets, screen options, scoring, the field phase on a fake pool, and both switch-offs to pass.
2. Acceptance (each a quick optimization, about 11 to 14 minutes):
   `uv run python specs/044-field-effect-offers/scripts/acceptance.py --side main` (before any code change), then `--side branch`,
   `--side branch-off`, and the same for the check team (`check-main`, `check`, `check-off`); then `--compare`. Expect SC-003
   (branch-off equals main without the volatile fields) and FR-013 (the B2 merge rule) to pass, and the field entries listed with
   their run time.
3. Gates: `(cd sim && npm test)` and `uv run pytest -q --durations=25`.
