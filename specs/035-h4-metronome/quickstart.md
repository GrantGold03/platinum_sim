# Quickstart: validating feature 035

Prerequisites: branch `035-h4-metronome`; alone (`pgrep -a -x node; pgrep -a pytest` empty); times from `date`.

1. Pre-feature side before any code change: `uv run python specs/035-h4-metronome/scripts/acceptance.py --side main`; then the repeat
   count (`repeats.py`, 200 full-log gauntlets) picks the Metronome holder; build `runs/035-evidence/teams/b2-metronome.json`; save one
   full-log gauntlet of it on `main`'s code (`one_gauntlet.py`, master `035-switchoff`).
2. Engine and model tests: `(cd sim && node --test test/metronome.test.mjs test/replay.test.mjs)`.
3. Player check (alone): `paired_policies.py --battle-style shift --master-suffix 035-fresh1 --a expectimax2-v4 --b
   'expectimax2-v4?metronome=0' --teams file:runs/035-evidence/teams/b2-metronome.json,ref --runs 2000` after `--self`.
4. Optimizer: `uv run pytest tests/unit/test_metronome.py`; the snapshot differs from `main` only by a trailing `metronome`.
5. Acceptance: `acceptance.py --side branch --runs 2000`; report which member took Metronome.
6. Gates: `(cd sim && npm test)`; full `uv run pytest -q`; vendored engine diff empty; hashes and ledger version recorded.
