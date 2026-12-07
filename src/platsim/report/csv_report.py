"""Team table (contracts/spreadsheet.md, sheet "Team") and its CSV form `result.csv` (T055).

`team_rows` is shared by the xlsx writer so the CSV and the Team sheet cannot drift apart.

Move sources: every move MUST carry a non-empty source (Constitution III/IV provenance). A
MoveChoice with an empty `detail` for a kind whose text comes from `detail` raises
`MissingProvenance` instead of writing a blank cell.
"""

from __future__ import annotations

import csv
import re
from collections.abc import Callable
from pathlib import Path

from platsim.legality import movesources as MS
from platsim.legality.models import STAT_KEYS, Build, MoveChoice

from .json_report import EvaluationReport

NameFn = Callable[[str, str], str]

NOT_RECORDED = "not recorded"

TEAM_HEADERS: list[str] = [
    "Slot",
    "Species",
    "Obtained from",
    "Start level",
    "Final level (expected)",
    "Ability",
    "Ability choice",
    "Held item",
    "Held item source",
    "Nature",
    "IVs",
    "EVs",
    *[f"Move {i}" for i in range(1, 5)],
    *[f"Move {i} source" for i in range(1, 5)],
]


class MissingProvenance(ValueError):
    pass


def _identity(_kind: str, value: str) -> str:
    return value


# 042 (FR-010; research R3): a move only a pre-evolution learns by level-up needs that stage to reach the level. When the stage
# evolves by reaching a level, the legality code already keeps the move below it (stage_max). Any other evolution (a stone,
# friendship, a held item, a trade, ...) is timed by the player, so the report says to wait.
_PRE_EVO = re.compile(r"^Pre-evolution level-up \((.+) Lv (\d+)\)$")
_LEVEL_EVOLUTIONS = {"EVO_LEVEL", "EVO_LEVEL_MALE", "EVO_LEVEL_FEMALE", "EVO_LEVEL_ATK_GT_DEF", "EVO_LEVEL_ATK_EQ_DEF",
                     "EVO_LEVEL_ATK_LT_DEF", "EVO_LEVEL_PID_LOW", "EVO_LEVEL_PID_HIGH", "EVO_LEVEL_NINJASK", "EVO_LEVEL_SHEDINJA"}


def _leads_to(const: str, member: str, sp, depth: int = 0) -> bool:
    if const == member:
        return True
    return depth < 3 and any(_leads_to(e.target, member, sp, depth + 1) for e in sp[const].evolutions)


def delayed_evolution_note(text: str, member_species: str | None) -> str:
    """042: '; keep it as <Pre> until Lv N, then evolve' for a pre-evolution level-up move whose stage evolves (towards the
    member) by a method the player times; '' otherwise."""
    m = _PRE_EVO.match(text)
    if not m or not member_species:
        return ""
    name, lv = m.group(1), int(m.group(2))
    sp = MS.by_constant()
    member = next((c for c, x in sp.items() if x.key == member_species), None)
    stage = next((c for c in sp if sp[c].form is None and MS.species_name(c) == name), None)
    if member is None or stage is None:
        return ""
    for e in sp[stage].evolutions:
        if not _leads_to(e.target, member, sp):
            continue
        if e.method in _LEVEL_EVOLUTIONS and isinstance(e.param, int):
            return ""
        return f"; keep it as {name} until Lv {lv}, then evolve"
    return ""


def move_source(m: MoveChoice, member_species: str | None = None) -> str:
    """Human-readable source text for the "Move N source" column (spreadsheet.md examples). With the member's species (042),
    a pre-evolution move that delays the evolution says so."""
    text = _move_source_text(m)
    return text + delayed_evolution_note(text, member_species)


def _move_source_text(m: MoveChoice) -> str:
    detail = (m.detail or "").strip()
    kind = m.source_kind
    # Validator-built details (legality/movesources.py) already carry the kind's prefix
    # ("Level-up Lv 41", "Pre-evolution level-up (Monferno Lv 19)", "Move relearner - ...",
    # "Egg move (...)"): use those as they are instead of prefixing them twice.
    for prefix in ("Level-up", "Pre-evolution level-up", "Move relearner", "Egg move"):
        if detail.lower().startswith(prefix.lower()):
            return detail
    if kind == "level_up":
        text = f"Level-up {detail}" if detail else ""
    elif kind == "pre_evo_level_up":
        text = f"Pre-evolution level-up ({detail})" if detail else ""
    elif kind == "egg":
        text = f"Egg move – {detail}" if detail else "Egg move"
    elif kind == "relearner":
        text = f"Move relearner – {detail}" if detail else ""
    else:  # tm, hm, tutor: the detail already names the TM/tutor and where it comes from
        text = detail
    if not text:
        raise MissingProvenance(f"move {m.move!r} ({kind}) has no source detail")
    return text


def _stats(stats: dict[str, int]) -> str:
    return "/".join(str(stats[k]) for k in STAT_KEYS)


def team_headers(report: EvaluationReport) -> list[str]:
    """043: TEAM_HEADERS, with a "Role" column after "Species" when the report carries member roles."""
    if report.member_roles is None:
        return list(TEAM_HEADERS)
    return TEAM_HEADERS[:2] + ["Role"] + TEAM_HEADERS[2:]


def _member_row(
    report: EvaluationReport, slot: int, b: Build, name_of: NameFn
) -> list[str | int | float]:
    i = slot - 1
    obtained = report.obtained_from[i] if report.obtained_from else b.source
    if b.held_item is None:
        item, item_src = "", ""
    else:
        item = name_of("item", b.held_item)
        item_src = (report.held_item_sources[i] if report.held_item_sources else None) or NOT_RECORDED
    final = (
        round(report.expected_final_levels[i], 1) if report.expected_final_levels else NOT_RECORDED
    )
    moves = [name_of("move", m.move) for m in b.moves]
    sources = [move_source(m, b.species) for m in b.moves]  # 042: with the delayed-evolution note
    pad = [""] * (4 - len(b.moves))
    role = [] if report.member_roles is None else [report.member_roles[i] or ""]  # 043
    return [
        slot,
        name_of("species", b.species),
        *role,
        obtained or NOT_RECORDED,
        b.start_level,
        final,
        name_of("ability", b.ability),
        b.ability_reason,
        item,
        item_src,
        name_of("nature", b.nature),
        _stats(b.ivs),
        _stats(b.evs),
        *moves,
        *pad,
        *sources,
        *pad,
    ]


def _norm(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


def member_note(report: EvaluationReport, species: str, name_of: NameFn = _identity) -> str:
    """026 (FR-009a): the report's filler-move line for `species` (matched on the name before the colon, by key or display
    name, case and punctuation ignored), or ''."""
    keys = {_norm(species), _norm(name_of("species", species))}
    for n in report.member_notes:
        if _norm(n.split(":", 1)[0]) in keys:
            return n
    return ""


def no_qualifying_text(report: EvaluationReport) -> str:
    nq = report.no_qualifying
    if nq is None:
        return ""
    lo, hi = nq.best_clear_ci95
    return (
        f"{nq.message}: best clear rate {nq.best_clear_rate:.1%} (95% CI {lo:.1%}–{hi:.1%}, "
        f"{nq.best_n_runs} runs) at levels {'/'.join(map(str, nq.best_levels))}; "
        f"threshold {report.threshold:.0%}"
    )


def team_rows(report: EvaluationReport, name_of: NameFn = _identity) -> list[list]:
    """Data rows (no header) of the Team sheet. A no-qualifying-team report gets one row whose
    "Species" cell states that no team qualified, the best clear rate and its levels (spec.md Edge
    Cases), so neither the CSV nor the sheet looks like an empty, silently failed result."""
    if report.team is None:
        return [[""] * 1 + [no_qualifying_text(report)] + [""] * (len(team_headers(report)) - 2)]
    if any(len(b.moves) > 4 for b in report.team.builds):
        raise ValueError("a build has more than 4 moves")
    return [_member_row(report, s, b, name_of) for s, b in enumerate(report.team.builds, start=1)]


def write_csv(report: EvaluationReport, path: Path, name_of: NameFn = _identity) -> None:
    """Write `result.csv`: the Team sheet (same rows as `team_rows`)."""
    with Path(path).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(team_headers(report))
        w.writerows(team_rows(report, name_of))
