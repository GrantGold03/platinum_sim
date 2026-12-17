# Validation log: 052

## T001 inputs (2026-12-17)

- v5's and the reference's 2,000-gauntlet sides for all 8 teams are in `runs/051-evidence/sides/`. All 16 carry
  `sim_code_hash` `sha256:d136a6b8...`.
- 047's H = 4 sides exist for stall, heal and rain in `runs/047-evidence/sides/`.
- `runs/050-evidence/steps.json` is present.

## T002 to T004 the runner and the verdict test

`uv run pytest tests/unit/test_rev052_verdict.py -q`: **9 passed in 0.04s**. The cases include the ref rule both ways (−0.82
with its interval reaching −0.3 passes; an interval upper end of −0.6 fails), the gap rule, both comparisons, and `best()`'s ties.

**Dry check (no new battles):** the report code was run on 047's cached H = 4 sides against 051's bases:

| team | vs v5 (levels) | vs reference (levels) |
|---|---|---|
| stall | +2.750 [+2.167, +3.333] | +3.700 |
| heal | **−0.552 [−0.722, −0.381]** | −0.482 |
| rain | −0.013 | −0.062 |

If T005's control holds (the rerun equals 047's sides), H = 4 fails against v5 on heal by this rule, whatever the other teams
show. The panel still runs for the control and the other five teams.

## T005 H = 4 panel (2026-12-17, 10:52:32 to 11:17:16 AM EST; `runs/052-evidence/panel-h4.md`)

Controls:
- the bases were reused: all 16 carry the pool's hash `sha256:d136a6b8...`;
- H = 4 equals 047's sides gauntlet for gauntlet on stall (1,763), heal (1,474) and rain (1,704).

| team | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) |
|---|---|---|---|---|---|
| b2thr | −0.008 [−0.044, +0.027] | −0.063 | 8.40 (8.63) | 11 (6) | 11.3 (12.4) |
| b2 | −0.029 | −0.020 | 0.53 (0.50) | 10 (1) | 13.1 (13.6) |
| check | −0.144 [−0.285, −0.003] | −0.070 | 0.95 (0.76) | 0 (1) | 12.0 (13.3) |
| stall | **+2.750 [+2.167, +3.333]** | +3.700 | 3.31 (4.50) | 6,061 (670) | 9.1 (11.0) |
| heal | **−0.552 [−0.722, −0.381]** | −0.482 | 2.62 (4.64) | 1,951 (454) | 9.3 (11.9) |
| rain | −0.013 | −0.062 [−0.122, −0.001] | 0.87 (0.88) | 7 (7) | 12.2 (13.8) |
| ref | −0.588 [−1.103, −0.073] (not supported past −0.5) | +0.294 | 2.48 (1.68) | 65 (58) | 11.8 (13.9) |
| bench | −0.126 | −0.184 | 1.65 (1.64) | 273 (258) | 11.3 (13.1) |

- **Against v5: FAIL on heal** (−0.552). The ref team's −0.588 is not a supported loss: its interval reaches −0.073 (clarify Q1).
  The stall gap narrows from 0.1705 to 0.047.
- **Against the reference: PASS.** The worst team is heal at −0.482, and the stall gap narrows from 0.2015 to 0.047.
- **Overall: FAIL.** H = 4 nearly closes the stall gap (+2.75 levels on stall) at a cost of 0.05 of a level past the limit on
  heal.
- No-progress turns fall on stall (4.50 to 3.31) and heal (4.64 to 2.62), while failed moves rise (mostly forced: 047's
  correction).
- Speed is 0.67 to 0.96 times v5's.

## T006 matchW 0.25 panel (2026-12-17, 11:17:36 AM to 12:39:24 PM EST; `runs/052-evidence/panel-mw0.25.md`)

Control: the bases were reused (hash `sha256:d136a6b8...`). Speed is 3.06 to 3.66 gauntlets per second against v5's 11.0 to
13.9, so 3.4 to 4.0 times slower: the term is on (research R3).

| team | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress turns per gauntlet (v5) | lost at Lucian (cand / v5 / ref) |
|---|---|---|---|---|
| b2thr | −0.157 [−0.215, −0.099] | −0.211 | 1.33 (8.63) | 219 / 93 / 66 |
| b2 | +0.023 | +0.033 | 0.43 (0.50) | |
| check | −0.385 [−0.560, −0.210] | −0.310 | 1.10 (0.76) | |
| stall | +0.100 [−0.519, +0.719] | +1.050 [+0.381, +1.719] | 5.20 (4.50) | |
| heal | −0.234 [−0.398, −0.071] | −0.164 | 10.60 (4.64) | |
| rain | +0.063 [+0.003, +0.124] | +0.015 | 0.71 (0.88) | |
| ref | −0.294 [−1.032, +0.444] | +0.588 | 2.98 (1.68) | |
| bench | +0.276 [+0.006, +0.546] | +0.218 | 2.00 (1.64) | |

- **Against v5: PASS.** The worst team is check at −0.385, and the stall gap narrows from 0.1705 to 0.1305.
- **Against the reference: PASS.** The worst team is check at −0.310, and the stall gap narrows from 0.2015 to 0.1305.
- **Overall: PASS** under FR-006.
- **Caveats for the owner** (recorded, not part of the rule):
  - **The gap narrows mostly because check loses.** Check drops 3.6 points (0.9420 to 0.9060), while stall gains only
    0.4 points against v5 (+0.10 of a level, interval [−0.52, +0.72]: no supported gain).
  - Heal's no-progress turns more than double (4.64 to 10.60 per gauntlet).
  - b2thr's no-progress turns fall from 8.63 to 1.33: the term breaks the Rotom/Weavile switch loop (049's finding), and b2thr
    loses 6.7 points; its losses at Lucian rise from 93 to 219.
  - It is about 4 times slower.

## T007 matchW 0.1 panel (2026-12-17, 12:39:48 to 1:58:25 PM EST; `runs/052-evidence/panel-mw0.1.md`)

Control: the bases were reused (same hash). Speed is 3.28 to 3.70 gauntlets per second against v5's 11.0 to 13.9, about 3.6 to
3.9 times slower: the term is on.

| team | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress turns per gauntlet (v5) | failed moves (v5) |
|---|---|---|---|---|
| b2thr | −0.151 [−0.203, −0.099] | −0.205 | 1.16 (8.63) | 8 (6) |
| b2 | +0.016 | +0.026 | 0.46 (0.50) | 3 (1) |
| check | +0.112 [−0.020, +0.244] | +0.187 | 0.71 (0.76) | 1 (1) |
| stall | +0.325 [−0.246, +0.896] | +1.275 [+0.621, +1.929] | 4.51 (4.50) | 742 (670) |
| heal | −0.087 [−0.232, +0.058] | −0.017 | 5.39 (4.64) | 1,053 (454) |
| rain | +0.062 [+0.006, +0.117] | +0.013 | 0.73 (0.88) | 7 (7) |
| ref | −0.471 [−1.200, +0.258] | +0.412 | 1.97 (1.68) | 56 (58) |
| bench | +0.080 | +0.023 | 1.78 (1.64) | 209 (258) |

- **Against v5: PASS.** The worst team is ref at −0.471 (under the limit on the point estimate as well). The stall gap narrows
  from 0.1705 to 0.168.
- **Against the reference: PASS.** The worst team is b2thr at −0.205, and the stall gap narrows from 0.2015 to 0.168.
- **Overall: PASS.**
- **Notes:**
  - The gap narrows by only 0.0025 against v5: stall and check both gain (+1.3 and +1.05 points). Stall's gain against v5 is not
    supported (interval [−0.25, +0.90] of a level).
  - b2thr's losses at Lucian rise from 93 to 260 (the switch loop again; no-progress turns 8.63 to 1.16).
  - It is about 3.7 times slower.
