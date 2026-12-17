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

## T008 matchW 0.5 panel (2026-12-17, 1:58:44 to 3:22:23 PM EST; `runs/052-evidence/panel-mw0.5.md`)

Control: the bases were reused (same hash). Speed is 2.78 to 3.55 gauntlets per second, 3.7 to 4.8 times slower than v5.

| team | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress turns per gauntlet (v5) | failed moves (v5) |
|---|---|---|---|---|
| b2thr | −0.171 | −0.226 | 1.22 (8.63) | 23 (6) |
| b2 | −0.078 | −0.068 | 0.48 (0.50) | 7 (1) |
| check | **−1.701 [−1.919, −1.482]** | **−1.626** | 2.48 (0.76) | 159 (1) |
| stall | −0.050 [−0.694, +0.594] | +0.900 | 7.83 (4.50) | 2,755 (670) |
| heal | **−0.652 [−0.825, −0.479]** | **−0.582** | 17.24 (4.64) | 5,003 (454) |
| rain | +0.021 | −0.028 | 0.62 (0.88) | 9 (7) |
| ref | −0.824 [−1.654, +0.007] (not supported) | +0.059 | 4.70 (1.68) | 40 (58) |
| bench | +0.368 | +0.310 | 2.10 (1.64) | 57 (258) |

- **Overall: FAIL** on check and heal, in both comparisons.
- The stall gap "narrows" from 0.1705 to 0.0135, but only because check collapses (0.9420 to 0.7830). That shows the gap rule
  can be met by making check worse: worth the owner's attention.
- b2thr's losses at Lucian are 199 (v5 93).

## T009 summary (2026-12-17, 3:22 PM EST; `runs/052-evidence/summary.md`)

| candidate | verdict | stall vs v5 (levels) | worst vs v5 | worst vs reference | failing teams (v5 / ref) | gauntlets/s, mean (v5) |
|---|---|---|---|---|---|---|
| h4 | FAIL | +2.750 | ref −0.588 | heal −0.482 | heal / − | 11.26 (12.89) |
| mw0.1 | PASS | +0.325 | ref −0.471 | b2thr −0.205 | − / − | 3.42 (12.89) |
| mw0.25 | PASS | +0.100 | check −0.385 | check −0.310 | − / − | 3.30 (12.89) |
| mw0.5 | FAIL | −0.050 | check −1.701 | check −1.626 | check, heal / check, heal | 3.23 (12.89) |

- **Passing:** mw0.1 and mw0.25. **Best (FR-006, R5): mw0.1.**
- **What the pass means:**
  - Neither passing weight has a supported stall gain against v5: both intervals include 0.
  - Against v5, mw0.1 narrows the stall gap by 0.0025 and mw0.25 by 0.04, the latter mostly through check's loss.
  - Both cost about 3.8 times v5's run time.
  - Both re-break b2thr's switch loop against Lucian's Alakazam (losses there 93 to 260 and 219).
  - The pass is under the rule as written; whether to adopt is the owner's decision (FR-008).
- **H = 4** is the only candidate with a large, supported stall gain (+2.75 levels against v5). It fails by 0.052 of a level on
  heal against v5, and it passes against the reference.

## T012 to T014 gates (2026-12-17)

- **T012:** `git diff main --stat -- sim/ src/` is empty. Control: the same command on `README.md` shows its 11 lines.
- **T013, Node (inside `sim/`, alone, 3:23 to 3:25 PM EST):** tests 595, pass 595, fail 0, exit 0
  (`evidence/node052_gate.txt`).
- **T014, full pytest (alone, 3:25 to 5:20 PM EST):** **828 passed, 4 xfailed, 1 warning in 6,876.19 s (1:54:36)**, exit 0
  (`evidence/pytest052_gate.txt`). That is 051's 819 plus the 9 verdict tests.
