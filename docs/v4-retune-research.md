# The v4 retune: what it entails (research, 2026-12-09)

Read-only research before any `/speckit-specify`. Sources: FUTURE-FEATURES (every "For the v4 retune" note, the priority list's
item 5, section 7's 018 entry), `sim/policy/expectimax2.mjs` (header, `V4_OPTS`, `PARAMS`, `leafValue`, `statusPenalty`,
`valuePly2`), `sim/gauntlet.mjs` (`CANDIDATE_KEYS`), the 018, 030, 041, 043, 044a and 045 validation logs. Nothing was run.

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
  player keeps a weakened foe in rather than bringing in the next.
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
  flinchAtk, crn, and every model knob). Leaf changes need new keys (a code change in `sim/`).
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

1. **Name**: the retuned player as a new name (for example `expectimax2-v5`) made the default, with v4 kept registered and
   reproducible as v1 and v2 are; or v4's options changed in place (breaks every recorded v4 result and checkpoint).
2. **The reference**: what "better" is measured against: a heavier search of the same model (reference-first), v2, or both.
3. **Leaf method**: hand-derived terms per effect (each traceable to a game rule), a refit of the leaf weights on battle data (the v2
   method), or hand-derived terms with fitted weights.
4. **Scope**: all of B to D, or B and A first (the evidence is strongest there) with C and D later.
5. **Acceptance rule**: for example, "no supported loss on any panel team and a supported gain on at least one", or "the threshold
   team's deficit closed".
