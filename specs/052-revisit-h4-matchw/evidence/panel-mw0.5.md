# 052 panel: mw0.5 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=1&matchW=0.5`) on the eight R0 teams

Written 2026-12-17 3:22:24 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) | lost at Lucian (cand / v5 / ref) |
|---|---|---|---|---|---|---|---|
| b2thr | mw0.5 | 0.7050 vs 0.7775: -0.171 [-0.230, -0.113] | 0.7050 vs 0.8005: -0.226 [-0.284, -0.167] | 0.348 / 1.218 (0.958 / 8.626) | 23 (6) | 3.308 (12.421) | 199 / 93 / 66 |
| b2 | mw0.5 | 0.9380 vs 0.9500: -0.078 [-0.157, +0.001] | 0.9380 vs 0.9485: -0.068 [-0.150, +0.013] | 0.135 / 0.479 (0.143 / 0.5) | 7 (1) | 3.43 (13.649) | 36 / 38 / 29 |
| check | mw0.5 | 0.7830 vs 0.9420: -1.701 [-1.919, -1.482] | 0.7830 vs 0.9350: -1.626 [-1.848, -1.403] | 0.638 / 2.478 (0.206 / 0.758) | 159 (1) | 2.783 (13.304) | 9 / 7 / 6 |
| stall | mw0.5 | 0.7695 vs 0.7715: -0.050 [-0.694, +0.594] ~ | 0.7695 vs 0.7335: +0.900 [+0.236, +1.564] ~ | 1.719 / 7.833 (0.881 / 4.499) | 2755 (670) | 3.28 (11.013) | 74 / 22 / 15 |
| heal | mw0.5 | 0.7220 vs 0.8195: -0.652 [-0.825, -0.479] | 0.7220 vs 0.8090: -0.582 [-0.755, -0.409] | 2.777 / 17.239 (1.045 / 4.638) | 5003 (454) | 2.87 (11.888) | 43 / 7 / 9 |
| rain | mw0.5 | 0.8625 vs 0.8560: +0.021 [-0.044, +0.086] ~ | 0.8625 vs 0.8710: -0.028 [-0.091, +0.036] | 0.176 / 0.623 (0.253 / 0.878) | 9 (7) | 3.266 (13.839) | 62 / 73 / 51 |
| ref | mw0.5 | 0.9830 vs 0.9900: -0.824 [-1.654, +0.007] | 0.9830 vs 0.9825: +0.059 [-0.842, +0.960] ~ | 1.142 / 4.702 (0.429 / 1.676) | 40 (58) | 3.554 (13.854) | 0 / 0 / 0 |
| bench | mw0.5 | 0.9705 vs 0.9545: +0.368 [+0.104, +0.632] ~ | 0.9705 vs 0.9570: +0.310 [+0.047, +0.574] ~ | 0.515 / 2.099 (0.419 / 1.638) | 57 (258) | 3.386 (13.127) | 0 / 1 / 1 |

## Verdict (FR-006; the ref team on a supported loss only, clarify Q1)

- **Against v5:** worst check -1.701 of a level; failing teams: check, heal; stall gap 0.1705 -> 0.0135 (narrows: True); passes: False
- **Against the reference:** worst check -1.626 of a level; failing teams: check, heal; stall gap 0.2015 -> 0.0135 (narrows: True); passes: False
- **Overall:** FAIL

## Controls

- bases reused (hash sha256:d136a6b80406e885f2ad46fcb179c2dc8c9413edd42d7109444177bf1bc04efb)
