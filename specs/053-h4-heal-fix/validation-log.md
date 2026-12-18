# Validation log: 053, fix H = 4's heal loss

Owner decisions (2026-12-18): fix H = 4's heal loss (over registering matchW 0.1 or moving on); clarify Q1, the grid value is
the largest stall gain among values with heal above −0.5 of a level against v5 (else the best heal); clarify Q2, stop after the
diagnosis; after the diagnosis (explained in plain terms on request), the race-capped horizon approved with a grid.

## Phase A: diagnosis (read-only; 11:05 to 11:19 AM EST)

Full report: `evidence/diag.md` (+ `diag.json`, `cynthia-matchups.txt`, `breakdown-h4.txt`, `breakdown-cap-prototype.txt`).

- **Identity:** replays of heal's 2,000 R0 gauntlets equal the cached sides for v5 (051) and H = 4 (052), 2000/2000 clears and
  seeds each. Pairing test 3 passed.
- **Where:** v5 clears and H = 4 loses 428 gauntlets (409 at Cynthia); the reverse 263; net 165, all but a few at Cynthia.
- **The first divergence is not the cause:** it falls at Lucian, Flint or Aaron, with the same spread in both directions.
- **How H = 4 plays Cynthia:** battles 18.8 → 29.0 turns; Leech Seed 176 → 3,980, Sing 381 → 1,781, Recover 4,758 → 10,380,
  Toxic 2,493 → 4,629, voluntary switches 3,432 → 8,747. Roserade vs Spiritomb: v5 always attacks, H = 4 seeds and switches;
  Milotic vs Togekiss: Recover over attacks; Milotic vs Garchomp: Toxic over Ice Beam. Garchomp ends most lost battles.
- **Why (score breakdowns, three positions):** a branch with direct damage gets no horizon credit; a branch with a residual gets
  four turns of it, during which nobody attacks, although the foe would KO within about two turns. 047's one-sided-horizon
  finding, located: the over-credit is largest when the damage race is short.

## Phase B: the fix

- **`hzCap=k`** (`sim/policy/expectimax2.mjs` `rollHorizon` + `koTurns`; `sim/gauntlet.mjs` `CANDIDATE_KEYS`): the horizon runs
  min(H, max(1, floor(t) + k)) steps, t the expected turns until either active is knocked out by the other's best attack.
  No attack is applied inside the horizon. Off by default; absent from v1/v2/v4/v5.
- **Tests:** `sim/test/hzcap_key.test.mjs` 4 pass (key values; absent from named players; H = 4 without it equals the log hashes
  recorded before the change and `hzCap=0` differs; at the Roserade vs Spiritomb position `hzCap=0` prefers Grass Knot and H = 4
  alone prefers Leech Seed); `tests/unit/test_fix053_pick.py` 5 pass.
- **Identity under the new code hash** (`sha256:713d3b92...`; 11:25 AM to 12:32 PM EST): v5, the reference and H = 4 on all
  eight teams, 24 sides, each equal to its cached side gauntlet for gauntlet (`evidence/identity.json`, `run-identity.out`).

## Grid (12:33 to 1:05 PM EST; stall and heal, 2,000 paired gauntlets, levels against v5)

| k | stall | heal | speed stall / heal (v5) |
|---|---|---|---|
| 0 | +1.337 [+0.719, +1.956] | **−0.224** [−0.370, −0.079] | 6.29 / 6.51 (11.69 / 11.04) |
| 1 | +0.087 [−0.551, +0.726] | −0.742 [−0.914, −0.571] | 6.32 / 6.71 |
| 2 | +2.300 [+1.710, +2.890] | −0.599 [−0.767, −0.430] | 6.11 / 6.27 |
| H = 4 alone (052) | +2.750 | −0.552 | |

- **Pick: k = 0** (the only value with heal above −0.5).
- k = 1 is worse than both neighbours on both teams. It often gives a two-step horizon, and 047's grid found H = 2 loses on
  both stall and heal (0.670 and 0.714 against 0.7385 and 0.804); the cause of the H = 2 loss is still unverified (parity with
  Wish's two-turn delay is one candidate).

## Panel (1:05 to 1:31 PM EST; `expectimax2-v4?kPly2=2&hitClear=1&horizon=4&hzCap=0`; levels, 95% intervals)

| team | vs v5 | H = 4 alone vs v5 | vs reference | failed moves (v5) | gauntlets/s (v5) |
|---|---|---|---|---|---|
| b2thr | +0.007 | −0.008 | −0.047 | 5 (6) | 7.80 (11.58) |
| b2 | −0.013 | −0.029 | −0.003 | 1 (1) | 8.55 (13.60) |
| check | **−0.422** [−0.545, −0.300] | −0.144 | −0.348 [−0.495, −0.200] | 1 (1) | 7.11 (13.13) |
| stall | **+1.337** [+0.719, +1.956] | +2.750 | +2.288 | 2,382 (670) | 6.29 (11.69) |
| heal | **−0.224** [−0.370, −0.079] | −0.552 | −0.154 | 1,211 (454) | 6.51 (11.04) |
| rain | −0.008 | −0.013 | −0.057 | 7 (7) | 8.31 (12.21) |
| ref | −0.118 [−0.400, +0.165] | −0.588 | +0.765 | 60 (58) | 7.89 (12.34) |
| bench | −0.161 [−0.310, −0.012] | −0.126 | −0.218 | 271 (258) | 7.80 (11.73) |

- **Against v5: PASS.** No team below −0.5 (worst check −0.422); the stall gap narrows 0.1705 → 0.0775.
- **Against the reference: PASS.** Worst check −0.348; the stall gap narrows 0.2015 → 0.0775.
- **Overall: PASS** (FR-008). Heal's loss shrinks from −0.552 to −0.224; stall keeps about half of H = 4's gain (+1.34 of +2.75).
- **Caveats (to read next to the verdict):**
  - **Check loses a supported 0.42 of a level** (2.1 times H = 4's −0.144), close to the limit; its interval reaches −0.545.
  - **The gap narrows partly through check** (052's trap): stall rises 0.0535 in clear rate and check falls 0.0395, so about
    two fifths of the narrowing (0.093) is check getting worse.
  - **Bench** loses a supported 0.16 of a level.
  - **Speed:** 0.53 to 0.68 of v5's (`koTurns` adds a damage calculation per leaf), slower than H = 4 alone (0.67 to 0.96).
  - No-progress turns: stall 4.50 → 3.28; heal about the same (4.64 → 4.46).
- Nothing is registered and no default changes (FR-009). How it lands is the owner's decision.

## Gates

- **Node** (`npm test` in `sim/`, 1:32 to 1:34 PM EST): 599 pass, 0 fail, exit 0 (`evidence/node053_gate.txt`).
- **pytest** (`uv run pytest -q`, 1:35 to 3:26 PM EST): 836 passed, 4 xfailed, 1 warning in 6,707 s (1 h 52 min), exit 0
  (`evidence/pytest053_gate.txt`).
