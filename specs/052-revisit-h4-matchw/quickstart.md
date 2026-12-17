# Quickstart: 052

Prerequisites:
- `pgrep -a -x node; pgrep -a pytest` is empty.
- `runs/051-evidence/sides/` holds v5's and the reference's sides for all eight teams.
- `runs/050-evidence/steps.json` exists.

1. Unit test of the verdict:
   `uv run pytest tests/unit/test_rev052_verdict.py -q`. Expected: all pass. The cases include a ref loss of −0.8 levels whose
   interval reaches −0.3, which passes, and one whose interval upper end is −0.6, which fails.
2. H = 4 (about 35 minutes):
   `uv run python specs/052-revisit-h4-matchw/scripts/rev052.py panel --cand h4 > <scratchpad>/052-h4.out 2>&1`.
   Expected: "bases reused (hash ...)", and "control ok: h4 on stall/heal/rain equals 047" three times, then the verdict.
3. matchW, one at a time (about 80 minutes each): `--cand mw0.25`, then `mw0.1`, then `mw0.5`. Expected speed about 3 to 4
   gauntlets per second.
4. `uv run python specs/052-revisit-h4-matchw/scripts/rev052.py summary`. Expected: four candidates, each with a verdict;
   the passing list and the best.
5. Copy `runs/052-evidence/*.md|json` into `specs/052-revisit-h4-matchw/evidence/`; record in `validation-log.md`.
