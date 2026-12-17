# 052 panel: mw0.1 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=1&matchW=0.1`) on the eight R0 teams

Written 2026-12-17 1:58:26 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) | lost at Lucian (cand / v5 / ref) |
|---|---|---|---|---|---|---|---|
| b2thr | mw0.1 | 0.7135 vs 0.7775: -0.151 [-0.203, -0.099] | 0.7135 vs 0.8005: -0.205 [-0.260, -0.150] | 0.286 / 1.164 (0.958 / 8.626) | 8 (6) | 3.431 (12.421) | 260 / 93 / 66 |
| b2 | mw0.1 | 0.9525 vs 0.9500: +0.016 [-0.041, +0.074] ~ | 0.9525 vs 0.9485: +0.026 [-0.047, +0.099] ~ | 0.13 / 0.462 (0.143 / 0.5) | 3 (1) | 3.475 (13.649) | 34 / 38 / 29 |
| check | mw0.1 | 0.9525 vs 0.9420: +0.112 [-0.020, +0.244] ~ | 0.9525 vs 0.9350: +0.187 [+0.044, +0.330] ~ | 0.196 / 0.712 (0.206 / 0.758) | 1 (1) | 3.291 (13.304) | 4 / 7 / 6 |
| stall | mw0.1 | 0.7845 vs 0.7715: +0.325 [-0.246, +0.896] ~ | 0.7845 vs 0.7335: +1.275 [+0.621, +1.929] ~ | 0.865 / 4.513 (0.881 / 4.499) | 742 (670) | 3.469 (11.013) | 25 / 22 / 15 |
| heal | mw0.1 | 0.8065 vs 0.8195: -0.087 [-0.232, +0.058] | 0.8065 vs 0.8090: -0.017 [-0.177, +0.144] | 1.197 / 5.386 (1.045 / 4.638) | 1053 (454) | 3.36 (11.888) | 8 / 7 / 9 |
| rain | mw0.1 | 0.8750 vs 0.8560: +0.062 [+0.006, +0.117] ~ | 0.8750 vs 0.8710: +0.013 [-0.048, +0.074] ~ | 0.202 / 0.725 (0.253 / 0.878) | 7 (7) | 3.284 (13.839) | 59 / 73 / 51 |
| ref | mw0.1 | 0.9860 vs 0.9900: -0.471 [-1.200, +0.258] | 0.9860 vs 0.9825: +0.412 [-0.443, +1.267] ~ | 0.492 / 1.97 (0.429 / 1.676) | 56 (58) | 3.701 (13.854) | 0 / 0 / 0 |
| bench | mw0.1 | 0.9580 vs 0.9545: +0.080 [-0.183, +0.344] ~ | 0.9580 vs 0.9570: +0.023 [-0.240, +0.286] ~ | 0.431 / 1.782 (0.419 / 1.638) | 209 (258) | 3.389 (13.127) | 0 / 1 / 1 |

## Verdict (FR-006; the ref team on a supported loss only, clarify Q1)

- **Against v5:** worst ref -0.471 of a level; failing teams: none; stall gap 0.1705 -> 0.168 (narrows: True); passes: True
- **Against the reference:** worst b2thr -0.205 of a level; failing teams: none; stall gap 0.2015 -> 0.168 (narrows: True); passes: True
- **Overall:** PASS

## Controls

- bases reused (hash sha256:d136a6b80406e885f2ad46fcb179c2dc8c9413edd42d7109444177bf1bc04efb)
