# 052 panel: mw0.25 (`expectimax2-v4?kPly2=2&hitClear=1&horizon=1&matchW=0.25`) on the eight R0 teams

Written 2026-12-17 12:39:25 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| team | weight | vs v5 (levels, 95%) | vs reference (levels, 95%) | no-progress stretches / turns per gauntlet (v5) | failed moves (v5) | gauntlets/s (v5) | lost at Lucian (cand / v5 / ref) |
|---|---|---|---|---|---|---|---|
| b2thr | mw0.25 | 0.7110 vs 0.7775: -0.157 [-0.215, -0.099] | 0.7110 vs 0.8005: -0.211 [-0.268, -0.154] | 0.338 / 1.331 (0.958 / 8.626) | 12 (6) | 3.125 (12.421) | 219 / 93 / 66 |
| b2 | mw0.25 | 0.9535 vs 0.9500: +0.023 [-0.049, +0.095] ~ | 0.9535 vs 0.9485: +0.033 [-0.041, +0.106] ~ | 0.123 / 0.429 (0.143 / 0.5) | 3 (1) | 3.487 (13.649) | 26 / 38 / 29 |
| check | mw0.25 | 0.9060 vs 0.9420: -0.385 [-0.560, -0.210] | 0.9060 vs 0.9350: -0.310 [-0.489, -0.132] | 0.301 / 1.095 (0.206 / 0.758) | 17 (1) | 3.064 (13.304) | 5 / 7 / 6 |
| stall | mw0.25 | 0.7755 vs 0.7715: +0.100 [-0.519, +0.719] ~ | 0.7755 vs 0.7335: +1.050 [+0.381, +1.719] ~ | 1.0 / 5.196 (0.881 / 4.499) | 1142 (670) | 3.412 (11.013) | 28 / 22 / 15 |
| heal | mw0.25 | 0.7845 vs 0.8195: -0.234 [-0.398, -0.071] | 0.7845 vs 0.8090: -0.164 [-0.324, -0.003] | 1.878 / 10.597 (1.045 / 4.638) | 2273 (454) | 3.066 (11.888) | 12 / 7 / 9 |
| rain | mw0.25 | 0.8755 vs 0.8560: +0.063 [+0.003, +0.124] ~ | 0.8755 vs 0.8710: +0.015 [-0.046, +0.075] ~ | 0.195 / 0.712 (0.253 / 0.878) | 3 (7) | 3.251 (13.839) | 53 / 73 / 51 |
| ref | mw0.25 | 0.9875 vs 0.9900: -0.294 [-1.032, +0.444] | 0.9875 vs 0.9825: +0.588 [-0.274, +1.451] ~ | 0.755 / 2.982 (0.429 / 1.676) | 40 (58) | 3.656 (13.854) | 0 / 0 / 0 |
| bench | mw0.25 | 0.9665 vs 0.9545: +0.276 [+0.006, +0.546] ~ | 0.9665 vs 0.9570: +0.218 [-0.051, +0.488] ~ | 0.483 / 2.002 (0.419 / 1.638) | 174 (258) | 3.329 (13.127) | 0 / 1 / 1 |

## Verdict (FR-006; the ref team on a supported loss only, clarify Q1)

- **Against v5:** worst check -0.385 of a level; failing teams: none; stall gap 0.1705 -> 0.1305 (narrows: True); passes: True
- **Against the reference:** worst check -0.310 of a level; failing teams: none; stall gap 0.2015 -> 0.1305 (narrows: True); passes: True
- **Overall:** PASS

## Controls

- bases reused (hash sha256:d136a6b80406e885f2ad46fcb179c2dc8c9413edd42d7109444177bf1bc04efb)
