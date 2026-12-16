"""051: the no-progress count (spec FR-001 to FR-003; research R4). Pure functions over Showdown protocol lines.

A turn (from one `|turn|` line to the next, or to the log's end) is counted only if the player acted in it (a `p1a` move,
switch or `cant`). It makes progress when the trainer's side shows any of: HP lost (`-damage` on `p2a`), a status (`-status`),
a lowered stat (`-unboost`), a hazard on its side (`-sidestart` on `p2`), a faint, an item spent (`-enditem`, or any `[from] item:`
line on `p2a` other than a held item that heals without being used up). A stretch is a run of at least `min_len` counted turns
without progress, with the trainer's active the same Pokemon (a trainer switch or drag ends it).
"""
from __future__ import annotations

from collections import defaultdict

MIN_LEN = 3
# held items whose heal is not an item being spent (Leftovers every turn would otherwise read as progress)
HELD_HEALS = {"Leftovers", "Black Sludge", "Shell Bell"}


def _name(field: str) -> str:
    return field.split(": ", 1)[1] if ": " in field else field


def _progress(parts: list[str]) -> bool:
    tag = parts[1] if len(parts) > 1 else ""
    who = parts[2] if len(parts) > 2 else ""
    if tag == "-sidestart" and who.startswith("p2"):
        return True
    if not who.startswith("p2a"):
        return False
    if tag in ("-damage", "-status", "-unboost", "faint", "-enditem"):
        return True
    for p in parts[3:]:
        if p.startswith("[from] item: ") and p[len("[from] item: "):] not in HELD_HEALS:
            return True
    return False


def stretches(lines: list[str], min_len: int = MIN_LEN) -> list[dict]:
    """The no-progress stretches of one battle's log."""
    p1 = p2 = None
    out: list[dict] = []
    cur: dict | None = None
    turn = None  # the open turn: {"n", "p1", "p2_start", "acted", "progress", "p2_switched", "actions"}

    def close(t: dict | None) -> None:
        nonlocal cur
        if t is None or not t["acted"]:
            return
        if t["progress"] or t["p2_switched"] or (cur is not None and cur["trainer_active"] != p2):
            if cur is not None and cur["length"] >= min_len:
                out.append(cur)
            cur = None
        if t["progress"]:
            return
        if cur is None:
            cur = {"first_turn": t["n"], "length": 0, "player_active": t["p1"], "trainer_active": p2, "actions": []}
        cur["length"] += 1
        cur["actions"].append("+".join(t["actions"]) if t["actions"] else "-")

    prev = None
    for line in lines:
        if line == prev:  # |split| sections repeat a line; one copy counts
            continue
        prev = line
        parts = line.split("|")
        if len(parts) < 2:
            continue
        tag = parts[1]
        if tag == "turn":
            close(turn)
            turn = {"n": int(parts[2]), "p1": p1, "acted": False, "progress": False, "p2_switched": False, "actions": []}
            continue
        who = parts[2] if len(parts) > 2 else ""
        if tag in ("switch", "drag", "replace"):
            if who.startswith("p1a"):
                p1 = _name(who)
                if turn is not None:
                    turn["acted"] = True
                    turn["actions"].append(f"switch>{p1}")
            elif who.startswith("p2a"):
                p2 = _name(who)
                if turn is not None:
                    turn["p2_switched"] = True
            continue
        if turn is None:
            continue
        if tag == "move" and who.startswith("p1a"):
            turn["acted"] = True
            turn["actions"].append(parts[3])
        elif tag == "cant" and who.startswith("p1a"):
            turn["acted"] = True
            turn["actions"].append("cant")
        if _progress(parts):
            turn["progress"] = True
    close(turn)
    if cur is not None and cur["length"] >= min_len:
        out.append(cur)
    return out


def reduce_side(logs: list[list[list[str]]], trainers: list[list[str]], min_len: int = MIN_LEN) -> dict:
    """The `noprog` block for one side: logs[g][b] is battle b of gauntlet g, trainers[g][b] its trainer."""
    n_str = n_turns = 0
    by: dict[tuple, list[int]] = defaultdict(lambda: [0, 0])
    for g, battles in enumerate(logs):
        for b, lines in enumerate(battles):
            for s in stretches(lines, min_len):
                n_str += 1
                n_turns += s["length"]
                k = (trainers[g][b], s["player_active"] or "-", s["trainer_active"] or "-")
                by[k][0] += 1
                by[k][1] += s["length"]
    top = sorted(by.items(), key=lambda kv: (-kv[1][1], kv[0]))[:10]
    return {"min_len": min_len, "stretches": n_str, "turns": n_turns, "by_matchup": [[*k, v[0], v[1]] for k, v in top]}
