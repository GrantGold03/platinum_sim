# Data model: 045

## MemberCandidates (additions, present only when `heal_offers` and `status_offers` are on)

| Field | Type | Meaning |
|---|---|---|
| `heal_offers` | bool | True when built with the heal offers |
| `heal_moves` | list[(move, value)] | the member's legal heal moves (R1) with their R4 value at `br` 1.3 (Wish 1), best first; value 0 left out |
| `sleep_offer` | (sleep move, value) or None | the member's best legal sleep move and the sleep set's R4 value, when it also learns Dream Eater (TM85 by the legality code) |
| `best_attacks` | {n: tuple[str, ...]} | its best n attacks by the coverage rule, n = 1 to 3, no weather (044a's `weather_attacks` covers the weathers) |

With `heal_offers` off none of these is set and `summary()` is `main`'s (fixture `tests/fixtures/heal_offers_off_summaries.json`).

## HealSet (built in the heal phase from the member's current set, R3)

| Field | Meaning |
|---|---|
| `slot` | the member |
| `kind` | `heal` or `sleep` |
| `moves` | the kept status moves, the added move(s), the best attacks for the remaining slots |
| `value`, `loss`, `score` | R4 (value at the item it is tested with) |
| `item`, `big_root` | Big Root when free and the move is raised by it, else 043's item rule without Big Root |

## Role-check entry (additions to 043's and 044a's)

| Key | Meaning |
|---|---|
| `kind` | `heal` or `sleep` |
| `moves_before` | the member's set before |
| `big_root` | whether the set holds Big Root |
| `value`, `loss`, `score` | R4 |
| `result` | for a skip: `not buildable ...`, `skipped: fewer than two attacks`, `skipped: no offer` |

The rest (batches, looks, n_paired, clear rates, discordant counts, p_value, verdict, adopted) as in 043; no wall time.

## Request

`OptimizeRequest.heal_offers: bool = True`; in the job fingerprint and `provenance.optimizer.request` only when False.
