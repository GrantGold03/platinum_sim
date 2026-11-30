# Research: H4, Lum Berry

## R1 The game's timing

- **Decision**: the player cures at once where it sets the status: right after a status move lands, right after Rest, and in the same
  end-of-turn step that turns Yawn into sleep.
- **Rationale**: `BattleSystem_TriggerHeldItemOnStatus` (`battle_lib.c:4967`, the `HOLD_EFFECT_STATUS_RESTORE` case at `:5052`) is
  called after every move's effects (`battle_controller_player.c:3745`) and in the end-of-turn condition checks
  (`MON_COND_CHECK_STATE_ITEM_CONDITION`, `:1701`), which come after the Yawn step (`MON_COND_CHECK_STATE_YAWN`, `:1683`). So a
  status from a move is cured before the turn ends (no burn or poison damage is taken), Rest's sleep is cured in the same action
  (the holder keeps the healed HP), and Yawn's sleep is cured before the holder could miss a move. `BattleSystem_TriggerHeldItem`
  (`:4576`, case at `:4662`) is the general end-of-turn item check (`:1363`), a second chance with the same rule.
- **Alternatives considered**: curing at the end of the turn only (would wrongly charge a turn of burn or poison damage).

## R2 The engine's timing (to be checked in the tests)

- **Decision**: check in `sim/test/lum_berry.test.mjs` that the engine (`lumberry`: `onAfterSetStatus` eats it, `onUpdate` eats it on
  any status or confusion; `onEat` cures status and confusion) cures at the same points: a status move, Rest, Yawn's sleep, a
  damaging move's side-effect status, confusion, and status plus confusion together. Each difference found is ledgered with its
  League impact (spec FR-005).
- **Rationale**: the engine runs every battle; a timing difference would mis-measure a Lum holder.

## R3 The knob

- **Decision**: `lum=0|1` on the v4 candidate syntax (`CANDIDATE_KEYS`, as `shellBell` and `resistBerries`), read as
  `X.opts.lum === false` disables the cure; default on.
- **Rationale**: the reference arm of the player check; the shipped policy name is unchanged, so the V4_OPTS pin and the replay
  fixture need no re-record (the replay teams hold no Lum).

## R4 The offer rule

- **Decision**: `lum_offered(const_member)` is true when at least one League status move the player models can affect the member:
  - Toxic (bad poison): not when the member is Poison or Steel, or every ability it can have is Immunity;
  - Will-O-Wisp (burn): not when the member is Fire, or every ability is Water Veil;
  - Yawn (sleep): not when every ability is Insomnia or Vital Spirit.
  The set of moves is read from the League's stored parties (moves whose effect the player models as setting a status:
  `STATUS_SLEEP`, `STATUS_PARALYZE`, `STATUS_POISON`, `STATUS_BADLY_POISON`, `STATUS_BURN`, `STATUS_SLEEP_NEXT_TURN`), not hard-coded,
  so a change of parties changes the rule. Immunities mirror the player's `statusImmune` (plus Electric status moves on Ground types)
  and 029's "every ability the species can have" convention.
- **Rationale**: spec FR-007; the rule offers Lum to almost every member (a member must be immune to all three).
- **Alternatives considered**: every member unconditionally (simpler, but offers a dead item to a fully immune member); counting
  side-effect statuses too (the player does not model them, so its choice of Lum would rest on uses it cannot see).

## R5 Placement

- **Decision**: appended last in `extra_item_candidates`, after King's Rock, for every moveset of an offered member (Lum needs no
  attack in the set). `_item_for_effect("HOLD_EFFECT_STATUS_RESTORE", led)` finds it (berries pass the single-use filter, 013).
- **Rationale**: 025's append pattern keeps every existing list position; the single-status berries have other hold effects and
  stay unoffered.

## R6 The player check

- **Decision**: the B2 team (today's winner on `main`) with Lum on the member most often statused by the League in battle: counted
  from `main`'s battle logs on a short run (`|-status|p1a: <member>|` lines, 200 gauntlets under Shift); ties to the earlier party
  slot. 2,000 paired gauntlets under Shift on fresh seeds (`--master-suffix`), `expectimax2-v4` vs `expectimax2-v4?lum=0`, with the
  conditions control on the identity team as in 029. A supported loss (exact McNemar, alpha 0.05) blocks the feature.
- **Rationale**: puts Lum where it can actually trigger, from observed battles rather than a guess; fresh seeds because seeds are
  examined in choosing the member.
