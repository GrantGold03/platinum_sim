# 052 summary: H = 4 and matchW on the eight R0 teams

Written 2026-12-17 3:22:32 PM EST; 2000 paired gauntlets per team, Shift, decomp-ai, R0 seeds. Levels from runs/050-evidence/steps.json (~ = approximate: a gain, or stall's step measured one level up).

| candidate | verdict | stall vs v5 (levels) | worst vs v5 | worst vs reference | failing teams (v5 / ref) | gauntlets/s, mean over teams (v5) |
|---|---|---|---|---|---|---|
| h4 | FAIL | +2.750 | ref -0.588 | heal -0.482 | heal / - | 11.26 (12.89) |
| mw0.1 | PASS | +0.325 | ref -0.471 | b2thr -0.205 | - / - | 3.42 (12.89) |
| mw0.25 | PASS | +0.100 | check -0.385 | check -0.310 | - / - | 3.30 (12.89) |
| mw0.5 | FAIL | -0.050 | check -1.701 | check -1.626 | check, heal / check, heal | 3.23 (12.89) |

- **Passing:** mw0.1, mw0.25
- **Best (FR-006, R5):** mw0.1
