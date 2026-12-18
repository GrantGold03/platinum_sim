# 053 panel: hzCap=0 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=4&hzCap=0`) on the eight R0 teams

Written 2026-12-18 1:31:10 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) | lost at Lucian (cand / v5 / ref) |
|---|---|---|---|---|---|---|---|
| b2thr | k=0 | 0.7805 vs 0.7775: +0.007 [-0.022, +0.036] ~ | 0.7805 vs 0.8005: -0.047 [-0.095, +0.000] | 0.956 / 8.584 (0.958 / 8.626) | 5 (6) | 7.795 (11.58) | 75 / 93 / 66 |
| b2 | k=0 | 0.9480 vs 0.9500: -0.013 [-0.049, +0.023] | 0.9480 vs 0.9485: -0.003 [-0.069, +0.062] | 0.15 / 0.523 (0.143 / 0.5) | 1 (1) | 8.553 (13.595) | 39 / 38 / 29 |
| check | k=0 | 0.9025 vs 0.9420: -0.422 [-0.545, -0.300] | 0.9025 vs 0.9350: -0.348 [-0.495, -0.200] | 0.283 / 1.028 (0.206 / 0.758) | 1 (1) | 7.106 (13.134) | 7 / 7 / 6 |
| stall | k=0 | 0.8250 vs 0.7715: +1.337 [+0.719, +1.956] ~ | 0.8250 vs 0.7335: +2.288 [+1.648, +2.927] ~ | 0.744 / 3.276 (0.881 / 4.499) | 2382 (670) | 6.289 (11.688) | 8 / 22 / 15 |
| heal | k=0 | 0.7860 vs 0.8195: -0.224 [-0.370, -0.079] | 0.7860 vs 0.8090: -0.154 [-0.316, +0.009] | 1.043 / 4.462 (1.045 / 4.638) | 1211 (454) | 6.51 (11.04) | 7 / 7 / 9 |
| rain | k=0 | 0.8535 vs 0.8560: -0.008 [-0.037, +0.021] | 0.8535 vs 0.8710: -0.057 [-0.117, +0.003] | 0.251 / 0.873 (0.253 / 0.878) | 7 (7) | 8.307 (12.21) | 79 / 73 / 51 |
| ref | k=0 | 0.9890 vs 0.9900: -0.118 [-0.400, +0.165] | 0.9890 vs 0.9825: +0.765 [-0.008, +1.538] ~ | 0.607 / 2.424 (0.429 / 1.676) | 60 (58) | 7.89 (12.336) | 0 / 0 / 0 |
| bench | k=0 | 0.9475 vs 0.9545: -0.161 [-0.310, -0.012] | 0.9475 vs 0.9570: -0.218 [-0.413, -0.023] | 0.42 / 1.653 (0.419 / 1.638) | 271 (258) | 7.797 (11.734) | 1 / 1 / 1 |

## Against H = 4 alone

| team | H = 4 + hzCap vs v5 | H = 4 alone vs v5 | H = 4 + hzCap vs reference | H = 4 alone vs reference |
|---|---|---|---|---|
| b2thr | +0.007 | -0.008 | -0.047 | -0.063 |
| b2 | -0.013 | -0.029 | -0.003 | -0.020 |
| check | -0.422 | -0.144 | -0.348 | -0.070 |
| stall | +1.337 | +2.750 | +2.288 | +3.700 |
| heal | -0.224 | -0.552 | -0.154 | -0.482 |
| rain | -0.008 | -0.013 | -0.057 | -0.062 |
| ref | -0.118 | -0.588 | +0.765 | +0.294 |
| bench | -0.161 | -0.126 | -0.218 | -0.184 |

- heal against v5: -0.224 (H = 4 alone -0.552); stall: +1.337 (H = 4 alone +2.750)
- check against v5: 0.9025 vs 0.9420: -0.422 [-0.545, -0.300] (H = 4 -0.144); read next to the stall gap (052 trap)

## Verdict (FR-008; the ref team on a supported loss only)

- **Against v5:** worst check -0.422 of a level; failing teams: none; stall gap 0.1705 -> 0.0775 (narrows: True); passes: True
- **Against the reference:** worst check -0.348 of a level; failing teams: none; stall gap 0.2015 -> 0.0775 (narrows: True); passes: True
- **Overall:** PASS

## Controls

- identity: all base sides equal the cached ones under sha256:713d3b920fd3c3fabb00bb0b979a58031bb7d3d598ee103bc279099a4fe2e9d6
