# Quickstart: 049 validation

1. Node suite inside `sim/` (all pass, digests unchanged).
2. `uv run python specs/049-ko-replacement/scripts/acceptance.py identity` (0 discordant on b2 and stall against `main`).
3. `node specs/049-ko-replacement/evidence/trace/lucian.mjs` (US1-2: the diagnosis position's scores with w = 0 and each grid w).
4. `... acceptance.py grid`, then `... choose` (FR-009; the choice and reason are logged).
5. `... acceptance.py panel --w W`, then `... report --w W` (FR-010; both v5 candidates' verdicts).
6. Gates: Node, then the full pytest.
