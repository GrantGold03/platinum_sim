# Data model: Drains and over-time heals (041)

All new state is read and written only with the knob `drainHeal` on (research R5).

## Per active Pokemon (predicted state, `cloneMon` copies the scalars)

| Field | Values | Set by | Cleared by | Read from the live battle (`monFromReal`) |
|---|---|---|---|---|
| `seeded` | boolean | Leech Seed hitting (not Grass, not already seeded; accuracy 90) | the Pokemon switching out (`doSwitch`) or fainting | `volatiles.leechseed` |
| `rooted` | boolean | Ingrain (fails if already rooted) | switching out (only possible at the Shift prompt or by fainting) | `volatiles.ingrain` |
| `ring` | boolean | Aqua Ring (fails if already active) | switching out | `volatiles.aquaring` |

The seed's recipient is always the active Pokemon on the other side (singles): no position field is needed.

## Per side (predicted state)

| Field | Values | Set by | Counted down | Read from the live battle |
|---|---|---|---|---|
| `wish` | 0, 1 or 2 (turns left) | Wish (fails if non-zero) | at the field step of each end of turn; at 0 it heals the side's active Pokemon maxHP/2 if its HP is above 0 | `slotConditions[0].wish.duration` |

## Signature

Appended per Pokemon only when set: `,L` (seeded), `,I` (rooted), `,A` (ring); per side `|W<n>` only when `wish > 0`. A state with
none of them has today's signature.

## The AI's view (`shadowBattle`)

When the predicted value differs from the live one, the shadow Pokemon's volatiles gain or lose `leechseed` (with the source slot of
the other side), `ingrain` and `aquaring`, and the shadow side's `slotConditions[0]` gains or loses `wish` with its duration. The
adapter already reads all four (research R2).

## Rules (research R1)

- Leech Seed: amount = max(1, floor(maxHP/8)), capped at the seeded Pokemon's HP; skipped if the seeded has Magic Guard or the
  recipient has 0 HP; heal = amount, × 130/100 floored with Big Root, capped at max HP; Liquid Ooze on the seeded: the recipient
  loses the boosted amount instead, unless it has Magic Guard.
- Ingrain, Aqua Ring: max(1, floor(maxHP/16)), then Big Root; skipped at full HP.
- Wish: floor(maxHP/2) of the recipient, minimum 1; no Big Root.
- Dream Eater: fails unless the target's status is sleep when it executes; heal = max(1, floor(capped damage / 2)), then Big Root.
- Order at the end of turn: Wish, weather (040), then per Pokemon: Ingrain, Aqua Ring, Leftovers / Black Sludge, Leech Seed,
  poison / toxic / burn, Yawn.
- A rooted Pokemon has no voluntary switch in the look-ahead (`ply2Acts`); the root already reads the live `trapped` flag; Shift is
  unaffected.
