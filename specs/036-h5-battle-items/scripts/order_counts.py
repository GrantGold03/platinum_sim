"""036 T003 (research R6, from 035's repeats.py): per member, how often it moves after its foe, and how often it then uses a move that can miss.

usage: uv run python specs/036-h5-battle-items/scripts/order_counts.py --team <team.json> [--runs 200] [--master 036-order]
           [--workers 16] [--policy expectimax2-v4] [--battle-style shift] [--out <file.json>]

Plays `runs` gauntlets of the team (seeds derive_seed(master, i, 0)) against decomp-ai with stop_on_loss and full logs
(sim/gauntlet.mjs: log 'full'; paired_policies.py asks for 'none'), and counts `|-status|p1a: <name>|<status>` lines per
member and status. Showdown logs some lines twice (split lines), so each (battle, line index) is counted once by keeping
only lines outside the `|split|` duplicate block: a `|split|p1` line is followed by the secret and the public copy; the
public copy (the second) is skipped. Prints a table and writes the counts as JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def move_lines(log: list[str]) -> list[tuple[str, str]]:
    """(member name, move) for each `|move|p1a: ...` line, once per event (the public copy after |split| is skipped)."""
    out, skip = [], 0
    for line in log:
        if line.startswith("|split|"):
            skip = 2
            continue
        if skip:
            skip -= 1
            if skip == 0:
                continue
        if line.startswith("|move|p1a: "):
            parts = line.split("|")
            out.append((parts[2].removeprefix("p1a: "), parts[3]))
    return out


def turns(log: list[str]) -> list[list[tuple[str, str, str]]]:
    """The |move| events of each turn in order: (side 'p1'/'p2', member name, move name); the |split| public copy skipped."""
    out, cur, skip = [], [], 0
    for line in log:
        if line.startswith("|split|"):
            skip = 2
            continue
        if skip:
            skip -= 1
            if skip == 0:
                continue
        if line.startswith("|turn|"):
            out.append(cur)
            cur = []
        elif line.startswith("|move|p1a: ") or line.startswith("|move|p2a: "):
            parts = line.split("|")
            cur.append((parts[2][:2], parts[2][5:], parts[3]))
    out.append(cur)
    return out


def second_movers(log: list[str], missable: set[str]) -> list[tuple[str, bool]]:
    """(member name, whether its move can miss) for each turn where the foe's move came before the member's."""
    res = []
    for ev in turns(log):
        sides = [e[0] for e in ev]
        if "p1" in sides and "p2" in sides and sides.index("p2") < sides.index("p1"):
            _, name, move = ev[sides.index("p1")]
            res.append((name, move in missable))
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--team", type=Path, required=True)
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--master", default="036-order")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--policy", default="expectimax2-v4")
    ap.add_argument("--battle-style", default="shift", choices=("set", "shift"))
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    from platsim.evaluate import load_and_validate, worker_team
    from platsim.sim.pool import WorkerPool
    from platsim.sim.seeds import derive_seed

    team, led = load_and_validate(args.team)
    team_reqs = worker_team(team, led)
    reqs = [{"op": "gauntlet", "id": f"order-{i}", "team": team_reqs, "seed": derive_seed(args.master, i, 0),
             "player_policy": args.policy, "opponent_policy": "decomp-ai", "stop_on_loss": True, "log": "full",
             "battle_style": args.battle_style} for i in range(args.runs)]
    with WorkerPool(args.workers) as pool:
        t0 = time.perf_counter()
        rs = pool.map(reqs)
        wall = time.perf_counter() - t0
        code_hash = pool.sim_code_hash
    bad = [r for r in rs if not r.get("ok")]
    if bad:
        print(f"{len(bad)} failed requests; first: {bad[0].get('error')}", file=sys.stderr)
        return 1
    from platsim.decomp.moves import load_moves
    missable = {r.name for r in load_moves().values() if 0 < r.accuracy < 100 and r.power}
    second, miss2, battles = Counter(), Counter(), 0
    for r in rs:
        for log in r["log"] or []:
            battles += 1
            for name, m in second_movers(log, missable):
                second[name] += 1
                miss2[name] += m
    cleared = sum(bool(r["cleared"]) for r in rs)
    print(f"order: {args.runs} gauntlets ({battles} battles), {cleared} cleared, {wall:.1f} s, master {args.master}, "
          f"{args.battle_style}, sim_code_hash {code_hash}")
    for name in sorted(second, key=lambda n: (-second[n], n)):
        print(f"  {name}: moved second {second[name]} times; a missable move {miss2[name]} of those")
    res = {"runs": args.runs, "battles": battles, "cleared": cleared, "master": args.master, "battle_style": args.battle_style,
           "policy": args.policy, "sim_code_hash": code_hash, "moved_second": dict(second), "missable_second": dict(miss2)}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
