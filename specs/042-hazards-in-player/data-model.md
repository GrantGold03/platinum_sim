# Data model: Entry hazards in the battle player (042)

All new state exists only with the knob on (`hazards === true`).

## Side state (`S.sides[i].sc`)

| Field | Values | Read at the root from | Set in the search by | Signature |
|---|---|---|---|---|
| `rocks` | `true` or absent | `side.sideConditions.stealthrock` | Stealth Rock (fails if set) | `,R` when set |
| `tspikes` | 0 (absent), 1, 2 | `side.sideConditions.toxicspikes.layers` | Toxic Spikes (fails at 2); cleared by a grounded Poison type entering | `,T<n>` when non-zero |

`cloneState` copies `sc` shallowly (scalars only), as today.

## Pokemon state

| Field | Values | Read at the root from | Set in the search by | Signature |
|---|---|---|---|---|
| `entered` | `true` or absent | `pokemon.previouslySwitchedIn > 0` | `doSwitch` on the incoming Pokemon | `,E` per Pokemon, only on a side that holds a hazard |

The entered flags enter the signature only for the side that holds a hazard (they change the leaf only then), so a battle without
hazards keeps today's signatures.

## Entry (in `doSwitch`, for the incoming Pokemon `m` on side `s`, if `m.hp > 0`)

1. Magic Guard: skip all hazards.
2. Toxic Spikes, if `tspikes > 0` and `m` is grounded (not Flying, not Levitate): a Poison type clears `tspikes`; otherwise, unless
   Steel, already statused, Immunity, or Leaf Guard in sun: `psn` (1 layer) or `tox` with `tox = 0` (2 layers); then `lumCure`.
3. Stealth Rock, if `rocks`: `d = max(1, floor(maxhp / divisor))` with the divisor from Rock's effectiveness (2, 4, 8, 16, 32);
   `hp = max(0, hp - d)`; `afterHpLoss`.
4. `m.entered = true`; then the existing entry abilities (Intimidate, 040's weather) if `m.hp > 0`.

## Leaf (R4)

For each unfainted foe with `!entered`, on a side with a hazard: the rock damage comes off its HP fraction (a KO also removes its alive
term); the layers add the poison penalty if it would be poisoned and no unentered grounded Poison type remains on that side.
