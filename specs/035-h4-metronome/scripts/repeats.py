"""035 T003 (research R7, from 033's exposure.py): which member of a team repeats its previous move most often in battle.

usage: uv run python specs/035-h4-metronome/scripts/repeats.py --team <team.json> [--runs 200] [--master 035-repeats]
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


def repeats(log: list[str]) -> list[str]:
    """Names of members whose move repeats the move they used just before (in this battle); a switch-in does not reset here
    (the count resets in the game; this measures how often a member repeats, which is what Metronome rewards)."""
    last, out = {}, []
    for name, move in move_lines(log):
        if last.get(name) == move:
            out.append(name)
        last[name] = move
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--team", type=Path, required=True)
    ap.add_argument("--runs", type=int, default=200)
    ap.add_argument("--master", default="035-repeats")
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
    reqs = [{"op": "gauntlet", "id": f"repeats-{i}", "team": team_reqs, "seed": derive_seed(args.master, i, 0),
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
    per_member, uses, battles = Counter(), Counter(), 0
    for r in rs:
        for log in r["log"] or []:
            battles += 1
            for name, _ in move_lines(log):
                uses[name] += 1
            for name in repeats(log):
                per_member[name] += 1
    cleared = sum(bool(r["cleared"]) for r in rs)
    print(f"repeats: {args.runs} gauntlets ({battles} battles), {cleared} cleared, {wall:.1f} s, master {args.master}, "
          f"{args.battle_style}, sim_code_hash {code_hash}")
    for name in sorted(uses, key=lambda n: (-per_member[n], n)):
        print(f"  {name}: {per_member[name]} repeats of {uses[name]} uses")
    res = {"runs": args.runs, "battles": battles, "cleared": cleared, "master": args.master, "battle_style": args.battle_style,
           "policy": args.policy, "sim_code_hash": code_hash, "repeats": dict(per_member), "uses": dict(uses)}
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
