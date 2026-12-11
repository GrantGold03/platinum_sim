# Contract: candidate key `horizonAttack`

- **Form**: `expectimax2-v4?...&horizon=N&horizonAttack=1`. Values: `0` or `1`. Anything else is rejected as `invalid_policy`.
- **Behaviour**: each horizon step first applies both actives' best expected damage, in speed order, then the end-of-turn step.
  With `horizon=0`, there is no effect.
- **Registered names**: unchanged.
