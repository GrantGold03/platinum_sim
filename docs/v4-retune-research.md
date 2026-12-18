# The v4 retune (to expectimax2-v5): what it entails (research and R0 measurement, 2026-12-09)

Research before any `/speckit-specify`, then the R0 measurement (section 7). Sources: FUTURE-FEATURES (every "For the v4 retune" note, the priority list's
item 5, section 7's 018 entry), `sim/policy/expectimax2.mjs` (header, `V4_OPTS`, `PARAMS`, `leafValue`, `statusPenalty`,
`valuePly2`), `sim/gauntlet.mjs` (`CANDIDATE_KEYS`), the 018, 030, 041, 043, 044a and 045 validation logs. Sections 1 to 6 were
written before any run; section 7 is the R0 measurement.

## 1. What "the retune" is

The battle player (`expectimax2-v4`) looks two turns ahead and then scores the position with a hand-set **leaf** formula. Every
result the optimizer reports (the lowest levels that clear) is only as right as this player is competent (Principle VII). The retune
was deferred until the battle model stopped changing (040 to 042 added weather, drains and heals, hazards; 043 to 045 made the
optimizer offer those moves), so that the measurement ladder runs once on the settled model. That point is now.

## 2. The open problems, grouped by cause

### A. Search budget (018's cuts)

v4 is v2's model with a cheaper search: 4 root AI samples instead of 8, 1 second-ply sample instead of 2, first-ply branches under
weight 0.05 valued by the leaf. On 018's four teams (clear rates 0.80 to 0.95) no loss was measurable, but **near the 0.75
threshold v4 is 2 to 3 points weaker than v2 (p 0.006; pooled p 0.007 over 4,000 pairs)** and a quick B2 optimization settled one
level higher on five of six members. Follow-up (a) on record: test a milder set (kRoot 4 + floor 0.05 without the second-ply cut, or
kRoot 4 alone) on a threshold team. Also on record: `kPly2=4` raised B2 0.9465 to 0.9545 (not a paired test) at about 37% speed.

### B. The leaf does not see past the second turn (the largest group)

`leafValue` scores: alive members (0.25 each) + HP fraction - a fixed status penalty, the opponent's Full Restores, stat stages of
the actives, 0.05 per 5 screen turns, a recharge penalty, and (042) hazards on League Pokemon still to come. It has **no term** for:

| Effect | Evidence that it matters |
|---|---|
| Toxic's escalation (fixed 0.12, whatever the counter) and residual poison/burn beyond 2 turns | 043's **stall gap**: Blissey Softboiled/Toxic/Protect/Stealth Rock clears 0.7125 against 0.8855 with attacks (2,000 pairs, p 1.4e-44); it protects for the safe turn and heals at full HP (265 failed Soft-Boileds) |
| Leech Seed, Ingrain, Aqua Ring after turn 2; a pending Wish | 041: deferred by the owner to the retune; 045: none adopted (p 0.83, 1.0, 0.24) |
| Weather and screen turns left (beyond the 0.05 screen term) | 044a: no weather or screen set adopted on either team |
| Heal tempo (a heal costs a turn of damage) | 041: Wish used about twice per gauntlet, 0.45 points worse without significance (p 0.15, losses at Cynthia) |
| Hazard value of League Pokemon still to come (counted once, unweighted) | 042's clarify: may need tuning |

The leaf weights themselves (alive 0.25, Full Restore 0.10) came from a logistic fit of P(win this battle) over 78,585 greedy-v1
decisions in 2026-10 (the v2 header). That fit had none of the features above, and its data came from the greedy player.

### C. Search shape

- **Do-nothing moves preferred to attacking** (042): a second Stealth Rock is 15% of the model's rock uses on the check team; the
  player keeps a weakened foe in rather than bringing in the next. **051 (2026-12-16) found the cause in v5's loops: the
  trainer's Full Restores** (damage into Full Restore range, or a status, gets healed, and the spent Full Restore counts 0.1);
  raising that weight failed (§7 item 9).
- **Own flinch odds** (030): valuing them lost on B2 (0.9375 vs 0.9585, p 0.0002) because the two-turn search trades sure damage
  for flinch chances. Left open: the leaf's damage-dealt vs damage-avoided weighing, or more depth on flinch turns.
- **Second-ply switches** exist only for a locked Choice holder (034); a wider second-ply switch was left to the retune.

### D. Model gaps that change today's play (correctness, not tuning)

- The move-hit record is cleared on a flinch turn but not on sleep, full paralysis or freeze turns (the game and the live AI
  tracker clear it; 030). Fixing it changes v4's play, so it was held for the retune's measurement.
- Side-effect statuses and confusion are not foreseen (033, Lum Berry); secondary effect chances are ignored. Optional.

## 3. How a change is judged (the existing method)

- **Paired gauntlets**: two policies on the same seeds (`specs/018-expectimax2-v4/scripts/paired_policies.py`, the 028/030 copies
  that pass the battle style), McNemar exact on discordant pairs, 2,000 pairs per team. Measured cost: about 3 minutes per team per
  candidate on this machine (018's ladder: 4 teams x 2,000 pairs in about 12 minutes; 9 to 17 gauntlets/s with stop-on-loss).
  Local, no paid compute.
- **Candidates without code changes**: `expectimax2-v4?key=value&...` (`CANDIDATE_KEYS`: kRoot, kPly2, beam, floor, flinch,
  flinchAtk, crn, and every model knob; since 051 also `wFR`, the leaf's Full Restore weight;
  since 053 `hzCap`, the race-capped horizon). Leaf changes need new keys (a code
  change in `sim/`). Since 051 every side also carries a no-progress count (`noprog`) and counts `-immune` with failed moves.
- **Gates**: replay fixtures pin v1/v2/v4 byte for byte; a changed player must be a **new policy name** or re-record with a reason
  (constitution; section 7: "be a new policy name if not exact").

## 4. Gaps in the method that the retune must close first

1. **No threshold team in the panel** (018 follow-up (c)): the four teams sat at 0.80 to 0.95. The deficit shows at 0.75.
2. **No status-move teams in the panel**: the stall gap, the field and heal sets only show on teams that carry them (042/043's
   check team, the stall team, 041's reference team with Wish, a constructed weather team).
3. **No reference above v4**: "better" has been "not worse than v2", and v2 lacks 040 to 042's model. Under the reference-first rule
   the first build is the expensive one: v4's model with a larger budget (v2's 8 / 2 / no floor, perhaps kPly2 4) as the reference
   that cheaper settings and leaf changes are measured against.
4. **No decision diagnostics in the ladder**: the stall gap was found by counting moves (Protect 2,854, failed Soft-Boileds 265).
   Counts like these (heal at full HP, a second hazard, do-nothing turns, switch loops) should be standard output per candidate.

## 5. A proposed shape (to decide, then split into features)

| Step | What | Size and cost |
|---|---|---|
| R0 (assessment, no `sim/` change) | Build the panel (8 teams: bench, ref, B2 winner, a **threshold team** at about 0.75, the stall team, 043's check team, 041's Wish team, a weather team); baseline v2, v4 and a **heavy v4** (v2's budget, then kPly2 4) on it with decision counts. Says how much of the gap is budget (A) and how much is leaf (B). | Scripts only; about 3 to 4 h machine time |
| R1 (feature) | Correctness fix D (move-hit record on lost turns), measured on the panel. | Small; one ladder pass |
| R2 (feature) | Leaf terms for what lies past the horizon (B): toxic counter, residual damage, seeded/rooted/ring/pending wish, weather and screen turns, heal tempo; each behind a knob, measured alone then together against the heavy reference. Weights either hand-derived per effect or refit by logistic regression on v4 battle data with the new features (the v2 method). | The core; likely the largest |
| R3 (feature) | Search shape (C): do-nothing moves, own flinch odds, second-ply switches, re-measured after R2 (the leaf change may fix some). | Medium |
| R4 (feature) | Budget (A) on the final leaf: the cheapest settings with no supported loss against the reference, including the threshold team. | One ladder |
| R5 (feature) | Adopt: the new default under a new name, replay fixtures, README, B2 and the standing results re-run. Then the owner's follow-up: retune move and set choice. | Medium; long reruns |

## 6. Decisions for the owner

0. **The goal the player serves** (owner, reminded 2026-12-09): the optimizer's goal is the best four moves, held item and ability
   for each member of the input six; the level is the score that compares sets. So a player change matters through how it ranks sets:
   a uniformly weaker player shifts every set alike, while a bias against one kind of set (status, weather, heal) mis-ranks them.
   **Acceptance rule for v5, restated (owner, 2026-12-14)**: no R0 panel team loses more than **0.5 of a level** against the reference
   `expectimax2-v4?kPly2=2`, and the stall gap (check rate minus stall rate) narrows. A clear-rate change converts to levels by the
   team's points per level (the reference one level lower on every member, 2,000 paired gauntlets; feature 050). Why: a level or
   two on the same moveset is negligible, and 2,000 paired gauntlets detect changes far smaller than a level.
   *History*: the 2026-12-09 rule was "no supported loss on any panel team, and the gap between kinds of set that comes from the
   player (the stall gap, the weather team's budget loss) closed or narrowed"; it held v5 back on b2thr's -2.3 points (p 0.03).
1. **Name**: **decided 2026-12-09: `expectimax2-v5`**, the default after the retune; v4 stays registered and reproducible. (Was: the retuned player as a new name (for example `expectimax2-v5`) made the default, with v4 kept registered and
   reproducible as v1 and v2 are; or v4's options changed in place.)
2. **The reference**: **decided 2026-12-09: `expectimax2-v4?kPly2=2`.** (Was: what "better" is measured against: a heavier search of the same model (reference-first), v2, or both.)
3. **Leaf method**: **decided 2026-12-09: A first** (each effect's value hand-derived from the game rules in the leaf's HP
   unit, with only the number of future turns counted tuned by paired battles on the stall and heal teams); **C stays open** (a few
   group scales tuned) if the best A setting leaves the stall gap open. (Was: hand-derived terms per effect (each traceable to a game rule), a refit of the leaf weights on battle data (the v2
   method), or hand-derived terms with fitted weights.)
4. **Scope**: **R3 scoped 2026-12-14 (owner)**: the knockout replacement first (049), then do-nothing moves, own flinch odds and
   second-ply switches as later features. **Decided 2026-12-09: R1 (the move-hit record fix), then R2 (the leaf, method A) shipping with `kPly2: 2` as
   v5; the rest of C (do-nothing moves, own flinch odds, second-ply switches) after, measured against the new leaf; D's optional
   model gaps (side-effect statuses, secondary chances) deferred.** (Was: all of B to D, or B and A first (the evidence is strongest there) with C and D later.)
5. **Acceptance rule**: decided, see item 0. (Was: for example, "no supported loss on any panel team and a supported gain on at least one", or "the threshold
   team's deficit closed".)

## 7. R0 results (2026-12-09, 4:22 to 6:54 PM EST; this machine, 16 workers, no paid compute)

Scripts and evidence: `research/v5-retune/` (`build_panel.py`, `r0_baseline.py`, `decomposition.py`, `ply2.py`; `evidence/` holds
the report, the per-pair tables and the panel's team files; the per-side caches are in `runs/v5-r0/sides/`). Every comparison is
2,000 paired gauntlets (same seeds `v5-r0|<team>`), Shift, against decomp-ai, McNemar exact. Pairing control: v4 against itself
under its candidate name, 0 discordant pairs of 200. The move counters were checked to count (8,164 moves in that control).

**The panel** (eight teams, each validated): `b2thr` (the 045 B2 winner one level lower on every member; calibration: -1 level
0.80 on 500 runs, -2 levels 0.35, so -1 it is: 0.771 with v4 on 2,000), `b2` (045's B2 winner), `check` (045's check-team winner),
`stall` (043's Blissey stall team), `heal` (the check team with Roserade Leech Seed + Big Root, Blissey Sing + Dream Eater, Gardevoir
Wish), `rain` (B2 as a rain team, Rotom the setter; built from the role check's winner sets at the final levels), `ref` and `bench`
(018's; ref's Gardevoir knows Wish).

**Clear rates** (heavy = v4's model with v2's budget, `kRoot=8&kPly2=2&floor=0`; heavy4 = the same with `kPly2=4`):

| team | v4 | v2 | heavy | heavy4 | v4 vs heavy (only v4 / only heavy, p) |
|---|---|---|---|---|---|
| b2thr | 0.7710 | 0.7930 | 0.7985 | 0.8135 | 201 / 256, **0.012** |
| b2 | 0.9415 | 0.9505 | 0.9555 | 0.9540 | 49 / 77, **0.016** |
| check | 0.9265 | 0.9290 | 0.9250 | 0.9290 | 129 / 126, 0.90 |
| stall | 0.7170 | 0.5315 | 0.7335 | 0.7605 | 327 / 360, 0.22 (heavy4 vs heavy 0.015) |
| heal | 0.7985 | 0.6700 | 0.7960 | 0.7810 | 289 / 284, 0.87 |
| rain | 0.8430 | 0.8705 | 0.8735 | 0.8820 | 143 / 204, **0.0013** |
| ref | 0.9755 | 0.9725 | 0.9750 | 0.9825 | 42 / 41, 1.0 |
| bench | 0.9570 | 0.9465 | 0.9530 | 0.9595 | 77 / 69, 0.56 |

**Which budget cut costs** (each of v4's three cuts undone alone, on the three teams where v4 lost to heavy):

| team | `kRoot=8` | `kPly2=2` | `floor=0` | `kRoot=8&floor=0` |
|---|---|---|---|---|
| b2thr | 0.7860 (vs v4 p 0.066) | **0.8005 (vs v4 p 0.0033; vs heavy p 0.86)** | 0.7725 (p 0.88) | 0.7825 (p 0.20) |
| b2 | 0.9415 (p 1.0) | 0.9485 (p 0.25; vs heavy p 0.12) | 0.9405 (p 0.88) | 0.9470 (p 0.27) |
| rain | 0.8435 (p 1.0) | **0.8710 (vs v4 p 0.0021; vs heavy p 0.77)** | 0.8430 (p 1.0) | 0.8380 (p 0.53) |

**`kPly2=2` on the whole panel** (v4 with two second-ply AI samples instead of one; everything else v4's):

| team | kPly2=2 | v4 | vs v4 (only / only, p) | vs heavy p | speed vs v4 (gauntlets/s) |
|---|---|---|---|---|---|
| b2thr | 0.8005 | 0.7710 | 225 / 166, **0.0033** | 0.86 | 12.98 vs 14.77 |
| b2 | 0.9485 | 0.9415 | 70 / 56, 0.25 | 0.12 | 15.51 vs 18.42 |
| check | 0.9350 | 0.9265 | 117 / 100, 0.28 | 0.18 | 13.69 vs 16.05 |
| stall | 0.7335 | 0.7170 | 294 / 261, 0.17 | 1.0 | 13.14 vs 14.41 |
| heal | 0.8090 | 0.7985 | 250 / 229, 0.36 | 0.24 | 13.26 vs 13.97 |
| rain | 0.8710 | 0.8430 | 189 / 133, **0.0021** | 0.77 | 14.97 vs 15.56 |
| ref | 0.9825 | 0.9755 | 40 / 26, 0.11 | 0.058 | 14.56 vs 14.99 |
| bench | 0.9570 | 0.9570 | 54 / 54, 1.0 | 0.54 | 13.82 vs 14.16 |

`kPly2=4` alone (three teams): b2thr 0.8005 (same as `kPly2=2`), stall 0.7415 (vs v4 p 0.058), rain 0.8775; about 30% slower than v4.

**Decision counts** (2,000 gauntlets each; from the logs): v4 on the stall team: 309 Soft-Boileds that failed (at full HP), 137
Wishes that failed (a wish already pending), 27 failed Stealth Rocks; heavy 235 / 89; heavy4 172 / 106. v4 on the heal team: 49
failed Recovers, 23 failed Sings. v2 (no 040 to 042 model) on the stall team: 737 failed Leech Seeds.

### What R0 says

1. **The budget problem is one cut: the single second-ply AI sample.** Restoring two samples (`kPly2=2`) recovers the whole
   deficit to the heavy reference on every team (never below v4 on any of the eight; supported gains on the threshold team, +2.95
   points, and the rain team, +2.8), for 5 to 16% of v4's speed. `kRoot=8` and `floor=0` change nothing measurable; `kPly2=4`
   adds nothing supported over `kPly2=2`. The deficit was uneven: none on the check, stall, heal, ref and bench teams, 3 points on
   rain and at the threshold, so it biased comparisons between sets (a weather team looked worse than it plays).
2. **The status-move problem is not budget.** On the stall and heal teams v4, heavy and `kPly2=2` are level (p 0.17 to 1.0);
   the stall team still clears 0.72 to 0.76 against the attacking check team's 0.93. The failed-move counts (healing at full HP, a
   second Wish while one is pending, a second Stealth Rock) are the leaf and model problems of section 2 B and C, unchanged by more
   search. This is where a set ranking is most distorted, and it is R2's work.
3. **040 to 042's model is worth far more than any budget setting**: v2, without it, collapses on the stall (0.53) and heal (0.67)
   teams (p 1e-41 and 1e-19 against heavy).
5. **R1 result (046, 2026-12-10)**: the move-hit record is now cleared after every action (knob `hitClear`), measured on the
   panel against `kPly2=2`. Seven teams show no difference. The rain team loses 2.4 points (p 0.009); the B2 six switch 4 to 11%
   more. It is adopted for v5 on correctness (owner); R2 and R3 must win the loss back, and R2's runs watch voluntary switches on
   the B2 teams. Details: `specs/046-move-hit-clear/validation-log.md`.
6. **R2 result (047, 2026-12-10)**: the leaf rolls H end-of-turn steps forward (method A). The grid on stall, heal and rain chose
   H = 1, the only value with no supported loss. H = 4 gives stall 0.88 but heal -6.7, because the horizon is one-sided (residuals, no attacks), so status and stall lines are over-valued (a trace; the failed-move
   counts were not the cause). On the
   panel against the reference, H = 1 gives stall +3.8 (p 0.005), ref +0.75 (p 0.03), rain -1.5 (not supported) and b2thr -2.3
   (p 0.03), so v5 fails the rule. R2b (048, 2026-12-10), a two-sided horizon (both actives' best expected damage per horizon turn): every H lost on heal, rain
   and b2thr (b2thr -15 to -17 points). The extra deterministic exchange flattens the choice between moves. Method A's fallback rule
   raises method C. Details: `specs/048-two-sided-horizon/validation-log.md`. Details: `specs/047-leaf-horizon/validation-log.md`.
7. **R3a result (049, 2026-12-14)**: the owner chose R3 and scoped it (the knockout replacement first, then the original three
   parts). A diagnosis found two thirds of H = 1's b2thr loss in one position: Weavile's knockout of Lucian's Mr. Mime brings Gallade
   in, which the leaf never saw (koStop). The knob `matchW` scores each leaf after the predicted replacement plus a weighted damage
   race of the actives. Every weight lost 6.6 to 8.5 points on b2thr (p ≤ 1e-7), with stall +3 to +4 and rain +2.3 to +2.8 at
   w ≤ 0.5, and about 4 times slower. The static matchup broke a winning switch loop (Weavile and Rotom against Alakazam, each
   immune to the move aimed at the other). Details: `specs/049-ko-replacement/validation-log.md`.
8. **The rule in levels and v5 registered (050, 2026-12-15)**: points per level per team (the reference one level lower, 2,000
   paired gauntlets): b2thr 42.35 (R0's v4 calibration: 44.8), rain 30.80, b2 15.35, heal 14.95, check 9.35, bench 4.35, stall 4.00
   (one level up: Gardevoir's Hypnosis is not legal at 59), ref 0.85 (its interval includes 0, so ref's conversion is unstable).
   v5 = the reference + hitClear + H = 1 on 047's panel: worst team bench -0.057 of a level, b2thr -0.054, rain -0.049; stall
   +0.95 (approximate); stall gap 0.2015 to 0.1705: **passes**. Registered as `expectimax2-v5` (a named player; v4 stays the
   default until R5), seeded from `expectimax2-v4` so it equals the candidate (0 discordant, and equal to 047's cached sides).
   Restated history: 047's H = 4 (heal -0.45 of a level) and 049's matchW ≤ 0.5 (b2thr -0.16 to -0.20) would pass on the teams
   their grids measured; neither had run on the full panel then (052 ran both, item 10: H = 4 fails against v5 on heal, and
   matchW 0.1 and 0.25 pass). Details: `specs/050-v5-register/validation-log.md`.
9. **R3, do-nothing moves (051, 2026-12-16): failed.** Diagnosis (v5, 1,000 R0 gauntlets each of stall and heal): 4% and 2.4% of
   status moves fail, always as the search's top choice. Score breakdowns: Gardevoir's Wish loop against Lucian's Alakazam,
   Blissey's second Stealth Rock against Cynthia's Togekiss and Roserade's third Toxic Spikes against Bertha's Hippowdon all turn
   on the trainer's Full Restore (the last is good play: it waits to KO from outside Full Restore range). The owner chose to tune
   the leaf's Full Restore weight `wFR` (0.1). Grid against v5 (levels): 0.25 stall +0.65, heal -0.19, b2thr -0.12; 0.5 to 1.0
   collapse every team (at 1.0 clears fall to about 0.2). Panel at 0.25: passes against the reference (worst b2thr -0.17; stall
   gap 0.2015 to 0.145) but fails against v5 on ref (-0.82 of a level, 14 clears in 2,000 on its unstable step); b2 -0.10, rain
   -0.08, check +0.01, bench -0.07. No-progress turns per gauntlet rose on heal (4.64 to 7.22) and stayed on stall (4.50 to
   4.62). The key stays, no version changed. Details: `specs/051-do-nothing-loops/validation-log.md`.
10. **The revisit of H = 4 and matchW ≤ 0.5 (052, 2026-12-17): no code change.**
    - **Setup:** each setting ran on top of v5's options on all eight R0 teams, 2,000 paired gauntlets each, against v5 and
      against the reference. It must pass both. The ref team fails only on a supported loss (its interval's upper end below
      −0.5; clarify Q1).
    - **Controls:** the bases were reused (same code hash), and H = 4 equals 047's sides on stall, heal and rain.
    - **H = 4: FAIL** against v5 on heal (−0.552 [−0.722, −0.381]); stall +2.75 levels; the stall gap goes from 0.1705 to 0.047;
      the other teams are within −0.15. It passes against the reference (heal −0.482). No-progress turns fall on stall
      (4.50 to 3.31) and heal (4.64 to 2.62). It runs at about 0.87 times v5's speed.
    - **matchW 0.1: PASS.** The worst team is ref, −0.471 against v5 (not supported). Stall +0.33 levels, not supported. The gap
      goes from 0.1705 to 0.168.
    - **matchW 0.25: PASS.** The worst team is check, −0.385. Stall +0.10 levels. The gap goes from 0.1705 to 0.1305, mostly
      through check's loss.
    - **Both passing weights:** b2thr loses about 0.15 levels, with losses at Lucian 93 to 260 and to 219 (049's switch loop),
      and they run about 3.8 times slower.
    - **matchW 0.5: FAIL** (check −1.70, heal −0.65). Its gap "narrows" to 0.0135 only because check collapses: the gap part
      of the rule can be met by making check worse.
    - **Best by FR-006:** matchW 0.1. Nothing is registered (FR-008).
    - Details: `specs/052-revisit-h4-matchw/validation-log.md`.
11. **Fix H = 4's heal loss (053, 2026-12-18): the race-capped horizon passes.**
    - **Diagnosis** (read-only; heal's 2,000 R0 gauntlets replayed, equal to the cached sides): H = 4's extra losses are at
      Cynthia (net 165 gauntlets). It plays her slowly (battles 18.8 → 29.0 turns; Leech Seed 176 → 3,980, Recover and Toxic
      doubled, switches 2.5 times). Score breakdowns: a residual (seed, poison, healing) gets four horizon turns of credit in
      which nobody attacks, a direct hit gets none, though the foe would KO within about two turns (Roserade's Leech Seed over
      Grass Knot against Spiritomb; Milotic's Toxic over Ice Beam against Garchomp).
    - **Fix:** `hzCap=k`, the horizon runs min(H, max(1, floor(t) + k)) steps, t the expected turns to the first KO. No attack
      inside the horizon (not 048). Off by default; H = 4 without it is unchanged (log hashes; 24 sides rerun equal).
    - **Grid** (stall, heal against v5): k = 0 +1.34 / −0.22; k = 1 +0.09 / −0.74; k = 2 +2.30 / −0.60. Picked k = 0 (the only
      heal above −0.5). k = 1's dip matches 047's H = 2 loss.
    - **Panel (`...&horizon=4&hzCap=0`): PASS** against v5 (worst check −0.422; gap 0.1705 → 0.0775) and the reference (worst
      check −0.348). Check's supported loss is about two fifths of the gap's narrowing; bench −0.16 (supported); speed about
      0.6 times v5's. Nothing registered (FR-009).
    - Details: `specs/053-h4-heal-fix/validation-log.md`.
4. **Proposed next steps**: (a) `kPly2: 2` **ships with R2, not alone (owner, 2026-12-09)**: v5 first appears with the
   position-scoring work; (b) R1, the move-hit record fix; (c) R2, the leaf terms past the horizon, measured on the
   stall and heal teams first, with the failed-move counts as a diagnostic; **decided (owner, 2026-12-09): the reference for measuring
   R1 to R3 is `expectimax2-v4?kPly2=2`** (equal to heavy on all eight teams, faster).
