"""T055: report writers (result.json, result.xlsx, result.csv, team.txt).

SYNTHETIC FIXTURES ONLY: every species / move / item / ability / trainer / map key below is a
made-up placeholder ("species_0", "move_0_1", "trainer_e4_1", ...). Rates, levels, commits and
divergence entries are invented test numbers. Nothing here claims a value from the decomp or from
Showdown; these tests check the report *format*, not game facts.
"""

import csv
import json

import pytest
from openpyxl import load_workbook

from platsim.legality.models import Build, MoveChoice, TeamCandidate, export_team, import_team
from platsim.report import OUTPUT_FILES, write_all
from platsim.report.csv_report import TEAM_HEADERS, MissingProvenance, team_rows
from platsim.report.json_report import (
    QUICK_WARNING,
    BattleStat,
    DivergenceEntry,
    EvaluationReport,
    LossCause,
    NoQualifying,
    ResourceLine,
)
from platsim.report.team_txt import NO_TEAM_LINE
from platsim.report.xlsx import SHEET_NAMES

SPEC_TEAM_HEADERS = (  # contracts/spreadsheet.md, sheet "Team", in order
    ["Slot", "Species", "Obtained from", "Start level", "Final level (expected)", "Ability"]
    + ["Ability choice", "Held item", "Held item source", "Nature", "IVs", "EVs"]
    + [f"Move {i}" for i in range(1, 5)]
    + [f"Move {i} source" for i in range(1, 5)]
)

_KINDS = ["level_up", "tm", "tutor", "pre_evo_level_up", "egg", "relearner", "hm"]
_DETAILS = {
    "level_up": "Lv 30",
    "tm": "TM99 – synthetic shop (unlimited)",
    "tutor": "synthetic tutor – 1R/2B/0Y/0G",
    "pre_evo_level_up": "synthetic_pre Lv 20",
    "egg": "",  # egg moves have a fixed label even without detail
    "relearner": "synthetic relearner",
    "hm": "HM99 – synthetic gift",
}


def _build(i: int, nmoves: int = 4) -> Build:
    moves = []
    for j in range(nmoves):
        kind = _KINDS[(i + j) % len(_KINDS)]
        moves.append(MoveChoice(f"move_{i}_{j}", kind, _DETAILS[kind], f"avail:synthetic:{i}{j}"))
    return Build(
        species=f"species_{i}",
        source=f"avail:wild_slot:map_{i}",
        start_level=40 + i,
        moves=moves,
        ability=f"ability_{i}",
        ability_reason="single_ability",
        held_item=None if i == 3 else f"item_{i}",
    )


def _common(**over) -> dict:
    d = dict(
        n_runs=2000,
        clear_rate=0.8,
        clear_ci95=(0.782, 0.817),
        per_battle={
            f"trainer_e4_{k}": BattleStat(0.95, (0.94, 0.96), 2000 - 10 * k) for k in range(1, 5)
        }
        | {"trainer_champ": BattleStat(0.85, (0.83, 0.87), 1900)},
        champion_rate=0.86,
        champion_ci95=(0.845, 0.874),
        champion_battles=2500,
        budget_preset="standard",
        expected_final_levels=[45.2, 46.0, 47.5, 48.1, 49.9, 50.3],
        expected_avg_final_level=47.83,
        final_level_gap_max=5.1,
        loss_causes=[LossCause("trainer_champ", "species_opp_1", 120)],
        threshold=0.75,
        qualified=True,
        borderline=False,
        player_policy="synthetic-player-v0",
        opponent_policy="synthetic-ai@0000000",
        seeds={"master": 12345, "scheme": "synthetic derivation"},
        decomp_commit="synthetic-decomp-commit",
        showdown_commit="synthetic-showdown-commit",
        divergence_ledger_version="synthetic-ledger-1",
        divergences=[
            DivergenceEntry(
                "DIV-SYN-1", "data", "synthetic", "decomp:1", "ps:1", "corrected", "none", "t_x"
            )
        ],
    )
    d.update(over)
    return d


def _report(**over) -> EvaluationReport:
    builds = [_build(i, nmoves=1 + i % 4) for i in range(6)]
    team = TeamCandidate(builds=builds, resource_use={"tm99": 1, "item_1": 1})
    kw = _common(
        team=team,
        obtained_from=[f"Wild – synthetic map {i}" for i in range(6)],
        held_item_sources=[None if i == 3 else f"Item ball – synthetic map {i}" for i in range(6)],
        resources=[ResourceLine("tm99", "tm", ["species_0", "species_2"], 2, 2)],
    )
    kw.update(over)
    return EvaluationReport(**kw)


def _no_team_report(**over) -> EvaluationReport:
    kw = _common(
        team=None,
        qualified=False,
        clear_rate=0.41,
        clear_ci95=(0.39, 0.43),
        no_qualifying=NoQualifying(
            best_clear_rate=0.41,
            best_clear_ci95=(0.39, 0.43),
            best_n_runs=2000,
            best_levels=[100, 100, 100, 100, 100, 100],
            species=[f"species_{i}" for i in range(6)],
        ),
    )
    kw.update(over)
    return EvaluationReport(**kw)


def _sheet_rows(ws):
    return [list(r) for r in ws.iter_rows(values_only=True)]


def test_xlsx_sheets_and_team_headers(tmp_path):
    paths = write_all(_report(), tmp_path)
    wb = load_workbook(paths["xlsx"])
    assert tuple(wb.sheetnames) == SHEET_NAMES == (
        "Team",
        "Evaluation",
        "Resources",
        "Provenance",
        "Divergences",
    )
    assert TEAM_HEADERS == SPEC_TEAM_HEADERS
    rows = _sheet_rows(wb["Team"])
    assert rows[0] == SPEC_TEAM_HEADERS
    assert len(rows) == 1 + 6


def test_every_move_has_a_nonempty_source(tmp_path):
    report = _report()
    wb = load_workbook(write_all(report, tmp_path)["xlsx"])
    rows = _sheet_rows(wb["Team"])
    hdr = rows[0]
    checked = 0
    for row, build in zip(rows[1:], report.team.builds, strict=True):
        for n in range(1, 5):
            move = row[hdr.index(f"Move {n}")]
            src = row[hdr.index(f"Move {n} source")]
            if n <= len(build.moves):
                assert move == build.moves[n - 1].move
                assert isinstance(src, str) and src.strip(), (move, src)
                checked += 1
            else:  # unused move slot: both cells empty (openpyxl reads "" back as None)
                assert move in (None, "") and src in (None, "")
    # Positive control: the fixture really has moves (1+2+3+4+1+2), so the loop checked something.
    assert checked == sum(len(b.moves) for b in report.team.builds) == 13


def test_missing_move_source_is_refused(tmp_path):
    report = _report()
    report.team.builds[0].moves[0] = MoveChoice("move_x", "tm", "  ", None)
    with pytest.raises(MissingProvenance):
        write_all(report, tmp_path)


def test_csv_matches_team_sheet(tmp_path):
    paths = write_all(_report(), tmp_path)
    with paths["csv"].open(newline="", encoding="utf-8") as f:
        csv_rows = list(csv.reader(f))
    sheet = _sheet_rows(load_workbook(paths["xlsx"])["Team"])
    def norm(v):  # CSV is text; xlsx keeps numbers (46.0 reads back as int 46)
        if v is None or v == "":
            return ""
        try:
            return float(v)
        except (TypeError, ValueError):
            return str(v)

    assert [[norm(v) for v in r] for r in csv_rows] == [[norm(v) for v in r] for r in sheet]
    assert len(csv_rows) == 7


def test_evaluation_sheet_reports_champion_separately(tmp_path):
    r = _report()
    ws = load_workbook(write_all(r, tmp_path)["xlsx"])["Evaluation"]
    kv = {row[0]: row[1] for row in _sheet_rows(ws) if row and row[0]}
    assert kv["Clear rate (full gauntlet)"] == r.clear_rate
    assert kv["Clear rate 95% CI low"] == r.clear_ci95[0]
    assert kv["Champion win rate P(win | reached Cynthia)"] == r.champion_rate
    assert kv["Champion 95% CI low"] == r.champion_ci95[0]
    assert kv["Champion 95% CI high"] == r.champion_ci95[1]
    assert kv["Champion battles (full runs + top-up)"] == r.champion_battles
    assert kv["Threshold (min clear rate)"] == 0.75
    assert kv["Status"] == "qualified"
    assert kv["Runs (full gauntlets)"] == 2000
    rows = _sheet_rows(ws)
    for trainer, st in r.per_battle.items():  # per-trainer rows
        assert [trainer, st.rate, st.ci95[0], st.ci95[1], st.battles] in rows
    assert "Final level gap (max)" in kv and "Expected average final level" in kv


def test_provenance_resources_divergences(tmp_path):
    r = _report()
    wb = load_workbook(write_all(r, tmp_path)["xlsx"])
    prov = {row[0]: row[1] for row in _sheet_rows(wb["Provenance"]) if row[0]}
    for key, val in [
        ("Decomp commit", r.decomp_commit),
        ("Showdown commit", r.showdown_commit),
        ("Divergence ledger version", r.divergence_ledger_version),
        ("Player policy", r.player_policy),
        ("Opponent policy", r.opponent_policy),
        ("Master seed", 12345),
        ("Budget preset", "standard"),
    ]:
        assert prov[key] == val
    res = _sheet_rows(wb["Resources"])
    assert res[0] == ["Resource", "Kind", "Used by", "Copies used", "Copies available"]
    assert res[1] == ["tm99", "tm", "species_0, species_2", 2, 2]
    div = _sheet_rows(wb["Divergences"])
    assert div[0][0] == "ID" and "Resolution" in div[0] and "Impact" in div[0]
    assert div[1][0] == "DIV-SYN-1" and div[1][div[0].index("Resolution")] == "corrected"


def test_json_round_trip(tmp_path):
    r = _report()
    paths = write_all(r, tmp_path)
    back = EvaluationReport.from_json(paths["json"].read_text(encoding="utf-8"))
    assert back == r
    assert back.to_dict() == json.loads(paths["json"].read_text(encoding="utf-8"))
    nq = _no_team_report()
    assert EvaluationReport.from_json(nq.to_json()) == nq


def test_team_txt_is_showdown_export(tmp_path):
    r = _report()
    text = write_all(r, tmp_path)["team"].read_text(encoding="utf-8")
    assert text == export_team(r.team)
    assert import_team(text) == [b.showdown_set() for b in r.team.builds]


def test_quick_budget_warning_everywhere(tmp_path):
    with pytest.raises(ValueError, match="never be qualified"):
        _report(budget_preset="quick", qualified=True)
    r = _report(budget_preset="quick", qualified=False)
    assert r.warnings[0] == QUICK_WARNING
    paths = write_all(r, tmp_path)
    data = json.loads(paths["json"].read_text(encoding="utf-8"))
    assert data["budget_preset"] == "quick" and QUICK_WARNING in data["warnings"]
    wb = load_workbook(paths["xlsx"])
    for sheet in ("Evaluation", "Provenance"):
        rows = _sheet_rows(wb[sheet])
        assert ["WARNING", QUICK_WARNING] in [r[:2] for r in rows], sheet
    # Positive control: a standard report carries no such warning.
    assert QUICK_WARNING not in _report().warnings
    # Round trip does not duplicate the warning.
    assert EvaluationReport.from_json(r.to_json()).warnings.count(QUICK_WARNING) == 1


def test_no_qualifying_team_writes_all_four_files(tmp_path):
    r = _no_team_report()
    paths = write_all(r, tmp_path)
    assert {p.name for p in paths.values()} == set(OUTPUT_FILES.values())
    for p in paths.values():
        assert p.is_file() and p.stat().st_size > 0, p
    data = json.loads(paths["json"].read_text(encoding="utf-8"))
    assert data["team"] is None and data["qualified"] is False
    assert data["no_qualifying"]["best_clear_rate"] == 0.41
    assert data["no_qualifying"]["best_levels"] == [100] * 6
    text = paths["team"].read_text(encoding="utf-8")
    assert text.startswith(NO_TEAM_LINE) and "41.0%" in text
    with pytest.raises(ValueError):  # never importable as a team
        import_team(text)
    wb = load_workbook(paths["xlsx"])
    assert tuple(wb.sheetnames) == SHEET_NAMES
    team = _sheet_rows(wb["Team"])
    assert team[0] == SPEC_TEAM_HEADERS and "No qualifying team found" in team[1][1]
    ev = {row[0]: row[1] for row in _sheet_rows(wb["Evaluation"]) if row and row[0]}
    assert ev["Status"] == "no qualifying team"
    assert "levels 100/100/100/100/100/100" in ev["Result"]
    assert team_rows(r)[0][1] == team[1][1]


def test_report_invariants():
    with pytest.raises(ValueError):
        _no_team_report(qualified=True)
    with pytest.raises(ValueError):
        _report(borderline=True)  # qualified and borderline together
    with pytest.raises(ValueError):
        _report(clear_ci95=(0.9, 0.8))
    with pytest.raises(ValueError):
        _report(budget_preset="fast")
    with pytest.raises(ValueError):
        _report(no_qualifying=_no_team_report().no_qualifying)  # both team and no_qualifying


# --- 005: "Obtained from" labels members that need a second Platinum game -------------------------

def _obtained(ledger, members, options):
    """team_sources' "Obtained from" for legal_team.json with its last slots replaced."""
    from test_validator import _with

    from platsim.legality.validator import _team_from_dict
    from platsim.report.sources import team_sources

    team, _, read = _team_from_dict(_with(ledger, *members))
    assert not read
    return team_sources(team, ledger.with_options(options))[0]


def test_second_game_member_is_labelled(ledger):
    from test_validator import DAY_CARE, SECOND_GAME, _member

    from platsim.legality import movesources as MS
    from platsim.legality.models import LegalityOptions

    torterra = _member("SPECIES_TORTERRA", DAY_CARE.format("TURTWIG"), ledger)
    got = _obtained(ledger, [torterra], SECOND_GAME)  # slot 0 Infernape (gift), slot 5 Torterra
    labelled = [i for i, t in enumerate(got) if t.endswith(MS.SECOND_GAME_NOTE)]
    assert labelled == [5], got
    # one starter line: nobody needs a second game
    monferno = _member("SPECIES_MONFERNO", DAY_CARE.format("CHIMCHAR"), ledger)
    assert not any(MS.SECOND_GAME_NOTE in t for t in _obtained(ledger, [monferno], SECOND_GAME))
    assert not any(MS.SECOND_GAME_NOTE in t for t in _obtained(ledger, [monferno], LegalityOptions()))


def test_second_game_label_follows_team_order(ledger):
    """Swap the members: Torterra first, Infernape later - the label moves to Infernape."""
    from test_validator import DAY_CARE, SECOND_GAME, _legal, _member

    from platsim.legality import movesources as MS
    from platsim.legality.validator import _team_from_dict
    from platsim.report.sources import team_sources

    d = _legal()
    infernape = d["builds"][0]
    d["builds"][0] = _member("SPECIES_TORTERRA", DAY_CARE.format("TURTWIG"), ledger)
    d["builds"][5] = infernape
    team, _, _ = _team_from_dict(d)
    got = team_sources(team, ledger.with_options(SECOND_GAME))[0]
    assert [i for i, t in enumerate(got) if t.endswith(MS.SECOND_GAME_NOTE)] == [5], got


# ---- feature 021: sampling fields ----

def test_json_round_trip_with_sampling_detail_and_old_json_reads_as_full(tmp_path):
    from platsim.report.json_report import EvaluationReport

    r = _report()
    d = r.to_dict()
    assert d["sampling"] == "full" and d["sampling_detail"] is None
    detail = {"floor": 0.99, "full_runs": 400, "cynthia_only_runs": 1600, "switch_run": 381,
              "banked_states": 380, "e4_pass_rate": 0.95, "e4_pass_ci95": [0.92, 0.97], "cynthia_rate": 0.9,
              "cynthia_battles": 1980, "composite_ci95": [0.83, 0.88], "extension": {"full": 0, "cynthia_only": 0},
              "statistic": "composite (delta interval)"}
    d2 = dict(d, sampling="adaptive", sampling_detail=detail)
    back = EvaluationReport.from_dict(d2)
    assert back.sampling == "adaptive" and back.sampling_detail == detail
    assert EvaluationReport.from_dict(back.to_dict()).to_dict() == back.to_dict()
    old = {k: v for k, v in d.items() if k not in ("sampling", "sampling_detail")}
    legacy = EvaluationReport.from_dict(old)
    assert legacy.sampling == "full" and legacy.sampling_detail is None


def test_xlsx_evaluation_sheet_shows_the_sampling_rows_when_adaptive(tmp_path):
    from openpyxl import load_workbook

    from platsim.report.json_report import EvaluationReport
    from platsim.report.xlsx import write_xlsx

    r = _report()
    d = r.to_dict()
    d.update(sampling="adaptive", sampling_detail={"floor": 0.99, "full_runs": 400, "cynthia_only_runs": 1600,
                                                   "switch_run": 381, "banked_states": 380,
                                                   "e4_pass_rate": 0.95, "e4_pass_ci95": [0.92, 0.97],
                                                   "cynthia_rate": 0.9, "cynthia_battles": 1980,
                                                   "composite_ci95": [0.83, 0.88],
                                                   "extension": {"full": 0, "cynthia_only": 0},
                                                   "statistic": "composite (delta interval)"})
    rep = EvaluationReport.from_dict(d)
    path = tmp_path / "r.xlsx"
    write_xlsx(rep, path)
    ws = load_workbook(path)["Evaluation"]
    keys = [row[0].value for row in ws.iter_rows(min_col=1, max_col=1)]
    for k in ("Sampling method", "Full runs", "Cynthia-only runs", "Switch run", "Banked states", "Elite Four pass rate",
              "Composite 95% CI low"):
        assert k in keys
    write_xlsx(r, tmp_path / "f.xlsx")
    ws2 = load_workbook(tmp_path / "f.xlsx")["Evaluation"]
    keys2 = [row[0].value for row in ws2.iter_rows(min_col=1, max_col=1)]
    assert "Sampling method" in keys2 and "Cynthia-only runs" not in keys2


# ---- feature 023: battle style ----

def test_battle_style_round_trip_old_json_reads_as_set_and_the_sheet_and_summary_name_it(tmp_path):
    from openpyxl import load_workbook

    from platsim.evaluate import summary_text
    from platsim.report.json_report import EvaluationReport
    from platsim.report.xlsx import write_xlsx

    r = _report()
    d = r.to_dict()
    assert d["battle_style"] == "set"
    back = EvaluationReport.from_dict(dict(d, battle_style="shift"))
    assert back.battle_style == "shift"
    assert EvaluationReport.from_dict(back.to_dict()).to_dict() == back.to_dict()
    legacy = EvaluationReport.from_dict({k: v for k, v in d.items() if k != "battle_style"})
    assert legacy.battle_style == "set"
    assert "style shift" in summary_text(back).splitlines()[0]
    assert "style set" in summary_text(r).splitlines()[0]
    write_xlsx(back, tmp_path / "s.xlsx")
    ws = load_workbook(tmp_path / "s.xlsx")["Evaluation"]
    rows = {row[0].value: row[1].value for row in ws.iter_rows(min_col=1, max_col=2)}
    assert rows["Battle style"] == "shift"


def test_style_of_reads_an_absent_key_as_set_whatever_the_default():
    # 023: the worker echoes battle_style only under Shift; a response without it was played under Set even when
    # the Python default is Shift (the bug found when the default flipped: the fallback must not follow the default)
    from platsim.battle_style import DEFAULT_BATTLE_STYLE, style_of

    assert style_of({}) == "set"
    assert style_of({"battle_style": "shift"}) == "shift"
    assert DEFAULT_BATTLE_STYLE in ("set", "shift")



def test_member_defaults_friendship_matches_candidates():
    from platsim.optimizer import candidates as C
    from platsim.report import provenance as P

    assert P.FRIENDSHIP == C.FRIENDSHIP == 255


def test_member_notes_round_trip_team_text_summary_and_xlsx(tmp_path):
    # 026 (FR-009a): the filler-move line per member; a pre-026 file reads with no notes; team.txt stays importable
    from platsim.evaluate import summary_text
    from platsim.legality.models import import_team
    from platsim.report.csv_report import TEAM_HEADERS, member_note
    from platsim.report.team_txt import team_text

    r = _report()
    sp = r.team.builds[1].species
    r.member_notes = [f"{sp}: Thunder, Ominous Wind are filler: no better option: its two strongest moves cover every League opponent"]
    paths = write_all(r, tmp_path)
    back = EvaluationReport.from_json(paths["json"].read_text(encoding="utf-8"))
    assert back == r and back.member_notes == r.member_notes
    text = team_text(r)
    assert "Notes:" in text and r.member_notes[0] in text
    assert import_team(text) == [b.showdown_set() for b in r.team.builds]
    assert any(line == "note: " + r.member_notes[0] for line in summary_text(r).splitlines())
    ev = _sheet_rows(load_workbook(paths["xlsx"])["Evaluation"])
    assert ["Member note", r.member_notes[0]] in [list(row[:2]) for row in ev]
    assert TEAM_HEADERS[-1] == "Move 4 source"  # the Team sheet contract is unchanged
    assert member_note(r, sp) == r.member_notes[0] and member_note(r, r.team.builds[0].species) == ""
    old = _report()
    d = json.loads(old.to_json()); d.pop("member_notes")
    assert EvaluationReport.from_dict(d).member_notes == []


def test_pre_evolution_move_delaying_evolution_is_noted():
    """042 (FR-010): a pre-evolution level-up move whose stage evolves by a player-timed method (Roselia: Shiny Stone) says to
    wait; one whose stage evolves by level (Monferno at 36; Kirlia at 30 towards Gardevoir) does not."""
    from platsim.report.csv_report import move_source

    def src(detail, member):
        return move_source(MoveChoice("move_x", "pre_evo_level_up", detail, None), member)

    assert src("Pre-evolution level-up (Roselia Lv 28)", "roserade") == (
        "Pre-evolution level-up (Roselia Lv 28); keep it as Roselia until Lv 28, then evolve")
    assert src("Pre-evolution level-up (Monferno Lv 19)", "infernape") == "Pre-evolution level-up (Monferno Lv 19)"
    assert src("Pre-evolution level-up (Kirlia Lv 20)", "gardevoir") == "Pre-evolution level-up (Kirlia Lv 20)"
    assert src("Pre-evolution level-up (Kirlia Lv 20)", "gallade").endswith("keep it as Kirlia until Lv 20, then evolve")
    assert src("Pre-evolution level-up (Roselia Lv 28)", None) == "Pre-evolution level-up (Roselia Lv 28)"
