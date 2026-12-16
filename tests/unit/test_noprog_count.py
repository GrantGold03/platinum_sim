"""051 T002: the no-progress count (specs/051-do-nothing-loops/scripts/noprog.py), on hand-built logs (US1 scenarios 1 to 3)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "specs/051-do-nothing-loops/scripts/noprog.py"
spec = importlib.util.spec_from_file_location("noprog", SCRIPT)
NP = importlib.util.module_from_spec(spec)
spec.loader.exec_module(NP)

START = ["|start", "|switch|p1a: GARDEVOIR|Gardevoir, L60|167/167", "|switch|p2a: ALAKAZAM|Alakazam, L59|144/144"]


def turn(n: int, *lines: str) -> list[str]:
    return [f"|turn|{n}", *lines]


def hit_me(hp: int) -> list[str]:
    return ["|move|p2a: ALAKAZAM|Energy Ball|p1a: GARDEVOIR", f"|-damage|p1a: GARDEVOIR|{hp}/167"]


def wish_loop(turns: int) -> list[str]:
    lines = list(START)
    for t in range(1, turns + 1):
        lines += turn(t, *hit_me(100), "|move|p1a: GARDEVOIR|Wish|p1a: GARDEVOIR")
    return lines + [f"|turn|{turns + 1}"]


def test_wish_loop_is_one_stretch_with_its_matchup():
    s = NP.stretches(wish_loop(5))
    assert len(s) == 1
    assert s[0]["length"] == 5 and s[0]["first_turn"] == 1
    assert (s[0]["player_active"], s[0]["trainer_active"]) == ("GARDEVOIR", "ALAKAZAM")
    assert s[0]["actions"] == ["Wish"] * 5


def test_poison_damage_every_turn_is_progress():
    lines = list(START)
    for t in range(1, 6):
        lines += turn(t, *hit_me(100), "|move|p1a: GARDEVOIR|Wish|p1a: GARDEVOIR",
                      f"|-damage|p2a: ALAKAZAM|{144 - 9 * t}/144 psn|[from] psn")
    assert NP.stretches(lines + ["|turn|6"]) == []


def test_switch_loop_is_a_stretch():
    lines = list(START)
    mons = ["ROTOM", "WEAVILE"]
    for t in range(1, 5):
        me = mons[(t - 1) % 2]
        lines += turn(t, f"|switch|p1a: {me}|{me.title()}, L60|150/150", "|move|p2a: ALAKAZAM|Psychic|p1a: " + me,
                      f"|-damage|p1a: {me}|120/150")
    s = NP.stretches(lines + ["|turn|5"])
    assert len(s) == 1 and s[0]["length"] == 4
    assert s[0]["actions"] == ["switch>ROTOM", "switch>WEAVILE", "switch>ROTOM", "switch>WEAVILE"]


def test_two_turn_pause_is_below_the_minimum():
    assert NP.stretches(wish_loop(2)) == []
    assert len(NP.stretches(wish_loop(3))) == 1


def test_a_trainer_full_restore_breaks_a_stretch():
    lines = list(START)
    for t in range(1, 8):
        extra = ["|-heal|p2a: ALAKAZAM|144/144|[from] item: Full Restore"] if t == 4 else []
        lines += turn(t, *extra, *hit_me(100), "|move|p1a: GARDEVOIR|Wish|p1a: GARDEVOIR")
    s = NP.stretches(lines + ["|turn|8"])
    assert [(x["first_turn"], x["length"]) for x in s] == [(1, 3), (5, 3)]


def test_a_trainer_switch_ends_a_stretch():
    lines = list(START)
    for t in range(1, 7):
        extra = ["|switch|p2a: GALLADE|Gallade, L60|166/166"] if t == 4 else []
        lines += turn(t, *extra, *hit_me(100), "|move|p1a: GARDEVOIR|Wish|p1a: GARDEVOIR")
    s = NP.stretches(lines + ["|turn|7"])
    assert [(x["first_turn"], x["length"], x["trainer_active"]) for x in s] == [(1, 3, "ALAKAZAM"), (4, 3, "GALLADE")]


def test_split_duplicates_do_not_double_count_and_status_or_unboost_is_progress():
    lines = list(START)
    for t in range(1, 6):
        lines += turn(t, "|split|p1", *hit_me(100), *hit_me(100), "|move|p1a: GARDEVOIR|Wish|p1a: GARDEVOIR")
    assert len(NP.stretches(lines + ["|turn|6"])) == 1
    for prog in ("|-status|p2a: ALAKAZAM|par", "|-unboost|p2a: ALAKAZAM|spa|1", "|-sidestart|p2: Lucian|move: Stealth Rock",
                 "|faint|p2a: ALAKAZAM", "|-enditem|p2a: ALAKAZAM|Sitrus Berry|[eat]"):
        lines = list(START)
        for t in range(1, 6):
            lines += turn(t, *hit_me(100), "|move|p1a: GARDEVOIR|Wish|p1a: GARDEVOIR", *([prog] if t == 3 else []))
        assert [x["length"] for x in NP.stretches(lines + ["|turn|6"])] == [], prog  # 2 + 2 turns around it


def test_reduce_side_is_deterministic_and_sums():
    logs = [[wish_loop(5), wish_loop(4)], [wish_loop(2)]]
    trainers = [["lucian", "cynthia"], ["lucian"]]
    a = NP.reduce_side(logs, trainers)
    assert a == NP.reduce_side(logs, trainers)
    assert a["min_len"] == 3 and a["stretches"] == 2 and a["turns"] == 9
    assert a["by_matchup"][0] == ["lucian", "GARDEVOIR", "ALAKAZAM", 1, 5]
