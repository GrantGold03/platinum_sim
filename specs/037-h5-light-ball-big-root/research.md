# Research: H5, the last battle items

## R1 Light Ball

- **Game**: `battle_lib.c:6748`. When the attacker holds `HOLD_EFFECT_PIKA_SPATK_UP` and is `SPECIES_PIKACHU`, `movePower *= 2`. This
  happens in the stat-and-power step, before the damage formula, for any move class. The parameter is 0. The rule is not the later
  games' Attack and Special Attack doubling.
- **Player today**: `sim/damage.mjs:376` does the same (`u16(movePower * 2)`), so the battle player, greedy and the trainer-AI port
  already apply it.
- **Engine**: gen4's `lightball` drops the base game's `onModifyAtk` and `onModifySpA` and doubles `onBasePower` for `species.name ===
  'Pikachu'`, applied as a chain modifier on base power. **Expected equal.** Check: a Light Ball Pikachu's Thunderbolt and Return damage
  ranges in seeded engine battles match `calcDamage` with the item, and a non-Pikachu holder gets no change.
- **Decision (clarified)**: no knob and no player check. A Node test pins `calcDamage`'s doubling; the engine check is recorded.

## R2 Big Root

- **Game**: `HOLD_EFFECT_LEECH_BOOST`, parameter 30. The heal subscripts compute `hp = hp × (100 + 30) / 100` (integer, rounded down)
  after their own amount. The amounts are:
  - the draining attacks: half the damage dealt, via `DivideVarByValue`;
  - Dream Eater: half the damage dealt;
  - Leech Seed: the sapped HP, which is 1/8 of the target's maximum HP;
  - Ingrain and Aqua Ring: their per-turn heal.

  Liquid Ooze turns the boosted amount into damage. Heal Block stops the heal.
- **Engine**: gen4's `bigroot` handles `onTryHeal` for `drain`, `leechseed`, `ingrain` and `aquaring` with `Math.floor(damage * 1.3)`.
  The gen ≤ 4 drain amount is `max(1, floor(targetDamage × 1/2))` (`sim/battle.ts:2168`). Dream Eater drains through the same `drain`
  effect.
  - `floor(x × 1.3)` equals `floor(x × 130 / 100)` for every x from 1 to 2,000 (checked 2026-12-02, 0 mismatches; control x = 10 gives
    13 both ways).
  - **Expected equal** for the draining attacks.
  - Recorded rather than measured: Leech Seed, Ingrain and Aqua Ring (status moves the player does not model), and the substitute case
    (the engine's `Math.ceil` drain against a substitute is earlier behaviour, not Big Root's).
- **League**: no League Pokemon has Liquid Ooze, and no League move sets Heal Block. This was checked on `data/generated/trainers.json`
  for the five League trainers, with Garchomp found in Cynthia's party as the positive control. Both cases are therefore recorded as not
  occurring.
- **Player today**: `expectimax2.mjs:920`: `RECOVER_HALF_DAMAGE_DEALT` heals `max(1, floor(dmg/2))`, capped at maximum HP. No item
  effect. Dream Eater (`RECOVER_DAMAGE_SLEEP`) is not modelled as a heal; it is deferred to the status-move work (clarified).
- **Decision**: at `:920`, when the attacker's item has `HOLD_EFFECT_LEECH_BOOST` and `X.opts.bigRoot !== false`:
  `heal = floor(heal × (100 + param) / 100)`, with the param read through `itemParam`. The heal stays capped at maximum HP. This applies
  to both sides (no League trainer holds one). The item is static held-item data, so no signature or cache-key content is added. With
  the knob off, the line is unchanged.

## R3 Corrections

- **Decision**: 035's rule. A difference that can occur in League play is corrected in `sim/item_patches.mjs`, its ledger entry is
  corrected in `mechanics.py`, and the ledger is regenerated with `platsim divergences`. Otherwise the difference is accepted and its
  impact recorded. None is expected.

## R4 The offer rules

- **Decision**: after Black Sludge in `extra_item_candidates`:
  - Light Ball when `const_member == "SPECIES_PIKACHU"`, for any set (Pichu and Raichu get no effect in the game);
  - Big Root when the set contains any of `MOVE_ABSORB`, `MOVE_MEGA_DRAIN`, `MOVE_GIGA_DRAIN`, `MOVE_LEECH_LIFE`, `MOVE_DRAIN_PUNCH`,
    `MOVE_DREAM_EATER`, `MOVE_LEECH_SEED`, `MOVE_INGRAIN` or `MOVE_AQUA_RING` (clarified: every move the game boosts).

  Each item comes via `_item_for_effect`, which gives `light_ball` (unlimited) and `big_root` (1 copy; checked 2026-12-02). The single
  copy is enforced team-wide by `resources.py`'s copy rule, as for Choice Specs and Expert Belt.
- Extending the list breaks the whole-list pins of `test_h4_items.py`, `test_shell_bell.py`, `test_resist_berries.py`,
  `test_kings_rock.py`, `test_lum_berry.py`, `test_choice_items.py`, `test_metronome.py` and `test_battle_items.py`. Their strip lists
  gain the two items.

## R5 The player check

- **Decision**: one 2,000-pair check under Shift on fresh seeds (`037-br1`), with `bigRoot=0` as the reference arm, plus a pairing
  control (`ref`) and a conditions control. A second set (`037-br2`) runs if the first leans against the model at p < 0.2, and the result
  is pooled.
- **Team**: B4's team (`runs/bench-010/B4/result.json`, as in 036's `b4-sludge.json`), with Roserade on its best-ranked set containing
  Giga Drain from B4's result, holding `big_root`. The check team is recorded with its set. No B2 member has a draining move. B4's
  results list Giga Drain and Mega Drain for Roserade, and B5's list Drain Punch and Giga Drain.
- **Light Ball**: no check (clarified). The hand check builds one team with a Pikachu to show the offer, with a build time of at most
  10 s.
