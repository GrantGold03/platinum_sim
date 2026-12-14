# Quickstart: 050 validation

1. `uv run python specs/050-v5-register/scripts/levels.py calibrate` (alone; 8 sides).
2. `... levels.py judge` (the v5 verdict and the history in levels; no runs).
3. If v5 passes: the registration, the Node suite, then `... levels.py identity` (v5 against the candidate; v4 against `main`).
4. Gates: Node, then the full pytest.
