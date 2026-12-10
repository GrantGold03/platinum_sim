# Quickstart: 047 validation

1. Node suite inside `sim/`: all pass, including `leaf_horizon.test.mjs`; the replay and determinism digests unchanged.
2. `uv run python specs/047-leaf-horizon/scripts/acceptance.py identity` (alone). Expect 0 discordant pairs on b2 and stall.
3. `... grid`, then `... choose`. Log the grid and the chosen H.
4. `... panel --h <H>`, then `... report`. Log the panel and the v5 verdict.
5. Gates: Node, then the full pytest.
