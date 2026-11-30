# Quickstart: validating feature 033

Prerequisites: branch `033-h4-lum-berry`; alone on the machine (`pgrep -a -x node; pgrep -a pytest` empty); times from `date`.

1. Pre-feature side before any code change: `uv run python specs/033-h4-lum-berry/scripts/acceptance.py --side main` (B2 quick
   `--seed 014-b2`, identity evaluations, the 36-member candidate snapshot).
2. Model tests: `(cd sim && node --test test/lum_berry.test.mjs test/replay.test.mjs)`: all pass; replay byte-identical.
3. Exposed member (R6): 200 gauntlets of the B2 winner under Shift on `main`'s code; count `|-status|p1a:` lines per member.
4. Player check (alone): `uv run python specs/033-h4-lum-berry/scripts/paired_policies.py --battle-style shift --master-suffix <fresh>
   --a expectimax2-v4 --b 'expectimax2-v4?lum=0' --teams file:runs/033-evidence/teams/b2-lum.json --runs 2000 --workers 16
   --out runs/033-evidence/pairs`, plus the conditions control; expect no supported loss (exact McNemar p and the difference reported).
5. Optimizer: `uv run pytest tests/unit/test_lum_berry.py`; the snapshot differs from `main` only by the appended Lum.
6. Acceptance: `acceptance.py --side branch`; `equal_levels.py` (2,000 pairs, 024 rule); `attribution.py` (0 defects); report which
   members took Lum.
7. Gates: `(cd sim && npm test)`; full `uv run pytest -q` (the battle worker is affected); engine diff empty; hashes recorded.
