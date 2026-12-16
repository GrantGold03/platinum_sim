# 051 panel: wFR 0.25 on the eight R0 teams

Written 2026-12-16 1:39:05 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) |
|---|---|---|---|---|---|---|
| b2thr | 0.25 | 0.7280 vs 0.7775: -0.117 [-0.169, -0.065] | 0.7280 vs 0.8005: -0.171 [-0.227, -0.115] | 0.513 / 2.971 (0.958 / 8.626) | 9 (6) | 13.201 (12.421) |
| b2 | 0.25 | 0.9340 vs 0.9500: -0.104 [-0.169, -0.040] | 0.9340 vs 0.9485: -0.094 [-0.173, -0.016] | 0.14 / 0.491 (0.143 / 0.5) | 3 (1) | 14.326 (13.649) |
| check | 0.25 | 0.9425 vs 0.9420: +0.005 [-0.128, +0.138] ~ | 0.9425 vs 0.9350: +0.080 [-0.062, +0.222] ~ | 0.206 / 0.762 (0.206 / 0.758) | 2 (1) | 13.172 (13.304) |
| stall | 0.25 | 0.7975 vs 0.7715: +0.650 [+0.097, +1.203] ~ | 0.7975 vs 0.7335: +1.600 [+0.971, +2.229] ~ | 0.854 / 4.617 (0.881 / 4.499) | 945 (670) | 11.871 (11.013) |
| heal | 0.25 | 0.7910 vs 0.8195: -0.191 [-0.350, -0.031] | 0.7910 vs 0.8090: -0.120 [-0.286, +0.045] | 1.581 / 7.221 (1.045 / 4.638) | 1082 (454) | 11.277 (11.888) |
| rain | 0.25 | 0.8330 vs 0.8560: -0.075 [-0.120, -0.029] | 0.8330 vs 0.8710: -0.123 [-0.186, -0.061] | 0.241 / 0.847 (0.253 / 0.878) | 7 (7) | 13.688 (13.839) |
| ref | 0.25 | 0.9830 vs 0.9900: -0.824 [-1.515, -0.133] | 0.9830 vs 0.9825: +0.059 [-0.812, +0.929] ~ | 0.497 / 2.072 (0.429 / 1.676) | 59 (58) | 13.663 (13.854) |
| bench | 0.25 | 0.9515 vs 0.9545: -0.069 [-0.307, +0.169] | 0.9515 vs 0.9570: -0.126 [-0.378, +0.125] | 0.461 / 1.875 (0.419 / 1.638) | 258 (258) | 12.936 (13.127) |

## Verdict (the owner's rule, both ways; clarify Q2)

- **Against v5:** worst ref -0.824 of a level; no team past -0.5: False; lowest interval end -1.515; stall gap 0.1705 -> 0.145 (narrows: True); passes: False
- **Against the reference:** worst b2thr -0.171 of a level; no team past -0.5: True; lowest interval end -0.812; stall gap 0.2015 -> 0.145 (narrows: True); passes: True
- **Overall:** FAIL
