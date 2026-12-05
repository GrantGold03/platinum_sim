"""Hand-written mechanics divergences for the ledger (T053; research R5, R6; validation-log.md).

Data divergences are computed by compare.py; the damage-formula divergences come from
sim/test/damage_divergences.json (T037). Everything here is a behaviour difference between the
cartridge and Showdown that a data diff cannot see. Each entry cites the decomp and Showdown
source by path:line at the pinned commits (src/platsim/pins.py); the lines were opened and checked
when the entry was written.

Resolutions:
  corrected - the game layer (sim/*.mjs) makes the battle follow the decomp; `test_id` proves it.
  accepted  - the difference remains; `impact` says what it changes. Entries that are waiting for
              a task say so in `impact` (flip them to corrected when that task lands).
"""

from __future__ import annotations

_ENTRIES: list[dict] = [
    {
        "id": "mech-resist-berry-order",
        "area": "mechanics",
        "description": (
            "Resist berries (Occa ... Chilan). Game: a battle subscript halves the final HP change "
            "(DivideVarByValue, rounded toward zero, min 1) when HP is updated, after the Focus Sash/"
            "Endure clamp; Counter, Mirror Coat and Shell Bell use the full damage; no trigger on "
            "substitute hits. Showdown: halves inside the damage calculation (onSourceModifyDamage, "
            "chainModify(0.5)), so Counter/Mirror Coat see the halved damage and the order relative "
            "to Focus Sash differs."),
        "decomp_ref": (
            "pokeplatinum/res/battle/scripts/subscripts/subscript_type_resist_berry.s:21-22 "
            "(Chilan id 35 / super-effective gate), :111 (DivideVarByValue BTLVAR_HP_CALC_TEMP, 2); "
            "called from pokeplatinum/res/battle/scripts/subscripts/subscript_update_hp.s:10"),
        "showdown_ref": "pokemon-showdown/data/items.ts:4347-4366 (occaberry onSourceModifyDamage; the other resist berries follow the same pattern)",
        "resolution": "accepted",
        "impact": (
            "Rare: differs only when a resist-berry holder is hit by a super-effective move and "
            "then uses Counter/Mirror Coat, holds a Focus Sash-like clamp, or rounding of the halved "
            "value differs by 1 HP. Resist berries stay allowed (validation-log 2026-10-07)."),
        "test_id": "UNTESTED: no battle test exercises the ordering yet",
    },
    {
        "id": "mech-full-restore-pseudo-move",
        "area": "ai",
        "description": (
            "Opponent Full Restore uses the project pseudo-move `trainerfullrestore`, because Showdown "
            "has no bag items. sim/ai/patches.mjs heals in Showdown's beforeTurnCallback and removes its "
            "own move action, so it never runs as a move: Taunt, Encore, sleep/freeze/paralysis, "
            "confusion, attraction, Truant and Pressure cannot affect it, lastMove is untouched, Sucker "
            "Punch fails against it and Heal Block does not stop it, as in the game. Remaining "
            "differences: Choice lock (no League mon holds a Choice item), an encored item user facing "
            "Sucker Punch, a player Transform on the same turn copying the extra slot, and message order."),
        "decomp_ref": (
            "pokeplatinum/src/battle/trainer_ai/trainer_ai.c:4056 (TrainerAI_ShouldUseItem); "
            "pokeplatinum/src/battle/battle_script.c:7385-7400 (Sucker Punch vs non-attack)"),
        "showdown_ref": "pokemon-showdown/data/mods/gen4/moves.ts:1411-1418 (taunt onDisableMove: every Status move)",
        "resolution": "corrected",
        "impact": (
            "Corrected by sim/ai/patches.mjs + sim/ai/items.mjs (T047). The remaining edge cases listed "
            "above do not arise with League parties, apart from the encored-Sucker-Punch case, which is "
            "a single-turn ordering difference."),
        "test_id": "sim/test/ai_items.test.mjs; sim/test/ai_golden.test.mjs (Taunt + Full Restore)",
    },
    {
        "id": "exp-gain-and-participation",
        "area": "exp",
        "description": (
            "Showdown has no experience. The game layer tracks participation the game's way and "
            "computes exp per BtlCmd_CalcExpGain / BattleScript_GetExpTask (trainer x1.5, Lucky Egg "
            "x1.5, Exp. Share split, traded x1.5/x1.7; a Build whose source is an NPC trade is traded, "
            "language from the trade's FixedMon vs GAME_LANGUAGE). Ordering: the game only flags the "
            "payout when the enemy faints and pays at MOVE_END, after the attacker's recoil, the faint "
            "loop and Life Orb (and, at end of turn, before each field/mon-condition step), so an "
            "attacker KO'd by its own recoil/Life Orb gets nothing. Showdown fires the enemy's Faint "
            "before the recoil; sim/exp.mjs therefore queues the award and pays it when the Showdown "
            "action returns, or after each residual handler (T072 fix; before it, such an attacker was "
            "paid). Remaining approximation: side-condition residuals (Future Sight, Perish Song) are "
            "paid per Showdown handler instead of at TurnEnd."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_script.c:2187 (BtlCmd_CalcExpGain), :9685 "
            "(BattleScript_GetExpTask), :9757-9765 (not-OT boost), :1800 (faint sets SYSCTL_PAYOUT_EXP); "
            "pokeplatinum/src/battle/battle_controller_player.c:3486-3494 (recoil in AFTER_MOVE_MESSAGE), "
            ":3820-3826 (LOOP_FAINTED), :3968 (MOVE_END AnyExpPayout), :940-941/:1295-1296/:1846 (end-of-turn "
            "payouts), :4715-4775 (Life Orb); pokeplatinum/src/battle/battle_lib.c:1456-1479 (exp mask), "
            ":6286 (BattleSystem_PokemonIsOT); pokeplatinum/src/overlay006/npc_trade.c:117-149 "
            "(NPCTrade_CreateMon: OT and language from res/npc_trades/*.json)"),
        "showdown_ref": (
            "pokemon-showdown/sim/battle.ts:2539 (faintMessages: no exp is awarded on faint); "
            "pokemon-showdown/sim/battle-actions.ts:969-975 (faintMessages before applyRecoilDamage)"),
        "resolution": "corrected",
        "impact": (
            "Corrected by sim/exp.mjs (T036; payout ordering T072 follow-up) and sim/team.mjs (traded from "
            "source). Ordering fix on the reference team, 200 T072 runs: mean final average level 60.2925; "
            "worker and the independent Python check (tests/integration/test_final_levels.py) agree 200/200. "
            "Game ordering read from the decomp, not checked on cartridge (UNVERIFIED)."),
        "test_id": (
            "sim/test/exp.test.mjs (cases 1-21; 16 NPC-trade source, 17-20 recoil/Life Orb KO, 21 residual "
            "payout); tests/integration/test_final_levels.py"),
    },
    {
        "id": "exp-level-up-mid-battle",
        "area": "exp",
        "description": (
            "Level-ups happen mid-battle at the KO in the game (stats recomputed with "
            "Pokemon_CalcStats, current HP raised by the max-HP gain). Showdown has no level-up; the "
            "game layer sets the level and stats on the live Showdown Pokemon."),
        "decomp_ref": "pokeplatinum/src/pokemon.c:564 (Pokemon_CalcStats); pokeplatinum/src/battle/battle_script.c:9685 (BattleScript_GetExpTask)",
        "showdown_ref": "pokemon-showdown/sim/pokemon.ts:1398 (setSpecies: stats from the set's level; nothing in Showdown raises a level)",
        "resolution": "corrected",
        "impact": (
            "Corrected by sim/exp.mjs (T009 spike, T036). Exp timing follows the game's payout points "
            "(MOVE_END / end-of-turn steps), not Showdown's Faint event: see exp-gain-and-participation. "
            "UNVERIFIED on cartridge."),
        "test_id": "sim/test/exp.test.mjs (case 13: KO -> mid-battle level-up, HP raised)",
    },
    {
        "id": "exp-auto-learn-spec-conflict",
        "area": "exp",
        "description": (
            "On level-up the game learns a level-up move automatically, with no prompt, when the "
            "Pokemon has fewer than 4 moves (Pokemon_LevelUpMove default branch; BoxPokemon_AddMove "
            "fills the first empty slot with base PP). Showdown never changes move slots after "
            "construction. The game layer follows the game (user decision 2026-10-07): sim/exp.mjs adds "
            "the move to the live Pokemon and party state; with 4 moves the prompt is declined."),
        "decomp_ref": "pokeplatinum/src/battle/battle_script.c:10021-10035; pokeplatinum/src/pokemon.c:3852-3871",
        "showdown_ref": "pokemon-showdown/sim/pokemon.ts:354 (move slots built once from set.moves)",
        "resolution": "corrected",
        "impact": "Corrected by sim/exp.mjs (learned_moves / declined_moves in exp events); moves carry across battles.",
        "test_id": "sim/test/exp.test.mjs (case 13, case 13b)",
    },
    {
        "id": "mech-pp-ups",
        "area": "mechanics",
        "description": (
            "Showdown gives every move 3 PP Ups at construction. The game sets trainer mons' max PP "
            "with ppUps 0 (Pokemon_Init zeroes the data); the spec (FR-008) gives the player no PP "
            "Ups either."),
        "decomp_ref": "pokeplatinum/src/pokemon.c:3925 (BoxPokemon_SetMoveSlot), :292-294 (Pokemon_Init zeroes the mon)",
        "showdown_ref": "pokemon-showdown/sim/pokemon.ts:361 (ppUps = 3)",
        "resolution": "corrected",
        "impact": "Corrected by sim/team.mjs: every slot of both sides is reset to decomp base PP.",
        "test_id": "sim/test/team.test.mjs (Dark Pulse has base PP 15 ... (no PP Ups))",
    },
    {
        "id": "mech-stats-overwrite",
        "area": "mechanics",
        "description": (
            "Battle stats: Showdown computes them with its own formula (spreadModify/statModify). "
            "The game layer overwrites both sides' stats with the decomp formula after construction "
            "so no formula or base-stat difference can leak in."),
        "decomp_ref": "pokeplatinum/src/pokemon.c:564 (Pokemon_CalcStats)",
        "showdown_ref": "pokemon-showdown/sim/battle.ts:2350-2358 (spreadModify, statModify)",
        "resolution": "corrected",
        "impact": "Corrected by sim/team.mjs; the test also shows Showdown's own numbers already agree for every League mon.",
        "test_id": "sim/test/team.test.mjs (player builds / every League opponent: Showdown stats == Python calc_stats)",
    },
    {
        "id": "ai-trainer-ai",
        "area": "ai",
        "description": (
            "Showdown has no in-game trainer AI. The project runs the decomp's AI scripts in an "
            "interpreter (research R6): move choice (TrainerAI_Init/EvalMoves/MainSingles), switch "
            "and item choice in TrainerAI_PickCommand order."),
        "decomp_ref": (
            "pokeplatinum/src/battle/trainer_ai/trainer_ai.c:211 (TrainerAI_Init), :286 "
            "(TrainerAI_MainSingles), :3894 (ShouldSwitch), :3989 (PickCommand), :4056 (ShouldUseItem)"),
        "showdown_ref": "pokemon-showdown/sim/side.ts:1291-1292,1360 ('default' choice -> autoChoose)",
        "resolution": "corrected",
        "impact": (
            "Corrected by the `decomp-ai` opponent policy (T045-T048), now the default. Remaining "
            "UNVERIFIED reconstructions from Showdown's log: the AI's knowledge of the player's "
            "ability and item, the move that last hit it, and last-move success; Gyro Ball speed values "
            "are recomputed per decision. No cartridge comparison has been made. Showdown-mismatch "
            "counters (invalidChoice, trappedSwitch, lockMismatch) are reported per run."),
        "test_id": "sim/test/ai_choose/ai_switch/ai_items/ai_golden/ai_gauntlet.test.mjs",
    },
    {
        "id": "mech-pickup-honey-gather-after-battle",
        "area": "mechanics",
        "description": (
            "Pickup and Honey Gather can give the holder an item after a won battle, trainer battles "
            "included (BtlCmd_GenerateEndOfBattleItem). The gauntlet does not model end-of-battle item "
            "generation, so these abilities have no effect in simulation."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_script.c:7797, :7825 (BtlCmd_GenerateEndOfBattleItem); "
            "pokeplatinum/res/battle/scripts/subscripts/subscript_battle_won.s:72"),
        "showdown_ref": "pokemon-showdown/data/mods/gen4/abilities.ts:319 (pickup), pokemon-showdown/data/abilities.ts:1869 (honeygather): no end-of-battle item",
        "resolution": "accepted",
        "impact": (
            "Only an item gained between League rooms; it never changes a battle in progress. The "
            "ability screen will see a tie for these and keep slot 1 (FR-008c)."),
        "test_id": "tests/unit/test_abilities.py (Pickup/Honey Gather classified has-effect)",
    },
    {
        "id": "mech-rng",
        "area": "mechanics",
        "description": (
            "The cartridge's battle RNG is a 32-bit LCG (BattleSystem_RandNext); Showdown uses a "
            "seeded ChaCha20 (sodium) PRNG, and draws random numbers in a different order and "
            "count. Individual battles cannot be reproduced from a cartridge seed."),
        "decomp_ref": "pokeplatinum/src/battle/battle_system.c:1308-1311 (BattleSystem_RandNext, LCRNG)",
        "showdown_ref": "pokemon-showdown/sim/prng.ts:176 (SodiumRNG); :59 (sodium seeds)",
        "resolution": "accepted",
        "impact": (
            "None on the estimates: results are win-rate distributions over seeded runs "
            "(Constitution IV), reproducible from the project seed, not from the cartridge."),
        "test_id": "sim/test/seeds.test.mjs (seed derivation is deterministic)",
    },
    {
        "id": "mech-shift-prompt",
        "area": "mechanics",
        "description": (
            "Shift battle style (the game's default). After a turn in which the trainer's active "
            "fainted and the player's did not, in a single non-link, non-Frontier battle with a usable "
            "replacement on the player's side, the game names the trainer's next Pokemon (chosen by "
            "the trainer AI before the prompt, against the player's current active) and offers the "
            "player a free switch before it enters; the switch is a normal switch with no move used "
            "before the next command selection. Showdown only asks the side whose Pokemon fainted "
            "(Set style)."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_controller_player.c:4144-4160 (the gate; default Shift at "
            "src/game_options.c:31); pokeplatinum/res/battle/scripts/subscripts/subscript_replace_fainted.s:29-38 "
            "(the AI picks, then the prompt)"),
        "showdown_ref": "pokemon-showdown/sim/battle.ts:1427-1436 (switch requests only for Pokemon with switchFlag)",
        "resolution": "corrected",
        "impact": (
            "Under battle_style=shift the game layer (sim/gauntlet.mjs) offers the free switch at the "
            "game's gate and applies it through Showdown's switch flag and instant-switch path; "
            "battle_style=set keeps Showdown's behaviour by choice (feature 023)."),
        "test_id": "sim/test/shift.test.mjs (the gate's four exclusions, the hand-walked battle)",
    },
    {
        "id": "mech-shift-entry-order",
        "area": "mechanics",
        "description": (
            "After a Shift switch, the game sends in the player's Pokemon first, then the trainer's, "
            "applies entry hazards in that order, and then runs entry abilities by category "
            "(weather, Trace, Intimidate, Download, ...) and speed order. Showdown orders the two "
            "instant switches by the outgoing Pokemon's speed (seeded tie shuffle) and runs each "
            "entering Pokemon's hazards and switch-in abilities after both have entered, in the "
            "entering Pokemon's speed order."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_lib.c:3649 (BattleSystem_TriggerEffectOnSwitch, by category "
            "then speed); pokeplatinum/src/battle/battle_controller_player.c:1844-1859 (turn end order)"),
        "showdown_ref": (
            "pokemon-showdown/sim/battle-queue.ts:177 (instaswitch order 3, speed-sorted); "
            "pokemon-showdown/data/mods/gen4/scripts.ts:18-53 (runSwitch per Pokemon)"),
        "resolution": "accepted",
        "impact": (
            "Only when both entering Pokemon carry entry effects that interact (two Intimidates, "
            "hazards on both sides, competing weather abilities); the entering Pokemon and the "
            "absence of a move between are the same. Recorded, not corrected (feature 023)."),
        "test_id": "sim/test/shift.test.mjs (documents the entry order; does not assert player-first)",
    },
    {
        "id": "mech-weight-tier-boundary",
        "area": "mechanics",
        "description": (
            "Low Kick and Grass Knot power from the target's weight. Game: the first sWeightToPower limit "
            ">= weight gives the power (100:20, 250:40, 500:60, 1000:80, 2000:100, else 120), so a weight "
            "exactly on a limit takes the LOWER tier. Showdown: thresholds of the form weight >= limit, so a "
            "weight exactly on a limit takes the next tier."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_script.c:6815-6824 (BtlCmd_CalcWeightBasedPower); "
            "pokeplatinum/include/data/battle/weight_to_power.h:1-8 (sWeightToPower)"),
        "showdown_ref": "pokemon-showdown/data/moves.ts:10449-10458 (lowkick basePowerCallback); :7541 (grassknot)",
        "resolution": "accepted",
        "impact": (
            "Among League Pokemon only Flint's Flareon sits on a limit (55.1 lb -> 250 hg): the game gives 40, "
            "the engine 60. The player's model (expectimax2, greedy) and the optimizer's candidate scoring follow "
            "the decomp (sim/variable_power.mjs, src/platsim/decomp/weights.py); the battle itself follows the "
            "engine (feature 024)."),
        "test_id": "sim/test/variable_power.test.mjs (the boundary case: Flareon 250 -> 40)",
    },
    {
        "id": "mech-shell-bell-substitute",
        "area": "mechanics",
        "description": (
            "Shell Bell's heal from damage dealt to a substitute. Game: the damage counted for Shell Bell includes the HP "
            "a substitute loses, so a hit into (or breaking) a substitute heals the holder by that damage / 8, at least 1. "
            "Showdown: the heal uses move.totalDamage, which a hit on a substitute does not add to, so no heal."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_controller_player.c:3361-3366 (shellBellDamageDealt += substitute HP lost), "
            ":4738 (AFTER_MOVE_HIT_STATE_SHELL_BELL)"),
        "showdown_ref": "pokemon-showdown/data/items.ts:5650-5660 (shellbell onAfterMoveSecondarySelf, move.totalDamage)",
        "resolution": "accepted",
        "impact": (
            "None in the League gauntlet: no Elite Four or Champion Pokemon knows Substitute (data/generated/trainers.json), "
            "and the player's model does not model Substitute; Shell Bell itself is offered from feature 028 on."),
        "test_id": "sim/test/shell_bell.test.mjs (engine: damage to a substitute; the engine heals nothing)",
    },
    {
        "id": "mech-metronome-count",
        "area": "mechanics",
        "description": (
            "Metronome (held item) count. Game: when a holder uses a move (not during Thrash or Uproar, not on the executing turn "
            "of a two-turn move, not while move-locked) the count rises by 1 up to 10 if the move is the remembered one, else "
            "becomes 0 and the move is remembered; if the move then had no effect (a miss, an immunity) the rise is taken back; "
            "damage x(10 + count)/10. Showdown's gen4 rule counts only when the previous use succeeded (so a miss resets the next "
            "use to 0) and has no cap at 10."),
        "decomp_ref": (
            "pokeplatinum/src/battle/battle_lib.c:6160-6178 (BattleSystem_UpdateMetronomeCount), :6181-6197 "
            "(BattleSystem_VerifyMetronomeCount), :2134 and :2212 (a switch forgets the move); "
            "pokeplatinum/src/battle/battle_script.c:1350-1352 (the damage)"),
        "showdown_ref": "pokemon-showdown/data/mods/gen4/items.ts:320-340 (metronome: numConsecutive++ only when moveLastTurnResult, no cap)",
        "resolution": "corrected",
        "impact": (
            "A missed repeat (Stone Edge 80%, Focus Blast 70%, ...) reset a holder's streak in the battles; the game keeps it. "
            "Corrected at load by sim/item_patches.mjs (the vendored engine untouched; feature 035, owner's decision to correct "
            "League-relevant differences); the cap at 10 comes with the same rule (a streak past 10 needs 11 repeats of one move "
            "in one battle). Only Metronome holders are affected; no League trainer holds one."),
        "test_id": (
            "sim/test/metronome.test.mjs (engine part: repeats, a different move, a switch, a miss, the cap; before the patch the "
            "miss and cap cases gave 2 then 0, and 12)"),
    },
    {
        "id": "mech-hail-vs-snow-warning",
        "area": "mechanics",
        "description": (
            "Hail used while Snow Warning's permanent hail is up. Game: Hail's effect script checks only the temporary hail "
            "flag, so the move succeeds and turns the permanent hail into 5-turn hail (8 with Icy Rock). Showdown: the same "
            "weather is up, so the move fails."),
        "decomp_ref": "pokeplatinum/res/battle/scripts/effects/effect_script_0164.s:5 (FIELD_CONDITION_HAILING_TEMP only)",
        "showdown_ref": "pokemon-showdown/sim/field.ts:45-52 (setWeather fails on the same weather)",
        "resolution": "accepted",
        "impact": (
            "None in the League gauntlet: no Elite Four or Champion Pokemon has Snow Warning or Hail (data/generated/trainers.json). "
            "It needs a user's team with an Abomasnow and a Hail user on the same side, and Hail is not offered. The battle "
            "player (feature 040) follows the game's rule."),
        "test_id": "sim/test/weather.test.mjs (engine W2: the engine fails Hail against Snow Warning)",
    },
    {
        "id": "mech-solar-beam-weather-rounding",
        "area": "mechanics",
        "description": (
            "Solar Beam in rain, sand or hail. Game: the damage is halved at the weather step of the damage calculation. "
            "Showdown: the base power is halved (120 to 60) before the calculation. The two round differently."),
        "decomp_ref": "pokeplatinum/src/battle/battle_lib.c:7058-7059 (FIELD_CONDITION_SOLAR_DOWN, damage / 2)",
        "showdown_ref": "pokemon-showdown/data/moves.ts:17233-17256 (solarbeam onBasePower: chainModify(0.5) in rain/sand/hail)",
        "resolution": "accepted",
        "impact": (
            "At most 2 HP per roll (measured over the game's formula: sim/test/weather.test.mjs W9). In the League only Flint's "
            "Rapidash and Magmortar know Solar Beam, and Flint sets only sun, so it needs a user's team that sets rain, sand or "
            "hail against them."),
        "test_id": "sim/test/weather.test.mjs (W9: the two methods' rolls through the game's formula, at most 2 HP apart)",
    },
    {
        "id": "mech-roar-vs-ingrain-with-other-effects",
        "area": "mechanics",
        "description": (
            "Roar or Whirlwind against a Pokemon rooted by Ingrain that also has another move effect (seeded, Aqua Ring, ...). "
            "Game: the check compares the whole move-effects mask for equality with the Ingrain flag, so Roar is blocked only "
            "when Ingrain is the only flag set, and otherwise forces the rooted Pokemon out. Showdown: Ingrain always blocks."),
        "decomp_ref": "pokeplatinum/res/battle/scripts/subscripts/subscript_force_target_to_switch_or_flee.s:7 (OPCODE_EQU on the mask)",
        "showdown_ref": "pokemon-showdown/data/moves.ts:9631 (ingrain onDragOut)",
        "resolution": "accepted",
        "impact": (
            "None in the League gauntlet: no Elite Four or Champion Pokemon knows Roar or Whirlwind, and none knows Ingrain "
            "(data/generated/trainers.json). It needs a Roar user against a rooted Pokemon, which a League battle never has. The "
            "battle player (feature 041) never predicts a forced switch."),
        "test_id": "specs/041-drains-heals-in-player/research.md R1 L2e (read from the decomp; not reachable, no test battle)",
    },
    {
        "id": "mech-toxic-spikes-synchronize-after-drag",
        "area": "mechanics",
        "description": (
            "Synchronize on poison from Toxic Spikes. Game: the poison sets the synchronize flag; on a voluntary switch or an "
            "end-of-turn replacement the flag is cleared before it acts, but a Pokemon dragged in by Roar or Whirlwind is the "
            "move's defender, so its Synchronize gives the attacker plain poison. Showdown: Synchronize never acts on Toxic Spikes."),
        "decomp_ref": ("pokeplatinum/res/battle/scripts/subscripts/subscript_poison.s:63-64; subscript_badly_poison.s:83-84; "
                       "src/battle/battle_lib.c:4493-4533; src/battle/battle_controller_player.c:3665-3670"),
        "showdown_ref": "pokemon-showdown/data/mods/gen4/abilities.ts:470-478 (synchronize: returns on toxicspikes)",
        "resolution": "accepted",
        "impact": (
            "None today: it needs the player's Roar or Whirlwind dragging Lucian's Espeon or Alakazam onto Toxic Spikes, and no "
            "team carries Roar or Whirlwind (the optimizer offers no such move). Features 043 and 044 must not offer Roar or "
            "Whirlwind without revisiting this entry."),
        "test_id": "specs/042-hazards-in-player/research.md R1 H2i (read from the decomp; not reachable, no test battle)",
    },
    {
        "id": "mech-toxic-spikes-magic-guard-poison-type",
        "area": "mechanics",
        "description": (
            "A grounded Poison type with Magic Guard entering over Toxic Spikes. Game: Magic Guard skips the whole hazard check, "
            "so the layers stay. Showdown: the Poison type removes the layers before the Magic Guard check."),
        "decomp_ref": "pokeplatinum/res/battle/scripts/subscripts/subscript_hazards_check.s:5",
        "showdown_ref": "pokemon-showdown/data/mods/gen4/moves.ts:1447-1452 (toxicspikes onEntryHazard)",
        "resolution": "accepted",
        "impact": "None: no League Pokemon has Magic Guard, and hazards are set only on the League's side.",
        "test_id": "specs/042-hazards-in-player/research.md R1 H2d (read from the decomp; not reachable, no test battle)",
    },
    {
        "id": "mech-toxic-spikes-mold-breaker",
        "area": "mechanics",
        "description": (
            "Immunity and Leaf Guard against Toxic Spikes. Game: the poison path checks the ability without Mold Breaker's "
            "bypass. Showdown: both abilities are breakable, so a Mold Breaker Pokemon on the setter's side would get through."),
        "decomp_ref": "pokeplatinum/res/battle/scripts/subscripts/subscript_poison.s:5-10; subscript_badly_poison.s:5-10",
        "showdown_ref": "pokemon-showdown/data/abilities.ts:2097-2111; data/mods/gen4/abilities.ts:235-243",
        "resolution": "accepted",
        "impact": "None: no League Pokemon has Immunity or Leaf Guard.",
        "test_id": "specs/042-hazards-in-player/research.md R1 H2g (read from the decomp; not reachable, no test battle)",
    },
    {
        "id": "mech-hazard-order",
        "area": "mechanics",
        "description": (
            "The order of the hazards on entry. Game: Toxic Spikes, then Spikes, then Stealth Rock, fixed. Showdown: in the "
            "order the hazards were laid. In the Shift double replacement the game runs every hazard before any entry ability; "
            "Showdown runs each Pokemon's ability right after its own hazards (inferred from the code)."),
        "decomp_ref": ("pokeplatinum/res/battle/scripts/subscripts/subscript_hazards_check.s:14, 65, 85; "
                       "subscript_replace_fainted.s:33, 44, 58-62"),
        "showdown_ref": "pokemon-showdown/sim/battle.ts:425-430, 793-794, 1223; data/mods/gen4/scripts.ts:18-37",
        "resolution": "accepted",
        "impact": (
            "Message order only: the HP and status outcome is the same in every League case (a Pokemon the rocks KO is not "
            "poisoned in either order; a grounded Poison type removes the layers in both), and no League entry ability changes "
            "a hazard's result. Tested for rocks laid before layers in sim/test/hazards.test.mjs (H3a)."),
        "test_id": "sim/test/hazards.test.mjs (engine H3a/H3b/H4)",
    },
]


def entries() -> list[dict]:
    return [dict(e) for e in _ENTRIES]
