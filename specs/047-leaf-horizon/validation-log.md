# Validation log: 047, the leaf horizon (v5 retune R2)

## Setup (T001, 2026-12-10)

- Branch `047-leaf-horizon` from `main` cd4ed26 (046 merged). `main`'s sim_code_hash is sha256:9bddfca579445e0e... (046's
  panel).
- `endOfTurn` (`sim/policy/expectimax2.mjs:1233`), read 2026-12-10. It draws no random numbers (no rng in its body; sleep and
  freeze counters change in `doMove`). Its steps:
  - Wish (`battle_controller_player.c:1085-1101`);
  - the weather countdown and the sand and hail damage (`:1113-1211`);
  - the weather abilities;
  - Ingrain and Aqua Ring, Leftovers and Black Sludge;
  - Leech Seed;
  - poison, burn and Toxic (`max(1, floor(maxHP * tox / 16))`);
  - Yawn;
  - the screen countdowns;
  - `S.turn++`.

## The change and the tests (T003 to T006, 2026-12-10)

- T004 red, before the change: 12 of 15 new tests failed. The H = 0 case, the no-mutation case and the opts case passed, as they
  should with the knob ignored.
- T005: the roll-forward at the top of `leafValue`, plus the `horizon` candidate key. `leaf_horizon.test.mjs`: 15 pass, 0 fail.
- T006: Node suite inside `sim/`, 1:27 to 1:30 PM EST: **565 tests, 565 pass, 0 fail, exit 0** (550 + 15 new). The replay and
  determinism digests are unchanged.
