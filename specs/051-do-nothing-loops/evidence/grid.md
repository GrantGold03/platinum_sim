# 051 grid: the Full Restore weight on stall, heal and b2thr

Written 2026-12-16 1:01:56 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) |
|---|---|---|---|---|---|---|
| stall | 0.25 | 0.7975 vs 0.7715: +0.650 [+0.097, +1.203] ~ | 0.7975 vs 0.7335: +1.600 [+0.971, +2.229] ~ | 0.854 / 4.617 (0.881 / 4.499) | 945 (670) | 11.871 (11.013) |
| stall | 0.5 | 0.7045 vs 0.7715: -1.675 [-2.337, -1.013] ~ | 0.7045 vs 0.7335: -0.725 [-1.403, -0.047] ~ | 2.619 / 15.05 (0.881 / 4.499) | 5393 (670) | 9.613 (11.013) |
| stall | 0.75 | 0.5615 vs 0.7715: -5.250 [-5.962, -4.538] ~ | 0.5615 vs 0.7335: -4.300 [-5.017, -3.583] ~ | 5.56 / 34.004 (0.881 / 4.499) | 15181 (670) | 7.732 (11.013) |
| stall | 1.0 | 0.2150 vs 0.7715: -13.912 [-14.560, -13.265] ~ | 0.2150 vs 0.7335: -12.962 [-13.613, -12.312] ~ | 8.78 / 57.602 (0.881 / 4.499) | 22847 (670) | 6.559 (11.013) |
| heal | 0.25 | 0.7910 vs 0.8195: -0.191 [-0.350, -0.031] | 0.7910 vs 0.8090: -0.120 [-0.286, +0.045] | 1.581 / 7.221 (1.045 / 4.638) | 1082 (454) | 11.277 (11.888) |
| heal | 0.5 | 0.5705 vs 0.8195: -1.666 [-1.847, -1.485] | 0.5705 vs 0.8090: -1.595 [-1.781, -1.409] | 2.982 / 18.267 (1.045 / 4.638) | 4420 (454) | 9.853 (11.888) |
| heal | 0.75 | 0.2405 vs 0.8195: -3.873 [-4.044, -3.702] | 0.2405 vs 0.8090: -3.803 [-3.974, -3.632] | 4.294 / 31.666 (1.045 / 4.638) | 6898 (454) | 8.474 (11.888) |
| heal | 1.0 | 0.2010 vs 0.8195: -4.137 [-4.301, -3.973] | 0.2010 vs 0.8090: -4.067 [-4.233, -3.901] | 4.868 / 40.398 (1.045 / 4.638) | 9112 (454) | 8.06 (11.888) |
| b2thr | 0.25 | 0.7280 vs 0.7775: -0.117 [-0.169, -0.065] | 0.7280 vs 0.8005: -0.171 [-0.227, -0.115] | 0.513 / 2.971 (0.958 / 8.626) | 9 (6) | 13.201 (12.421) |
| b2thr | 0.5 | 0.5430 vs 0.7775: -0.554 [-0.618, -0.490] | 0.5430 vs 0.8005: -0.608 [-0.672, -0.544] | 0.562 / 2.948 (0.958 / 8.626) | 20 (6) | 13.331 (12.421) |
| b2thr | 0.75 | 0.3600 vs 0.7775: -0.986 [-1.050, -0.921] | 0.3600 vs 0.8005: -1.040 [-1.104, -0.977] | 1.008 / 4.534 (0.958 / 8.626) | 108 (6) | 12.13 (12.421) |
| b2thr | 1.0 | 0.2040 vs 0.7775: -1.354 [-1.414, -1.294] | 0.2040 vs 0.8005: -1.409 [-1.468, -1.349] | 2.945 / 15.633 (0.958 / 8.626) | 3829 (6) | 10.787 (12.421) |

## Choice (FR-009)

- wFR 0.25: lowest interval end -0.350 (qualifies); stall vs v5 +0.650
- wFR 0.5: lowest interval end -2.337 (fails); stall vs v5 -1.675
- wFR 0.75: lowest interval end -5.962 (fails); stall vs v5 -5.250
- wFR 1.0: lowest interval end -14.560 (fails); stall vs v5 -13.912
- Chosen: wFR 0.25 (best stall +0.650; ties within 0.05 go to the weight nearest 0.1).

## Top no-progress matchups

- stall wFR 0.25: cynthia GLISCOR vs GARCHOMP 2260 turns; cynthia MILOTIC vs GARCHOMP 1119 turns; cynthia BLISSEY vs GARCHOMP 891 turns; lucian GARDEVOIR vs ALAKAZAM 603 turns; cynthia BLISSEY vs TOGEKISS 429 turns
- stall wFR 0.5: lucian GARDEVOIR vs ALAKAZAM 5064 turns; cynthia GARDEVOIR vs TOGEKISS 3228 turns; cynthia BLISSEY vs TOGEKISS 2424 turns; cynthia BLISSEY vs ROSERADE 1929 turns; cynthia MILOTIC vs GARCHOMP 1860 turns
- stall wFR 0.75: lucian GARDEVOIR vs ALAKAZAM 12195 turns; cynthia GARDEVOIR vs TOGEKISS 5488 turns; cynthia BLISSEY vs TOGEKISS 5477 turns; lucian BLISSEY vs ALAKAZAM 4416 turns; bertha GARDEVOIR vs GOLEM 4408 turns
- stall wFR 1.0: bertha GARDEVOIR vs GOLEM 15287 turns; lucian GARDEVOIR vs ALAKAZAM 13207 turns; aaron GLISCOR vs SCIZOR 10599 turns; aaron BLISSEY vs SCIZOR 8399 turns; lucian BLISSEY vs ALAKAZAM 7905 turns
- heal wFR 0.25: cynthia MILOTIC vs TOGEKISS 2465 turns; cynthia MILOTIC vs GARCHOMP 2216 turns; lucian GARDEVOIR vs ALAKAZAM 2102 turns; lucian MILOTIC vs ESPEON 1698 turns; cynthia GLISCOR vs GARCHOMP 757 turns
- heal wFR 0.5: cynthia MILOTIC vs TOGEKISS 7308 turns; lucian GARDEVOIR vs ALAKAZAM 7068 turns; lucian BLISSEY vs ALAKAZAM 3655 turns; cynthia BLISSEY vs TOGEKISS 2633 turns; lucian MILOTIC vs ESPEON 2138 turns
- heal wFR 0.75: bertha GLISCOR vs GOLEM 14728 turns; cynthia BLISSEY vs TOGEKISS 8879 turns; lucian BLISSEY vs ALAKAZAM 5566 turns; lucian GARDEVOIR vs ALAKAZAM 5397 turns; cynthia MILOTIC vs TOGEKISS 2873 turns
- heal wFR 1.0: bertha GLISCOR vs GOLEM 17103 turns; lucian GARDEVOIR vs ALAKAZAM 7196 turns; aaron MILOTIC vs SCIZOR 7038 turns; aaron GLISCOR vs SCIZOR 6553 turns; cynthia BLISSEY vs TOGEKISS 6437 turns
- b2thr wFR 0.25: lucian ROTOM vs ALAKAZAM 2465 turns; lucian GARCHOMP vs ALAKAZAM 1325 turns; aaron GARCHOMP vs DRAPION 971 turns; lucian STARAPTOR vs ALAKAZAM 249 turns; aaron STARAPTOR vs DRAPION 161 turns
- b2thr wFR 0.5: lucian STARAPTOR vs ALAKAZAM 2000 turns; aaron GARCHOMP vs DRAPION 876 turns; lucian ROTOM vs ALAKAZAM 841 turns; lucian GARCHOMP vs ALAKAZAM 689 turns; lucian FLOATZEL vs ALAKAZAM 297 turns
- b2thr wFR 0.75: lucian STARAPTOR vs ALAKAZAM 2316 turns; flint STARAPTOR vs RAPIDASH 1225 turns; flint INFERNAPE vs RAPIDASH 908 turns; aaron GARCHOMP vs DRAPION 906 turns; flint GARCHOMP vs RAPIDASH 665 turns
- b2thr wFR 1.0: bertha STARAPTOR vs GOLEM 14198 turns; bertha GARCHOMP vs GOLEM 2468 turns; flint STARAPTOR vs RAPIDASH 2327 turns; lucian STARAPTOR vs ALAKAZAM 2100 turns; flint INFERNAPE vs RAPIDASH 1467 turns
- stall v5: cynthia GLISCOR vs GARCHOMP 2386 turns; cynthia BLISSEY vs GARCHOMP 1053 turns; cynthia MILOTIC vs GARCHOMP 781 turns; cynthia BLISSEY vs TOGEKISS 645 turns; cynthia ROSERADE vs SPIRITOMB 450 turns
- heal v5: cynthia MILOTIC vs GARCHOMP 1592 turns; lucian MILOTIC vs ESPEON 1533 turns; lucian GARDEVOIR vs ALAKAZAM 985 turns; cynthia GLISCOR vs GARCHOMP 795 turns; cynthia MILOTIC vs TOGEKISS 583 turns
- b2thr v5: lucian ROTOM vs ALAKAZAM 13017 turns; lucian GARCHOMP vs ALAKAZAM 2026 turns; aaron GARCHOMP vs DRAPION 987 turns; lucian STARAPTOR vs ALAKAZAM 223 turns; aaron STARAPTOR vs DRAPION 170 turns
