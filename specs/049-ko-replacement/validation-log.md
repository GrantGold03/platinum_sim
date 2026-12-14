# Validation log: 049 replacement-aware KO (v5 retune R3a)

**Base**: `main` 6712323 (048 merged, nightly save 2026-12-10). Branch `049-ko-replacement`.

## The diagnosis that motivates the feature (2026-12-14, 10:13 to 11:26 AM EST; read-only, no `sim/` change)

Scripts and outputs: `evidence/trace/`. Seeds are R0's `v5-r0|b2thr`; the base is `expectimax2-v4?kPly2=2&hitClear=1`, and H = 1 is
`&horizon=1`. The 047 side caches `runs/047-evidence/sides/b2thr__*` give the per-gauntlet clears and `lost_at`.

1. **No status moves on b2thr.** The R0 counts show `status_moves` 0 for every side. Do-nothing moves cannot explain its loss.
2. **Where H = 1 loses:** at Lucian, with losses there rising from 59 (base) to 93 (H = 1) per 2,000. Cynthia's are unchanged (344
   and 343).
3. **Counterfactual replay** (`trace_cf.mjs`): the base plays, and at each decision the H = 1 policy is asked in the same position.
   - **Control:** the base's clears match the cache on 491 of 491 gauntlets.
   - **Positive control:** v1 as the second policy disagrees on 24% of decisions.
   - **Result:** H = 1 disagrees on 0.4 to 0.5% of decisions (300 ordinary gauntlets) and 0.9% (the 191 discordant ones).
   - **At Lucian,** the disagreements are almost all one position, on turn 4: a full Weavile against Mr. Mime at about 45% under
     Reflect. The base switches to Garchomp, and H = 1 attacks with Night Slash or Ice Punch (`cf_disc.txt`).
4. **Scores** (`dump_mime.mjs`):
   - switch to Garchomp: 2.5000;
   - Night Slash: 2.4900 under the base, 2.5000 under H = 1.
   - The 0.01 is the leaf's Reflect-turn term (0.05 × 1 turn ÷ 5). With H = 1 Reflect runs out, the two tie, and the tie goes to
     the move (request order).
5. **Hybrid** (`hybrid.mjs`): the base everywhere, with H = 1's choice only when the foe is Lucian's Mr. Mime.
   - 120 decisions flipped over 2,000 gauntlets.
   - Clears fell from 1,590 to 1,567 (35 / 12 discordant, McNemar p 0.0011), and Lucian losses rose from 59 to 87.
   - That is about two thirds of H = 1's whole b2thr loss (-35).
6. **Mechanism** (`hyb_log.mjs`, `hyb_log3.txt`, games 834, 846 and 983):
   - **Weavile's KO** brings in Gallade (Fighting), which beats Weavile; Alakazam's Focus Blast then finishes the run.
   - **Garchomp's KO** brings in Espeon, which Weavile, immune to Psychic, beats.
   - The trainer AI's PostKOSwitchIn picks a counter to the player's active. koStop (v2) ends a first-ply KO line at the leaf, so
     the model never sees which Pokemon comes in.
   - **Also seen:** Weavile and Rotom switching back and forth against Alakazam (a do-nothing case for a later R3 feature).

The owner then scoped R3 on 2026-12-14: "KO-replacement first", followed by the original three parts.

## Design (research R1 to R3)

- **R1:** the leaf reuses `replaceFainted` on a clone: the trainer AI's PostKOSwitchIn prediction, K = 1, memoised, then the
  player's best counter.
- **R2:** `race`, factored out of `matchupScore`, is clamped to [-1, 1] and weighted by `matchW`.
- **R3:** the order is clone, replace, horizon, leaf, term. At w = 0 nothing changes.

## Tests and the Node suite (T004 to T006, 2026-12-14)

- **T004, red:** `sim/test/ko_replacement.test.mjs` before the change: 4 pass, 9 fail (the w > 0 cases need `race` and
  `replaceFainted` in `_internal` and the term). The four passing were the w = 0, terminal, state-unchanged and key-parse tests,
  which hold before the change (w = 0, terminal and state by construction; the key because T003 landed first).
- **T005, green:** 14 / 14 after the change; one test added for the horizon order (R3).
- **A correction found by the tests (research R2):** the race of ordinary moves is already inside [-1, 1], because damage outcomes
  are capped at the target's HP. Only fixed-damage moves leave it. The clamp test uses Seismic Toss against a Houndoom at 10 HP.
- **T006, Node suite inside `sim/`,** 12:48 to 12:50 PM EST: **586 pass, 0 fail, exit 0** (572 + 14).
- **T007, identity** (SC-002), 12:50 to 12:52 PM EST: v4 on b2 and stall, 200 each, first seeds equal, **0 discordant** against
  `main`'s R0 sides (b2 183 / 183, stall 144 / 144). Branch hash sha256:5453bea87de4....

## US1 scenario 2: the Lucian position re-scored (T008, `evidence/trace/lucian.mjs`, `lucian.txt`)

Three of the diagnosis positions (Weavile 153/153 against Mr. Mime at 55, 59 and 49 / 121, Lucian turn 4):
- **w = 0** reproduces the diagnosis. H = 0 picks the switch (2.5000 against 2.4900); H = 1 ties at 2.5000 and picks the attack.
- **Every w > 0** picks the switch to Garchomp, at H = 0 and at H = 1. The attack's score drops and the switch's rises; for
  example, the first position at H = 1, w = 0.25: Night Slash 2.3837, switch 2.5758.
- Scenario 2 is met: attacking with Weavile scores lower than today, and both scores are logged.

## The grid (T009; 2026-12-14, 12:52 to 3:48 PM EST; `evidence/grid-report.md`)

Base `expectimax2-v4?kPly2=2&hitClear=1` against `&matchW=w`, 2,000 paired gauntlets per team and weight, McNemar exact.

**Positive control:** the base reproduces 047's base on every one of the 2,000 gauntlets per grid team (checked seed by seed) (b2thr 1,590, stall 1,477, heal 1,608, rain 1,694
clears).

| w | b2thr (picks) | stall | heal | rain | b2thr losses at Lucian | b2thr vol. switches | gauntlets/s |
|---|---|---|---|---|---|---|---|
| base | 0.7950 | 0.7385 | 0.8040 | 0.8470 | 59 | 53,152 | 11.8 to 13.1 |
| 0.1 | 0.7240, **p 3e-10 (loss)** | 0.7755, p 0.002 (gain) | 0.7970, p 0.54 | 0.8745, p 0.002 (gain) | 228 | 21,124 | 3.3 to 3.6 |
| 0.25 | 0.7285, **p 1e-7 (loss)** | 0.7675, p 0.029 (gain) | 0.7815, p 0.076 | 0.8750, p 0.005 (gain) | 199 | 19,343 | 3.4 to 3.5 |
| 0.5 | 0.7105, **p 4e-11 (loss)** | 0.7750, p 0.008 (gain) | 0.7460, **p 1e-5 (loss)** | 0.8700, p 0.031 (gain) | 202 | 19,326 | 3.0 to 3.5 |
| 1 | 0.5580, **p 1e-62 (loss)** | 0.5700, **p 1e-28 (loss)** | 0.2385, **p 1e-251 (loss)** | 0.6930, **p 5e-34 (loss)** | 379 | 55,574 | 2.4 to 3.3 |

**FR-009: every weight has a supported loss on b2thr, so the knob stays off (w = 0).** SC-003 is met: the rule was run and its
reason logged. SC-004: the losses at Lucian rose from 59 to 199 to 228 (w ≤ 0.5) instead of falling.

- **Speed:** the term costs about 3.5 to 4 times the time (a matchup score per leaf, and a trainer-AI view per new KO signature).
- **Gains:** stall (+2.9 to +3.7 points) and rain (+2.3 to +2.8, which recovers 046's rain loss) at w ≤ 0.5. They are recorded for
  a follow-up but do not change the rule's verdict.

## Why b2thr loses (2026-12-14, 3:49 to 3:50 PM EST; `evidence/trace/cfw_*.txt`)

The same counterfactual replay as the diagnosis, with w = 0.1 as the second policy. The base plays 150 b2thr gauntlets (control:
clears match the cache on 150 of 150).
- **w = 0.1 disagrees on 7.3 to 7.6% of decisions** (H = 1 disagreed on 0.5%). Against Lucian it disagrees on 16 to 17%: 484
  decisions, of which 455 are "base switches, w = 0.1 attacks".
- **The dominant case:** Rotom against Alakazam, both at full HP (214 decisions). The base switches to Weavile; w = 0.1 stays in and
  uses Shadow Ball.
- **Why the base's line wins:** it is the switch loop seen in the diagnosis logs, and it is good play.
  - Weavile is immune to Psychic, and Rotom, a Ghost, is immune to Focus Blast.
  - The trainer AI aims its move at the Pokemon on the field. Each switch puts the immune one in front of the incoming move, until
    Alakazam's PP runs down.
  - The matchup term scores the static matchup of the leaf's actives. Weavile against Alakazam is bad (Focus Blast does 4×), so
    the term penalises the pivot and breaks the loop.
- **The lesson for R3:** a static matchup score in the leaf over-rides the search's own read of the turn's immunities. Any later
  matchup or replacement term must keep switch pivots of this kind told apart, much as 048 found for free damage. Applying the term
  only at KO leaves (clarify Q1's option A) would leave non-KO positions like this one unchanged. That is a candidate follow-up, and
  the owner decides.

## Gates (T014, 2026-12-14)

- Node inside `sim/`, 3:52 to 3:54 PM EST: **586 pass, 0 fail, exit 0**.
- Full pytest, 3:54 to 5:44 PM EST: **811 passed, 4 xfailed, 1 warning in 6,567.86 s, exit 0**.
- Merged with `matchW` absent in v1/v2/v4 (off), as a record.
