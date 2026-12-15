# 050: the v5 rule in levels

Written 2026-12-15 1:41:11 PM EST. Steps: the reference `expectimax2-v4?kPly2=2` at the team's levels (047's cached side) minus one level lower on every member (runs/050-evidence/m1-sides), 2,000 paired gauntlets, R0 seeds. A change in levels = the change in clear rate / the team's step. Gains and up-direction steps are approximate (spec edge cases). The rule: no team loses more than 0.5 of a level, and the stall gap (check - stall) narrows.

## Points per level

| team | direction | base | other | points per level [95%] | note |
|---|---|---|---|---|---|
| b2thr | down | 0.8005 | 0.3770 | 42.35 [39.62, 45.08] | legal one level lower |
| b2 | down | 0.9485 | 0.7950 | 15.35 [13.41, 17.29] | legal one level lower |
| check | down | 0.9350 | 0.8415 | 9.35 [7.42, 11.28] | legal one level lower |
| stall | up | 0.7335 | 0.7735 | 4.00 [1.35, 6.65] | illegal one level lower (m1: /home/grant/Desktop/platinum_sim/runs/050-evidence/teams/stall_m1.json: ILLEGAL - 1 violation(s)); calibrated one level higher (FR-002) |
| heal | down | 0.8090 | 0.6595 | 14.95 [12.30, 17.60] | legal one level lower |
| rain | down | 0.8710 | 0.5630 | 30.80 [28.21, 33.39] | legal one level lower |
| ref | down | 0.9825 | 0.9740 | 0.85 [-0.05, 1.75] | legal one level lower |
| bench | down | 0.9570 | 0.9135 | 4.35 [2.86, 5.84] | worker fixture, lowered directly (not validated, as in R0) |

## v5 = `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` against the reference (047's panel; FR-004)

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.8005 | 0.7775 | -2.30 pts [-4.30, -0.30] | 42.35 | -0.054 [-0.102, -0.007] | no |
| b2 | 0.9485 | 0.9500 | +0.15 pts [-0.88, +1.18] | 15.35 | +0.010 (approx.) [-0.058, +0.077] | no |
| check | 0.9350 | 0.9420 | +0.70 pts [-0.35, +1.75] | 9.35 | +0.075 (approx.) [-0.037, +0.187] | no |
| stall | 0.7335 | 0.7715 | +3.80 pts [+1.20, +6.40] | 4.00 | +0.950 (approx.) [+0.299, +1.601] | no |
| heal | 0.8090 | 0.8195 | +1.05 pts [-1.15, +3.25] | 14.95 | +0.070 (approx.) [-0.077, +0.217] | no |
| rain | 0.8710 | 0.8560 | -1.50 pts [-3.32, +0.32] | 30.80 | -0.049 [-0.108, +0.010] | no |
| ref | 0.9825 | 0.9900 | +0.75 pts [+0.12, +1.38] | 0.85 | +0.882 (approx.) [+0.145, +1.620] | no |
| bench | 0.9570 | 0.9545 | -0.25 pts [-0.95, +0.45] | 4.35 | -0.057 [-0.218, +0.103] | no |

- Worst team: bench, -0.057 levels; any team losing more than 0.5 of a level: no.
- Stall gap: reference 0.2015, v5 0.1705 (narrows).
- **Verdict: PASS.**

## 046 to 049 in levels (US4, FR-008)

Grids measured only some teams; a setting 'passes' there only on the teams measured, and the stall gap needs both check and stall. 048's and 049's bases are `hitClear=1`, converted with the reference's steps.

### 046 panel: `expectimax2-v4?kPly2=2&hitClear=1` against `expectimax2-v4?kPly2=2`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.8005 | 0.7950 | -0.55 pts [-2.33, +1.23] | 42.35 | -0.013 [-0.055, +0.029] | no |
| b2 | 0.9485 | 0.9500 | +0.15 pts [-0.77, +1.07] | 15.35 | +0.010 (approx.) [-0.050, +0.070] | no |
| check | 0.9350 | 0.9350 | +0.00 pts [-0.83, +0.83] | 9.35 | +0.000 [-0.089, +0.089] | no |
| stall | 0.7335 | 0.7385 | +0.50 pts [-0.89, +1.89] | 4.00 | +0.125 (approx.) [-0.222, +0.472] | no |
| heal | 0.8090 | 0.8040 | -0.50 pts [-1.99, +0.99] | 14.95 | -0.033 [-0.133, +0.066] | no |
| rain | 0.8710 | 0.8470 | -2.40 pts [-4.16, -0.64] | 30.80 | -0.078 [-0.135, -0.021] | no |
| ref | 0.9825 | 0.9780 | -0.45 pts [-0.88, -0.02] | 0.85 | -0.529 [-1.032, -0.027] | FAIL |
| bench | 0.9570 | 0.9565 | -0.05 pts [-0.58, +0.48] | 4.35 | -0.011 [-0.133, +0.110] | no |

- Worst: ref -0.529 levels; stall gap 0.2015 to 0.1965 (narrows); under the restated rule: **fails**.

### 047 panel: `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` against `expectimax2-v4?kPly2=2`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.8005 | 0.7775 | -2.30 pts [-4.30, -0.30] | 42.35 | -0.054 [-0.102, -0.007] | no |
| b2 | 0.9485 | 0.9500 | +0.15 pts [-0.88, +1.18] | 15.35 | +0.010 (approx.) [-0.058, +0.077] | no |
| check | 0.9350 | 0.9420 | +0.70 pts [-0.35, +1.75] | 9.35 | +0.075 (approx.) [-0.037, +0.187] | no |
| stall | 0.7335 | 0.7715 | +3.80 pts [+1.20, +6.40] | 4.00 | +0.950 (approx.) [+0.299, +1.601] | no |
| heal | 0.8090 | 0.8195 | +1.05 pts [-1.15, +3.25] | 14.95 | +0.070 (approx.) [-0.077, +0.217] | no |
| rain | 0.8710 | 0.8560 | -1.50 pts [-3.32, +0.32] | 30.80 | -0.049 [-0.108, +0.010] | no |
| ref | 0.9825 | 0.9900 | +0.75 pts [+0.12, +1.38] | 0.85 | +0.882 (approx.) [+0.145, +1.620] | no |
| bench | 0.9570 | 0.9545 | -0.25 pts [-0.95, +0.45] | 4.35 | -0.057 [-0.218, +0.103] | no |

- Worst: bench -0.057 levels; stall gap 0.2015 to 0.1705 (narrows); under the restated rule: **passes**.

### 047 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.7775 | -1.75 pts [-3.10, -0.40] | 42.35 | -0.041 [-0.073, -0.009] | no |
| b2 | 0.9500 | 0.9500 | +0.00 pts [-0.72, +0.72] | 15.35 | +0.000 [-0.047, +0.047] | no |
| check | 0.9350 | 0.9420 | +0.70 pts [-0.10, +1.50] | 9.35 | +0.075 (approx.) [-0.010, +0.160] | no |
| stall | 0.7385 | 0.7715 | +3.30 pts [+0.68, +5.92] | 4.00 | +0.825 (approx.) [+0.169, +1.481] | no |
| heal | 0.8040 | 0.8195 | +1.55 pts [-0.63, +3.73] | 14.95 | +0.104 (approx.) [-0.042, +0.249] | no |
| rain | 0.8470 | 0.8560 | +0.90 pts [-0.28, +2.08] | 30.80 | +0.029 (approx.) [-0.009, +0.068] | no |
| ref | 0.9780 | 0.9900 | +1.20 pts [+0.51, +1.89] | 0.85 | +1.412 (approx.) [+0.599, +2.225] | no |
| bench | 0.9565 | 0.9545 | -0.20 pts [-0.70, +0.30] | 4.35 | -0.046 [-0.161, +0.069] | no |

- Worst: bench -0.046 levels; stall gap 0.1965 to 0.1705 (narrows); under the restated rule: **passes**.

### 047 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=2` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| stall | 0.7385 | 0.6700 | -6.85 pts [-9.65, -4.05] | 4.00 | -1.713 (approx.) [-2.413, -1.012] | FAIL |
| heal | 0.8040 | 0.7135 | -9.05 pts [-11.62, -6.48] | 14.95 | -0.605 [-0.777, -0.434] | FAIL |
| rain | 0.8470 | 0.8420 | -0.50 pts [-1.80, +0.80] | 30.80 | -0.016 [-0.058, +0.026] | no |

- Worst: stall -1.713 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

### 047 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=4` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| stall | 0.7385 | 0.8815 | +14.30 pts [+11.91, +16.69] | 4.00 | +3.575 (approx.) [+2.977, +4.173] | no |
| heal | 0.8040 | 0.7370 | -6.70 pts [-9.27, -4.13] | 14.95 | -0.448 [-0.620, -0.277] | no |
| rain | 0.8470 | 0.8520 | +0.50 pts [-0.90, +1.90] | 30.80 | +0.016 (approx.) [-0.029, +0.062] | no |

- Worst: heal -0.448 levels; stall gap not measured (needs check and stall); under the restated rule: **passes** (on the teams measured).

### 047 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=8` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| stall | 0.7385 | 0.8285 | +9.00 pts [+6.48, +11.52] | 4.00 | +2.250 (approx.) [+1.621, +2.879] | no |
| heal | 0.8040 | 0.5065 | -29.75 pts [-32.56, -26.94] | 14.95 | -1.990 [-2.178, -1.802] | FAIL |
| rain | 0.8470 | 0.8555 | +0.85 pts [-0.57, +2.27] | 30.80 | +0.028 (approx.) [-0.018, +0.074] | no |

- Worst: heal -1.990 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

### 048 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=1&horizonAttack=1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.6245 | -17.05 pts [-19.72, -14.38] | 42.35 | -0.403 [-0.466, -0.340] | no |
| stall | 0.7385 | 0.8200 | +8.15 pts [+5.59, +10.71] | 4.00 | +2.038 (approx.) [+1.398, +2.677] | no |
| heal | 0.8040 | 0.7065 | -9.75 pts [-12.32, -7.18] | 14.95 | -0.652 [-0.824, -0.480] | FAIL |
| rain | 0.8470 | 0.7190 | -12.80 pts [-15.21, -10.39] | 30.80 | -0.416 [-0.494, -0.337] | no |

- Worst: heal -0.652 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

### 048 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=2&horizonAttack=1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.6275 | -16.75 pts [-19.33, -14.17] | 42.35 | -0.396 [-0.456, -0.335] | no |
| stall | 0.7385 | 0.7585 | +2.00 pts [-0.72, +4.72] | 4.00 | +0.500 (approx.) [-0.179, +1.179] | no |
| heal | 0.8040 | 0.6665 | -13.75 pts [-16.43, -11.07] | 14.95 | -0.920 [-1.099, -0.740] | FAIL |
| rain | 0.8470 | 0.6905 | -15.65 pts [-18.04, -13.26] | 30.80 | -0.508 [-0.586, -0.430] | FAIL |

- Worst: heal -0.920 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

### 048 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=4&horizonAttack=1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.6420 | -15.30 pts [-17.89, -12.71] | 42.35 | -0.361 [-0.422, -0.300] | no |
| stall | 0.7385 | 0.8135 | +7.50 pts [+4.92, +10.08] | 4.00 | +1.875 (approx.) [+1.230, +2.520] | no |
| heal | 0.8040 | 0.6430 | -16.10 pts [-18.80, -13.40] | 14.95 | -1.077 [-1.257, -0.897] | FAIL |
| rain | 0.8470 | 0.6725 | -17.45 pts [-19.87, -15.03] | 30.80 | -0.567 [-0.645, -0.488] | FAIL |

- Worst: heal -1.077 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

### 048 grid: `expectimax2-v4?kPly2=2&hitClear=1&horizon=8&horizonAttack=1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.6355 | -15.95 pts [-18.54, -13.36] | 42.35 | -0.377 [-0.438, -0.315] | no |
| stall | 0.7385 | 0.8145 | +7.60 pts [+5.05, +10.15] | 4.00 | +1.900 (approx.) [+1.262, +2.538] | no |
| heal | 0.8040 | 0.6575 | -14.65 pts [-17.34, -11.96] | 14.95 | -0.980 [-1.160, -0.800] | FAIL |
| rain | 0.8470 | 0.6740 | -17.30 pts [-19.70, -14.90] | 30.80 | -0.562 [-0.640, -0.484] | FAIL |

- Worst: heal -0.980 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

### 049 grid: `expectimax2-v4?kPly2=2&hitClear=1&matchW=0.1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.7240 | -7.10 pts [-9.29, -4.91] | 42.35 | -0.168 [-0.219, -0.116] | no |
| stall | 0.7385 | 0.7755 | +3.70 pts [+1.43, +5.97] | 4.00 | +0.925 (approx.) [+0.358, +1.492] | no |
| heal | 0.8040 | 0.7970 | -0.70 pts [-2.76, +1.36] | 14.95 | -0.047 [-0.184, +0.091] | no |
| rain | 0.8470 | 0.8745 | +2.75 pts [+1.01, +4.49] | 30.80 | +0.089 (approx.) [+0.033, +0.146] | no |

- Worst: b2thr -0.168 levels; stall gap not measured (needs check and stall); under the restated rule: **passes** (on the teams measured).

### 049 grid: `expectimax2-v4?kPly2=2&hitClear=1&matchW=0.25` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.7285 | -6.65 pts [-9.10, -4.20] | 42.35 | -0.157 [-0.215, -0.099] | no |
| stall | 0.7385 | 0.7675 | +2.90 pts [+0.34, +5.46] | 4.00 | +0.725 (approx.) [+0.086, +1.364] | no |
| heal | 0.8040 | 0.7815 | -2.25 pts [-4.68, +0.18] | 14.95 | -0.151 [-0.313, +0.012] | no |
| rain | 0.8470 | 0.8750 | +2.80 pts [+0.89, +4.71] | 30.80 | +0.091 (approx.) [+0.029, +0.153] | no |

- Worst: b2thr -0.157 levels; stall gap not measured (needs check and stall); under the restated rule: **passes** (on the teams measured).

### 049 grid: `expectimax2-v4?kPly2=2&hitClear=1&matchW=0.5` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.7105 | -8.45 pts [-10.94, -5.96] | 42.35 | -0.200 [-0.258, -0.141] | no |
| stall | 0.7385 | 0.7750 | +3.65 pts [+0.99, +6.31] | 4.00 | +0.912 (approx.) [+0.248, +1.577] | no |
| heal | 0.8040 | 0.7460 | -5.80 pts [-8.37, -3.23] | 14.95 | -0.388 [-0.560, -0.216] | no |
| rain | 0.8470 | 0.8700 | +2.30 pts [+0.25, +4.35] | 30.80 | +0.075 (approx.) [+0.008, +0.141] | no |

- Worst: heal -0.388 levels; stall gap not measured (needs check and stall); under the restated rule: **passes** (on the teams measured).

### 049 grid: `expectimax2-v4?kPly2=2&hitClear=1&matchW=1` against `expectimax2-v4?kPly2=2&hitClear=1`

| team | base | candidate | change [95%] | points per level | change in levels [95%] | > 0.5 level lost |
|---|---|---|---|---|---|---|
| b2thr | 0.7950 | 0.5580 | -23.70 pts [-26.36, -21.04] | 42.35 | -0.560 [-0.622, -0.497] | FAIL |
| stall | 0.7385 | 0.5700 | -16.85 pts [-19.76, -13.94] | 4.00 | -4.213 (approx.) [-4.940, -3.485] | FAIL |
| heal | 0.8040 | 0.2385 | -56.55 pts [-59.11, -53.99] | 14.95 | -3.783 [-3.954, -3.612] | FAIL |
| rain | 0.8470 | 0.6930 | -15.40 pts [-17.83, -12.97] | 30.80 | -0.500 [-0.579, -0.421] | no |

- Worst: stall -4.213 levels; stall gap not measured (needs check and stall); under the restated rule: **fails** (on the teams measured).

