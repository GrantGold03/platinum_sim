# Contract: the `horizon` candidate key

- **Name**: `expectimax2-v4?...&horizon=N`, with N an integer from 0 to 8. `horizon=0` is today's leaf.
- **Errors**: any other value is rejected with `invalid_policy` ("bad value for horizon"); a repeated key with "repeated key".
- **Behaviour**: the leaf counts N more end-of-turn steps with no moves, by the model's existing rules. The search state is never
  modified by scoring.
- **Registered names**: unchanged. No `expectimax2-v5` in this feature (clarify Q1).
