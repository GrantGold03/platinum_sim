# Research: Entry hazards in the battle player (042)

All read 2026-12-05. Decomp references are relative to `pokeplatinum/`:
- **SCR** = `res/battle/scripts/subscripts`
- **HC** = `SCR/subscript_hazards_check.s`
- **PSN** = `SCR/subscript_poison.s`, **BPSN** = `SCR/subscript_badly_poison.s`
- **BL** = `src/battle/battle_lib.c`, **BS** = `src/battle/battle_script.c`, **BCP** = `src/battle/battle_controller_player.c`,
  **BC** = `src/battle/battle_controller.c`

Engine references are relative to `pokemon-showdown/`: **G4M** = `data/mods/gen4/moves.ts`, **G4A** = `data/mods/gen4/abilities.ts`,
**G4S** = `data/mods/gen4/scripts.ts`. `gen4pt` only inherits gen4. G4M overrides the hazards' entry code (`onSwitchIn: undefined`,
`onEntryHazard`), so the base `data/moves.ts` handlers do not run in gen4.

## R1. The game's rules, and the engine against them

| # | Rule | Game (decomp) | Engine (gen4) | Outcome |
|---|---|---|---|---|
| H1a | Stealth Rock fails only if it is already on the target side | `effects/effect_script_0266.s:5-13` | `data/moves.ts:17826` (re-add fails) | equal |
| H1b | Damage: the divisor from Rock's effectiveness (×4 → /2, ×2 → /4, ×1 → /8, ×0.5 → /16, ×0.25 → /32); `Divide(-maxHP, d)`: floor, minimum 1 (BL:3598-3618); HP stops at 0; no grounded check | BS:8302-8345 | G4M:1284-1288 `maxhp*2**typeMod/8`; floor and minimum 1 at `sim/pokemon.ts:1595-1601`, `sim/battle.ts:2122, 2132` | equal |
| H1c | Magic Guard skips the whole hazard check (all hazards) | HC:5 | `data/abilities.ts:2466-2472` stops the damage | equal for Stealth Rock |
| H1d | Every entry: voluntary switch, U-turn, Baton Pass, Roar / Whirlwind, faint replacement (Shift prompt included), Healing Wish, Lunar Dance | `SCR/subscript_switch_pokemon.s:43`, `subscript_show_party_list.s:22`, `subscript_force_target_to_switch_or_flee.s:31`, `subscript_replace_fainted.s:62`, `subscript_healing_wish.s:26`, `subscript_lunar_dance.s:26` | G4S:18-19 (every switch-in runs `EntryHazard`) | equal |
| H1e | No effect on a Pokemon with 0 HP | BS:8313-8314, 5434 | `sim/battle.ts:2109` | equal |
| H1f | A KO by a hazard plays at once; the replacement comes at the end of the turn (`ReplaceFainted` reruns), before the next turn | `subscript_switch_pokemon.s:44-48`; `subscript_replace_fainted.s:63-64`; BCP:1844-1849, 4070-4115 | faint, then a switch request at the turn's end | equal (engine side inferred; T004 tests it) |
| H2a | Toxic Spikes: up to 2 layers; the move fails at 2 | BS:7592-7605; `effects/effect_script_0249.s` | `data/moves.ts:19760-19767` | equal |
| H2b | 1 layer poisons; 2 layers badly poison with the counter at 0 (first tick 1/16) | HC:14-16; BPSN:69; BCP:1406-1415 | G4M:1453-1457; `data/conditions.ts:141-160` | equal |
| H2c | Grounded: Gravity or Iron Ball first; else Levitate, Flying or Magnet Rise skip Toxic Spikes (not Stealth Rock). Ingrain is not checked | HC:6-11 | `sim/pokemon.ts:2148-2159` also counts Ingrain (an entering Pokemon has it only through Baton Pass) | equal for the League |
| H2d | A grounded Poison type removes all layers on entry; an airborne one does not; **a Poison type with Magic Guard removes nothing** (HC:5) | BS:7638-7646; HC:8-11 | G4M:1447-1452: the removal comes before the Magic Guard check | **differs** for Magic Guard; not reachable (no League Magic Guard) |
| H2e | Steel, Poison, already statused, or a Substitute: no status, silently | PSN:29-38; BPSN:46-53 | G4M:1452; `trySetStatus` | equal |
| H2f | Safeguard on the entering side blocks it | PSN:41, 116-119; BPSN:55, 130-132 | `data/moves.ts:15587-15600` | equal; not reachable |
| H2g | Immunity, and Leaf Guard in sun (unless Cloud Nine / Air Lock); Mold Breaker does not bypass on this path | PSN:5-10; BPSN:5-10 | `data/abilities.ts:2097-2111`; G4A:235-243 (breakable) | equal for the League (no League Immunity or Leaf Guard); Mold Breaker part **differs**, not reachable |
| H2h | Natural Cure cures on switch-out (poison from Toxic Spikes included); Shed Skin as usual | `subscript_switch_pokemon.s:5-6`; BS:9139-9158 | G4A:286ff, 384ff | equal. Roserade removes the layers and is never poisoned by them |
| H2i | **Synchronize**: the poison from Toxic Spikes sets the synchronize flag. A voluntary switch or end-of-turn replacement clears it first (no effect). A Pokemon **dragged in by Roar / Whirlwind** is the defender, so its Synchronize gives the attacker (the player's Pokemon) plain poison | PSN:63-64; BPSN:83-84; BS:7640-7641; BL:4493-4533; BCP:3665-3670 | G4A:470-478 `if (effect.id === 'toxicspikes') return;` | **differs**. Reachable only if the player's team uses Roar or Whirlwind against Lucian's Espeon or Alakazam with layers set. No standing team carries either move, and the optimizer offers no status move except the self-boost setup variant (`src/platsim/optimizer/candidates.py:488, 973`). **Ledger, accepted; 043 and 044 must not offer Roar or Whirlwind without revisiting it** |
| H3a | Order within the check: Toxic Spikes, then Spikes, then Stealth Rock, fixed | HC:14, 65, 85 | in the order the hazards were laid (`sim/battle.ts:425-430, 793-794, 1223`) | **differs** in order only. HP and status are the same in every League case: a Pokemon the rocks KO is not poisoned in either order, and a grounded Poison type (Drapion, Roserade) removes the layers in both, since the engine's loop has no faint check (inferred; T004 tests rocks laid before layers). Ledger, accepted |
| H3b | Hazards before entry abilities; in the Shift double replacement all hazards (player's side, then foe's) come before any ability | `subscript_replace_fainted.s:33, 44, 58-62`; BCP:254-256, 3673, 3973 | G4S:18-37: per Pokemon, hazards then its own ability | hazards-before-own-ability equal; the cross-Pokemon order may differ (inferred). No League ability changes a hazard result. T004 tests it; a difference goes in the ledger |
| H4 | The bad-poison counter resets on switch-out | BC:1481-1482; BL:121-125 | `data/conditions.ts:151-153` | equal |
| H5 | Pressure on a failed Toxic Spikes: the PP is already taken | BS:7598-7599; BCP:3181-3184 | `sim/battle-actions.ts:466-481` | equal (inferred) |

**League facts** (`data/generated/trainers.json`, read 2026-12-05): no League Pokemon knows Stealth Rock, Spikes, Toxic Spikes, Rapid
Spin, Defog, Safeguard, Baton Pass, Roar or Whirlwind; Yanmega knows U-turn. Every trainer carries Full Restores. Rock weakness:
Yanmega and Vespiquen ×4; Houndoom, Flareon, Rapidash, Magmortar and Togekiss ×2; Whiscash, Hippowdon, Golem, Rhyperior, Bronzong,
Gallade and Garchomp ×0.5; Lucario ×0.25; the rest ×1. Airborne: Yanmega, Vespiquen, Gliscor, Bronzong, Togekiss. Steel: Scizor,
Bronzong, Lucario. Grounded Poison: Drapion, Roserade. No League Magic Guard, Immunity or Leaf Guard.

**Conclusion**: one difference is reachable in principle (H2i) but not by any team today; it is ledgered as accepted with the 043/044
condition. H2d, H2g (Mold Breaker) and H3a are ledgered as accepted; H3b is tested and ledgered if it differs.

## R2. What the player does today (the code map)

Line numbers are in `sim/policy/expectimax2.mjs` (EX) at 76650ca.

- **Foe entries in the look-ahead**:
  - `doSwitch` (EX:880-906): resets the outgoing Pokemon; the only entry effects are Intimidate (899-902) and 040's weather abilities
    (904-905). **The hazards go here**, for the side that holds them, before those abilities (H3b).
  - Voluntary foe switch: `aiDecide` (EX:1417-1470) → the AI's `shouldSwitch` / `pickSwitchSlot`; applied in `resolveTurn` at EX:1278
    on both plies.
  - Replacement after a faint: `replaceFainted` (EX:1581-1599), the ported AI's choice, called only from `valuePly2`. With v4's
    `koStop`, a turn-1 branch with a fainted active is valued at the leaf (EX:1633-1635), so a foe replacement inside the search
    occurs only at a forced root switch. Faints on turn 2 go to the leaf. **So most of the hazard's value comes from the leaf term
    (R4).**
  - Shift prompt: `scoreShift` (EX:1744-1759) calls `doSwitch` for both sides (ours first), so the hazard applies there through
    `doSwitch`.
  - U-turn: plain damage today (EX:191); unchanged. Yanmega's U-turn re-entry is therefore not predicted in the search; it happens in
    the engine.
- **Status moves**: `statusMove` (EX:1087-1153). Stealth Rock (`STEALTH_ROCK`, `RANGE_OPPONENT_SIDE`, accuracy 0, no Protect flag)
  and Toxic Spikes (`TOXIC_SPIKES`) reach the "unmodelled" return at EX:1127. The branch goes beside the screens and 041's block.
- **Poison**: no helper; the generic path (EX:1130-1148) sets the status, `tox = 0` for `tox`, then `lumCure`. `statusImmune`
  (EX:919-929) covers Immunity, Poison, Steel and Leaf Guard in sun, not grounding. The toxic counter: EX:313, 1146, 1248-1251, reset
  at 886. Synchronize and Natural Cure are not modelled (EX:199).
- **Leaf**: `leafValue` (EX:1503-1528): per unfainted foe (active or bench) `wAlive + hp/maxhp - statusPenalty` (psn 0.08, tox
  0.12); Full Restore on the active below 1/4; `wFR × remaining Full Restores`; boosts, recharge, screens. No term for Pokemon that
  have not entered, and no field says which have: Showdown's `pokemon.previouslySwitchedIn` (`sim/pokemon.ts:256`, incremented in
  `sim/battle-actions.ts:151`, leads included) is the live source.
- **Side state**: `rootState` EX:1645-1647 reads screens (and Wish under `dhOn`); `cloneState` EX:342 copies `sc` shallowly;
  `signature` EX:365-366 (Wish only when set); `shadowBattle` EX:507-511 copies the live `sideConditions` then overrides the screens.
- **The AI**: the port reads the hazard bits (`sim/ai/adapter.mjs:301-322`), but the game's AI script checks hazards only on the
  player's side (`pokeplatinum/src/battle/trainer_ai/script.s`), and `switch.mjs`, `items.mjs`, `choose.mjs` never read them. So
  hazards on the League's side change no AI decision; writing them into the shadow keeps the view consistent.
- **Damage key**: unaffected (hazards act through HP and status, which are already in the key).
- **Knob**: `V4_OPTS` EX:238; `sim/gauntlet.mjs` `CANDIDATE_KEYS` 58-77; the pin `sim/test/expectimax2.test.mjs:157`; header gaps EX:175,
  191.

## R3. Legality, the pre-evolution note and the check team

- **Learners** (all 188 available species, the legality code's own sources, 2026-12-05):
  - **Stealth Rock**: TM76 only, a gym gift with **one copy**, so one member at most. Learners include Clefable, Blissey, Gliscor,
    Mamoswine, Probopass, the three starters' lines, Bibarel, Rampardos, Bastiodon, Bronzong, Garchomp, Hippowdon, Steelix, Rhyperior,
    Golem, Sudowoodo, Uxie, Mesprit, Azelf.
  - **Toxic Spikes**: Tentacool / Tentacruel (Lv 15), Roselia (Lv 28) → Roserade (pre-evolution), Skorupi (Lv 28) → Drapion
    (pre-evolution); the move relearner for each.
- **Pre-evolution moves**: `src/platsim/legality/movesources.py:797-890` emits `pre_evo_level_up` with detail
  `Pre-evolution level-up (Roselia Lv 28)` (826); `stage_max` lets an item evolution (Roserade's Shiny Stone) wait up to the member's
  level. The report prints the detail as it is (`src/platsim/report/csv_report.py:50-75` `move_source`). **No report says that the
  evolution must be delayed.** Decision: the report adds the note at render time, when the pre-evolution learns the move at a level
  above the one at which it would evolve by level, or when the evolution is by item or another player-timed method: "keep it as
  Roselia until Lv 28, then evolve". Rendering only, so stored results, the snapshot and the identity evaluations are unchanged
  (FR-011). Scope: what the check team needs and the same rule for every report (a correct note for existing teams is a fix, not a
  change of results).
- **Check team**: 041's check team with Blissey's Water Pulse replaced by Stealth Rock (TM76) and Roserade's Ingrain by Toxic Spikes
  (Roselia Lv 28). Already validated by `realize` and the independent validator on 2026-12-05 ("violations: none"). Built by a copy
  of 041's `build_check_team.py`. The 041 moves stay; 041's model is on in both arms (it is the v4 default), so they do not confound
  the comparison.

## R4. The value of entries still to come (clarify, owner 2026-12-05)

At the leaf, with the knob on, for each unfainted League Pokemon that has **not entered** this battle:
- rocks set: subtract its rock damage (H1b) from its HP fraction; if that damage would KO it, it also loses its alive term;
- layers set, and no grounded Poison type that has not entered (and so would remove them) remains: if it is grounded, not Poison or
  Steel, has no status and no immunity, add the poison (one layer) or bad poison (two) status penalty that the leaf already uses.

No weight; the retune may add one (owner's note). Re-entries (U-turn, AI switches) and Full Restore are not counted ahead. A Pokemon
that entered inside the look-ahead is marked entered by `doSwitch`, so it is not charged twice.

## R5. Keeping knob-off decisions identical

With the knob off, nothing new is read or set: no hazard state, no entered flag, the status moves stay unmodelled, the leaf and the
shadow are unchanged. With the knob on, the signature gains content only on a side that holds a hazard (and the entered flags only
then), so a battle without hazards has today's signatures and leaf values: the standing teams' identity check measures exactly that.

## R6. Measurement

As 041: the check team, 2,000 paired gauntlets under Shift on fresh seeds (`hazards=1` against `hazards=0`), the pairing control,
the per-trainer tally, move-use counts for Stealth Rock and Toxic Spikes (and "failed"), the speed; a second pooled set if the first
leans against the model at p < 0.2. The standing teams' identity (knob on against off, every battle log, in both orders, with speed).
Acceptance on both codes with 041's scripts.
