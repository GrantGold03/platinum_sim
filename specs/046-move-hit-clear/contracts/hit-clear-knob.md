# Contract: the `hitClear` candidate key

- **Name**: `expectimax2-v4?...&hitClear=1` turns the clear on. `hitClear=0` (or the key absent) is today's behaviour.
- **Errors**: any other value is rejected with `invalid_policy` ("bad value for hitClear"), and a repeated key with "repeated key",
  as for every candidate key.
- **Behaviour when on**: after each action of a battler, in every resulting branch, that battler's move-hit record is 0. Nothing
  else in the state changes compared with the knob off, apart from what follows from the AI's predictions at the second ply.
- **Behaviour when off**: byte-identical decisions to `main` (replay digests, determinism tests).
- **Registered names**: unchanged. No `expectimax2-v5` in this feature.
