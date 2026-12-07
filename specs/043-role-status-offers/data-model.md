# Data model: 043

## Role (new; `optimizer/candidates.py`)

| Field | Type | Rule |
|---|---|---|
| `role` | `"attacker" \| "bulky" \| "support"` | research R2 |
| `offence` | int | max(Atk', SpA); Atk' = 2 x Atk when the species can have Huge Power or Pure Power |
| `bulk_max` | int | max(HP, Def, SpD) |
| `doubled_by` | str \| None | `ABILITY_HUGE_POWER` / `ABILITY_PURE_POWER` when the doubling applied |

Constants: `ROLE_BULKY_MIN = 80`; `ROLE_BOUND = {"attacker": 2, "bulky": 3, "support": 3}`; `ROLE_SHAPES` (research R4);
`DOUBLING_ABILITIES`.

## RoleSet (new)

| Field | Type | Rule |
|---|---|---|
| `moves` | tuple[str, ...] | at most 4; ordered by today's display rule (score, then key) |
| `shape` | str | the shape's name, e.g. `"heal+inflict+protect+hazard"`; `"setup"` for today's setup set |
| `status` | dict[group, move] | the status moves by group (R1 groups); count bounded by the role (FR-003) |
| `item_rule` | str | R7: `"kept"` or `"first_candidate"`, resolved at the role check |

## MemberCandidates (changed)

New fields, present only when `status_offers` is on (R8):

- `role: dict | None` — the Role record;
- `role_sets: list[RoleSet]` — up to six shapes in order (the bound plus fallbacks, R4/R5);
- `status_values: dict[str, float]` — R3's value per offered status move the member can learn (rounded to 3 places in the summary).

`setup_moveset` stays and is `role_sets[0].moves` for an Attacker that has one (so `--no-status-offers` keeps today's field).
`summary()` adds `role`, `role_sets` (moves, shape) and `status_values` only when on.

## OptimizeRequest (changed)

`status_offers: bool = True`. In the job fingerprint and `provenance.optimizer.request` only when False.

## Role-check entry (`level_search.setup_check[]`, extended)

Today's keys (slot, moves, levels, n_paired, clear_rate_setup, clear_rate_current, setup_only, current_only, p_value, verdict,
adopted, or result for a skip) are kept for the setup set. When `status_offers` is on, every entry also has:

| Key | Type | Meaning |
|---|---|---|
| `kind` | `"setup" \| "role"` | today's setup set or a 043 role set |
| `role` | str | the member's role |
| `shape` | str | the set's shape |
| `item` | str \| None | the item the set was tested with (R7) |
| `batches` | int | batches run (1 for `kind = "setup"`) |
| `looks` | list[{n, setup_only, current_only, p}] | one per batch (role sets only) |

## Ledger / data

None. No game data changes; the role is derived from `species.json` base stats and abilities; the League's abilities from
`trainers.json`.
