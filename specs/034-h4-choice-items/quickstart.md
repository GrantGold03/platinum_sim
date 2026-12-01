# Quickstart: validating feature 034

Prerequisites: branch `034-h4-choice-items`; alone on the machine (`pgrep -a -x node; pgrep -a pytest` empty); times from `date`.

1. Pre-feature side before any code change: `uv run python specs/034-h4-choice-items/scripts/acceptance.py --side main` (B2 quick
   `--seed 014-b2`, identity evaluations, the 36-member candidate snapshot); build `runs/034-evidence/teams/b2-specs.json` and save
   one full-log gauntlet of it on `main`'s code (`one_gauntlet.py`, master `034-switchoff`) for the switch-off check.
2. Engine and model tests: `(cd sim && node --test test/choice_items.test.mjs test/replay.test.mjs)`: all pass; replay byte-identical.
3. Player check (alone): `paired_policies.py --battle-style shift --master-suffix 034-fresh1 --a expectimax2-v4 --b
   'expectimax2-v4?choiceLock=0' --teams file:runs/034-evidence/teams/b2-specs.json,ref --runs 2000 --workers 16`, after `--self`;
   expect no supported loss; `ref` 0/0 discordant.
4. Optimizer: `uv run pytest tests/unit/test_choice_items.py`; the snapshot differs from `main` only by a trailing `choice_specs` on
   special sets and new `choice_item` extras.
5. Acceptance: `acceptance.py --side branch --runs 2000` (equal levels with the 024 rule, attribution 0 defects); report which member
   took Specs.
6. Gates: `(cd sim && npm test)`; full `uv run pytest -q` (the battle worker is affected); engine diff empty; hashes recorded.
