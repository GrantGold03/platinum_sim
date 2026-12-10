# Quickstart: 048 validation

1. Node suite inside `sim/` (all pass, digests unchanged).
2. `uv run python specs/048-two-sided-horizon/scripts/acceptance.py identity` (0 discordant on b2 and stall).
3. `... grid`, then `... choose`.
4. `... panel --h N`, then `... report --h N`.
5. Gates: Node, full pytest.
