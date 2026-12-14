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
