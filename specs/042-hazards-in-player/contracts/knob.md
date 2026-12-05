# Contract: the `hazards` knob (042)

- **Policy string**: `expectimax2-v4?hazards=0` or `?hazards=1`; parsed by `sim/gauntlet.mjs` `CANDIDATE_KEYS.hazards` (`'0'` → false,
  `'1'` → true, anything else → `invalid_policy`).
- **Default**: absent from `V4_OPTS` until the check passes (absent = off); then `hazards: true` in `V4_OPTS` and in the options pin
  (`sim/test/expectimax2.test.mjs`).
- **Guard**: `hzOn(X) = X.opts.hazards === true`; every new path reads it. v1 and v2 never set it.
- **Off**: decisions, signatures and leaf values are exactly today's (the replay test and the switch-off hashes).
- **On, without hazards on either side**: the same computations as off (the standing teams' identity check).
