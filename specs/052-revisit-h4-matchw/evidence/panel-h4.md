# 052 panel: h4 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=4`) on the eight R0 teams

Written 2026-12-17 11:17:17 AM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) | lost at Lucian (cand / v5 / ref) |
|---|---|---|---|---|---|---|---|
| b2thr | h4 | 0.7740 vs 0.7775: -0.008 [-0.044, +0.027] | 0.7740 vs 0.8005: -0.063 [-0.112, -0.013] | 0.932 / 8.396 (0.958 / 8.626) | 11 (6) | 11.337 (12.421) | 82 / 93 / 66 |
| b2 | h4 | 0.9455 vs 0.9500: -0.029 [-0.079, +0.021] | 0.9455 vs 0.9485: -0.020 [-0.089, +0.050] | 0.151 / 0.528 (0.143 / 0.5) | 10 (1) | 13.061 (13.649) | 40 / 38 / 29 |
| check | h4 | 0.9285 vs 0.9420: -0.144 [-0.285, -0.003] | 0.9285 vs 0.9350: -0.070 [-0.225, +0.086] | 0.266 / 0.954 (0.206 / 0.758) | 0 (1) | 11.993 (13.304) | 6 / 7 / 6 |
| stall | h4 | 0.8815 vs 0.7715: +2.750 [+2.167, +3.333] ~ | 0.8815 vs 0.7335: +3.700 [+3.097, +4.303] ~ | 0.756 / 3.312 (0.881 / 4.499) | 6061 (670) | 9.077 (11.013) | 30 / 22 / 15 |
| heal | h4 | 0.7370 vs 0.8195: -0.552 [-0.722, -0.381] | 0.7370 vs 0.8090: -0.482 [-0.653, -0.310] | 0.678 / 2.617 (1.045 / 4.638) | 1951 (454) | 9.338 (11.888) | 21 / 7 / 9 |
| rain | h4 | 0.8520 vs 0.8560: -0.013 [-0.045, +0.019] | 0.8520 vs 0.8710: -0.062 [-0.122, -0.001] | 0.247 / 0.865 (0.253 / 0.878) | 7 (7) | 12.187 (13.839) | 80 / 73 / 51 |
| ref | h4 | 0.9850 vs 0.9900: -0.588 [-1.103, -0.073] | 0.9850 vs 0.9825: +0.294 [-0.529, +1.118] ~ | 0.615 / 2.478 (0.429 / 1.676) | 65 (58) | 11.759 (13.854) | 0 / 0 / 0 |
| bench | h4 | 0.9490 vs 0.9545: -0.126 [-0.290, +0.038] | 0.9490 vs 0.9570: -0.184 [-0.385, +0.017] | 0.416 / 1.653 (0.419 / 1.638) | 273 (258) | 11.317 (13.127) | 2 / 1 / 1 |

## Verdict (FR-006; the ref team on a supported loss only, clarify Q1)

- **Against v5:** worst ref -0.588 of a level; failing teams: heal; stall gap 0.1705 -> 0.047 (narrows: True); passes: False
- **Against the reference:** worst heal -0.482 of a level; failing teams: none; stall gap 0.2015 -> 0.047 (narrows: True); passes: True
- **Overall:** FAIL

## Controls

- bases reused (hash sha256:d136a6b80406e885f2ad46fcb179c2dc8c9413edd42d7109444177bf1bc04efb)
- control ok: h4 on stall equals 047 (1763/2000)
- control ok: h4 on heal equals 047 (1474/2000)
- control ok: h4 on rain equals 047 (1704/2000)
