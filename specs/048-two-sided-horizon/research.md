# Research: 048

## R1. The attack step

**Decision**:

```
step(S): for the pair (a = player active, o = foe active), both alive:
  first = speedInfo(X, S0).pFirst >= 0.5 ? a : o     (S0: the leaf state before the roll-forward; once per leaf)
  hit(first -> other); if other.hp > 0: hit(other -> first)
  endOfTurn(X, S)
hit(u -> t): best = max over u's usable moves of expDmg(u, t, rec); t.hp -= best
expDmg: d = damageOutcomes(X, S, u, t, rec); null -> 0
        mean = sum(p * dmg) (outcomes already capped at t.hp), times hitChance(X, S, u, t, rec)
        x 1/2 if eff(rec) in CHARGE_EFFECTS (not the sun skip in sun) or eff(rec) === 'RECHARGE_AFTER'
        0 if eff(rec) === 'HALVE_DEFENSE' (Explosion / Self-Destruct: the user faints, expectimax2.mjs:1101)
        floor at the end
usable: pp > 0; only the Choice-locked slot if choiceSlot >= 0; Struggle when nothing has PP (expDmg of struggle)
```

**Rationale**: every number comes from the model's existing code: damage and its rolls, crit, berries and multi-hit
(`damageOutcomes`); accuracy (`hitChance`); speed and Quick Claw (`speedInfo`). The half for two-turn moves is the game's two
turns per hit (the charge turn in `doMove`, :1046; the recharge turn at :1141).

**Alternatives**:
- The AI's predicted move for the foe: rejected by clarify Q1.
- KO probability instead of the mean: it would branch, so the leaf would no longer be deterministic.

## R2. Speed order once per leaf

HP is the only thing the roll-forward changes that speed could depend on. Reading `speedInfo` (2026-12-10), the order depends on
the stats, boosts, paralysis, items and Quick Claw, not on HP. One exception is not modelled inside the roll-forward: a pinch
berry (Salac) that would trigger at low HP. This is a reading, not tested. So the order from the leaf state holds for all H steps. Calling `speedInfo` per step would cost a view
per step.

## R3. Knob

`horizonAttack`: candidate key `0`/`1`, as `hitClear`. `X.opts.horizonAttack === true` is required. Inside the 047 block only, so H = 0
is unaffected.

## R4. Tests

1. Knob off equals 047's leaf at H = 1, 2, 4.
2. Knob on, H = 1, healthy pair: the leaf equals a hand-applied step. The hand step uses the same helpers through `_internal`: the
   expected damages from an independent loop over moves in the test, then the order, then `endOfTurn`.
3. A low foe with a faster player: the foe is knocked out and deals nothing. A low player with a faster foe: the reverse.
4. A Pokemon with only status moves deals 0.
5. Choice lock: only the locked move counts.
6. Two-turn moves (Solar Beam out of sun; Hyper Beam) count half. Explosion counts 0.
7. Direction: on the heal case of 047 (a Toxic-ed foe), the knob-on leaf at H = 4 is lower for the player than the knob-off leaf when
   the foe out-damages the residuals.
8. The input state is not modified; the result is deterministic. The knob is absent in V1, V2 and V4.

## R5. Measurement

As in 047, with:
- `GRID_TEAMS = stall, heal, rain, b2thr`; `PICK = stall, heal`;
- candidate `BASE&horizon=H&horizonAttack=1`;
- the move mix from the side caches' counts: `attacks`, `status_moves`, and `moves` (Toxic, Leech Seed, Recover).
