# Research: Drains and over-time heals in the battle player (041)

All read 2026-12-04. Decomp references are relative to `pokeplatinum/`:
- **SCR** = `res/battle/scripts`
- **BL** = `src/battle/battle_lib.c`
- **BS** = `src/battle/battle_script.c`
- **BCP** = `src/battle/battle_controller_player.c`

Engine references are relative to `pokemon-showdown/` (PS). The `gen4pt` mod changes only learnsets and formats data; gen5 to gen9
override none of these moves, Big Root or the drain code.

## R1. The game's rules, and the engine against them

| # | Rule | Game (decomp) | Engine (gen4) | Outcome |
|---|---|---|---|---|
| L1a | Leech Seed: accuracy 90; no effect on a Grass type; fails on a target already seeded (and against a substitute) | move data; `SCR/subscripts/subscript_leech_seed_start.s:5-11` | `data/moves.ts:10204, 10229-10231`; the volatile re-add fails | equal (message only) |
| L1b | Amount: maxHP/8, floor, minimum 1 (`BattleSystem_Divide`, BL:3599-3618), capped at the seeded Pokemon's current HP; the heal is the capped amount | `subscript_leech_seed_effect.s:7-13`; BS:1699-1705 | `data/moves.ts:10223-10225`; `sim/battle.ts:2117`; `sim/pokemon.ts:1596-1603` | equal |
| L1c | Recipient: whoever is in the seeder's position now. If that Pokemon has 0 HP, the whole step is skipped (the seeded Pokemon loses nothing) | BCP:1379-1383 | `data/moves.ts:10217-10221` (`getAtSlot`, skipped if fainted) | equal |
| L1d | Liquid Ooze on the seeded: the recipient loses the amount instead (after Big Root's boost) | `subscript_leech_seed_effect.s:14-23, 41-48` | `data/mods/gen4/abilities.ts:250-260`; Big Root's TryHeal runs first | equal |
| L1e | Magic Guard: on the seeded, the step is skipped; on the recipient, no Liquid Ooze loss | BCP:1381; `subscript_leech_seed_effect.s:42, 50-59` | `data/abilities.ts:2466-2472` | equal |
| L1f | The seed ends when the seeded Pokemon switches out (Baton Pass aside); it does not end when the seeder switches or faints | BL:2166, 2076 | volatile removed on switch; slot-based source | equal |
| L1g | A recipient at full HP: the seeded Pokemon still loses; the heal is capped | BS:1716-1717 | same | equal |
| L2a | Ingrain: maxHP/16, minimum 1, then Big Root; skipped at full HP | BCP:1311-1327; `subscript_ingrain_heal.s:11-17` | `data/mods/gen4/moves.ts:699-706`; `sim/battle.ts:2272-2273` | equal |
| L2b | The rooted Pokemon cannot switch voluntarily; Ingrain fails if already rooted | BL:3100, 3256, 5523; `effects/effect_script_0181.s` | `data/moves.ts:9627-9629` | equal |
| L2c | **The Shift prompt after a KO has no trap check**: `ChoosePokemonMenu` shows the party with no switch restriction, so a rooted Pokemon may be swapped there | `subscript_replace_fainted.s` (ShowParty, no trap check); BS:8216-8229 | the project's Shift offer, `sim/gauntlet.mjs:155-179`, has no trap check | equal |
| L2d | A rooted Pokemon is grounded: Levitate and the Flying type lose their Ground immunity | BL:3100-3103, 2534 | `sim/pokemon.ts:2150` | equal |
| L2e | Roar and Whirlwind against a rooted Pokemon: the game's check uses `EQU` on the move-effects mask, so Roar is blocked only when Ingrain is the only flag set | `subscript_force_target_to_switch_or_flee.s:7` | `data/moves.ts:9631` always blocks | **differs**. No League Pokemon knows Roar or Whirlwind (`data/generated/trainers.json`), and the player's side forcing a League switch never meets a rooted League Pokemon (none knows Ingrain). Ledger, accepted. |
| L3 | Aqua Ring: maxHP/16, minimum 1, then Big Root; skipped at full HP; fails if already active | BCP:1332-1349; `subscript_aqua_ring_heal.s:10-14`; `effect_script_0251.s` | `data/mods/gen4/moves.ts:36-44`; `data/moves.ts:466` | equal |
| L4 | Wish: fails if one is pending in the position; else 2 turns, counted down at the field step of each end of turn, so it lands at the end of the next turn. It heals maxHP/2 of **the Pokemon in the position when it lands** (the recipient); nothing if that Pokemon has 0 HP (the wish is used up). No Big Root | BS:6373-6386; BCP:1085-1101; `subscript_wish_heal.s` | `data/mods/gen4/moves.ts:1513-1528` (slot condition, duration 2, `target.baseMaxhp/2`) | equal |
| L5 | Dream Eater: fails unless the target is asleep (and against a substitute); heals floor(damage capped at the target's HP / 2), minimum 1, then Big Root; no Liquid Ooze in Gen 4 | `effect_script_0008.s:4-5`; `subscript_dream_eater.s:6-13`; BS:1701-1702 | `data/mods/gen4/moves.ts:375-380`; `sim/battle.ts:2167-2171`; `data/mods/gen4/abilities.ts:254` | equal |
| L6 | End-of-turn order. Field step: screens, Mist, Safeguard, Tailwind, Lucky Chant, **Wish**, weather (with Rain Dish, Ice Body, Dry Skin), Gravity. Then per Pokemon in speed order: **Ingrain, Aqua Ring**, ability (Speed Boost, Shed Skin), Leftovers / Black Sludge, **Leech Seed**, poison, toxic, burn, Nightmare, Curse, Bind, ..., Yawn | BCP:897-1283; BS:5588-5622 | gen4 residual orders: Wish 7, weather 8, then 10 with sub-orders Ingrain 1, Aqua Ring 2, ..., Leftovers 4, Leech Seed 5, status 6, ..., Yawn 19 | equal |
| L7 | Big Root: `hp * (100 + 30) / 100`, integer division, after the minimum 1, for Leech Seed, Ingrain, Aqua Ring and Dream Eater (and the draining attacks, 037). Not Wish | the four subscripts above | `data/mods/gen4/items.ts:10-18` (`Math.floor(x * 1.3)`, equal to `x * 130 / 100` for every integer HP) | equal |

**Conclusion**: nothing that can occur with an allowed team against the League differs. L2e is ledgered as accepted (FR-009). The two
claims that change the spec were checked in the decomp directly on 2026-12-04: L2c (`BtlCmd_ChoosePokemonMenu`, BS:8216-8229, and
`subscript_replace_fainted.s`: no trap check) and L4 (BCP:1085-1101: `Divide(battleMons[side].maxHP, 2)` at heal time).

## R2. What the player does today (the code map)

Line numbers are in `sim/policy/expectimax2.mjs` (EX), on `main` 4c394d3.

- **State**: `monFromReal` (EX:294-322) has no seed, root or ring field. `cloneMon` (EX:324) is a shallow copy; `cloneState`
  (EX:327-335) copies `sc`. `rootState` (EX:1539-1562). `signature` (EX:350-364) adds optional parts only when set (`,c`, `,n`,
  and `|w...` only when `wxDirty`, 040).
- **Status moves**: `statusMove` (EX:1041-1101). Leech Seed, Ingrain, Aqua Ring and Wish fall into the "unmodelled" return
  (EX:1075). The targeted gates (no target, Protect, immunity) are at EX:1076-1084; a failure sets `u.lastMoveOk = false`.
- **Damage**: `execMove` (EX:957-995) → `damageOutcomes` → `applyHit` (EX:1003-1039); the drain with Big Root is at EX:1018-1025.
  Dream Eater (`RECOVER_DAMAGE_SLEEP`) appears nowhere: it is plain damage. Sleep is `status === 'slp'` with the counter `slp`; the
  counter runs down in `doMove` (EX:899-904) before the move, so at `execMove` time `t.status` already reflects a target that woke
  earlier in the turn.
- **End of turn**: `endOfTurn` (EX:1103-1166): weather countdown → per active Pokemon: sand / hail chip → 040 abilities → Leftovers
  → Black Sludge → burn, poison, toxic → `afterHpLoss` → Yawn → per-turn clears; then the screens count down.
- **Switching**: `doSwitch` (EX:839-864) clears the outgoing Pokemon's volatiles. The player's own switch options:
  - the root (EX:1615-1617), gated on the live request's `trapped` flag, which already covers a live Ingrain;
  - `ply2Acts` (EX:1446-1452), no trap check: **the look-ahead gate goes here**;
  - the forced replacement (EX:1597-1598) and `replaceFainted` (EX:1479-1497): forced, no trap rule;
  - `scoreShift` (EX:1637-1652) and the gauntlet's `shiftOffer`: no trap check, as in the game (R1 L2c).
- **The AI's view**: `shadowBattle` (EX:446-497) copies the live volatiles of a non-fresh active Pokemon (EX:461) and the live
  `sideConditions` (EX:479-483); sides are `Object.create(real.sides[i])`, so `slotConditions` (Wish) are the live ones. The AI port
  reads `leechseed` (`sim/ai/adapter.mjs:493-496`), `ingrain` (511), `aquaring` (520), the slot's `wish` (315-316); the AI's
  `shouldSwitch` refuses on Ingrain (`sim/ai/switch.mjs:404-409`).
- **Knob**: `V4_OPTS` (EX:228); `sim/gauntlet.mjs` `CANDIDATE_KEYS` (58-76); the V4_OPTS pin in `sim/test/expectimax2.test.mjs:157`.

## R3. The check team

No League Pokemon uses any of the five moves, and the optimizer offers none, so the standing teams' play cannot change (spec story 3,
scenario 2). The model is measured on a constructed team, as 037 measured Big Root on a B4 variant.

**Decision**: B4 with Bronzong replaced by Gardevoir, built like 037's team (from the B4 team file, rebuilt through `realize` so the
sources and availability references are filled in):

| Member | Item | Moves (source) |
|---|---|---|
| Roserade 60 (B4) | Big Root | Leech Seed (Roselia Lv 16), Ingrain (Roselia Lv 34), Giga Drain (Roselia Lv 25), Sludge Bomb (TM36) |
| Gardevoir 60 (new) | Sitrus Berry | Wish (move relearner, Lv 17), Hypnosis (Lv 60), Dream Eater (TM85), Psychic (TM29) |
| Milotic 59 (B4) | Sitrus Berry | Aqua Ring (Lv 49), Hydro Pump, Ice Beam, Aqua Tail |
| Blissey 58, Gliscor 58, Lucario 59 (B4) | as B4 | as B4 |

- TM85 is a pre-Champion item ball (Valor Lakefront); Big Root has one copy (Route 214), used here once.
- The move relearner is a source the legality code accepts (Gliscor's Fire Fang and Ice Fang use it).
- Pre-evolution moves are allowed (owner, 2026-12-04). The team is a measurement fixture, not an offer.
- Three B4 attackers are unchanged and Milotic keeps three attacks, so the team should clear at a rate near B4's rather than stall.
- **Alternative** if the team does not validate: Bronzong keeps its slot with Hypnosis and Dream Eater, and Gardevoir carries Wish in
  Lucario's place.

## R4. Measurement

- **Check team**: 2,000 paired gauntlets under Shift on fresh seeds, `drainHeal=1` against `drainHeal=0`, with the pairing control
  (`--self`) and the per-trainer tally (040's `paired_policies.py`). The script is extended to count, per side, how often each of the
  five moves was used (from the battle logs), so the README can say whether the player uses them.
- **Standing teams**: the benchmark team, the reference team and today's B2 winner, 200 gauntlets each with full logs, knob on against
  off on the same seeds: the logs must be identical apart from `|t:|` (the new state is never set).
- **Speed**: from the paired runs; no gate.
- **Acceptance**: 040's scripts; the B2 winner, its levels, the snapshot and the identity evaluations are identical apart from the
  code-version fields.

## R5. Keeping knob-off decisions identical

With the knob off, no new state is read from the live battle or set in the search: Leech Seed, Ingrain, Aqua Ring and Wish stay
unmodelled, Dream Eater stays plain damage, the look-ahead's switch options are unchanged, and the shadow is not changed. With the
knob on, new signature content appears only when a seed, root, ring or wish is present, so a battle with none of them has the same
signatures as today (and the standing teams' identity check measures exactly that).
