# Contract: candidate key `matchW`

- **Form**: `expectimax2-v4?...&matchW=W`, with W a decimal from 0 to 2 that is a multiple of 0.05 (for example `0.1`, `0.25`,
  `1`). Anything else is rejected as `invalid_policy`.
- **Behaviour**: every non-terminal leaf is scored after the post-KO replacements, plus W times the bounded matchup score of the
  two actives. `matchW=0` is today's leaf.
- **Combines with** `horizon` (the horizon runs after the replacements) and every other key.
- **Registered names**: unchanged.
