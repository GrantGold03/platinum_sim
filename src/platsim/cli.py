"""platsim command line (contracts/cli.md). Each subcommand registers itself in `_SUBCOMMANDS`."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path

from platsim.pins import PinError


_LEGALITY_HELP = {
    "allow_egg_moves": "allow egg moves (Day-Care breeding with a father that knows the move)",
    "allow_trade_evolutions": "allow trade evolutions (need a second cartridge; an item-trade evolution's held item "
                              "must be obtainable and is used up)",
    "allow_post_game_pokemon": "allow pokemon obtainable only after the Champion (including National Dex encounters)",
    "allow_post_game_items": "allow items, TMs and move tutors obtainable only after the Champion",
    "allow_unobtainable_pokemon": "allow Pokémon unobtainable in one Platinum game (other cartridges, events, none, "
                                  "or a second starter / the other fossil)",
}


def _add_legality_flags(p: argparse.ArgumentParser) -> None:
    """Optional legality rules, one `--allow-...` flag per LegalityOptions field; all off by default."""
    import dataclasses

    from platsim.legality.models import LegalityOptions

    for f in dataclasses.fields(LegalityOptions):
        p.add_argument("--" + f.name.replace("_", "-"), action="store_true",
                       help=_LEGALITY_HELP.get(f.name, f.name.replace("_", " ")) + "; default off")


def _hm_arg(value: str) -> str:
    from platsim.legality.movesources import hm_key

    try:
        return hm_key(value)
    except KeyError as e:
        raise argparse.ArgumentTypeError(str(e.args[0])) from None


def _add_hm_flags(p: argparse.ArgumentParser) -> None:
    """006: --require-hm NAME (repeatable): the HM must be in some member's final moveset."""
    p.add_argument("--require-hm", dest="require_hm", action="append", type=_hm_arg, default=[], metavar="HM",
                   help="require this HM in some member's final moveset (cut, fly, surf, strength, defog, rock_smash, "
                        "waterfall, rock_climb; repeatable); default none")


def _legality(args: argparse.Namespace):
    import dataclasses

    from platsim.legality.models import LegalityOptions

    return LegalityOptions(**{f.name: bool(getattr(args, f.name, False)) for f in dataclasses.fields(LegalityOptions)})


def _add_extract(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("extract", help="extract game data from the decomp into data/generated/")
    p.add_argument("--check", action="store_true",
                   help="regenerate in memory and exit 1 if data/generated differs")
    p.add_argument("--out", type=Path, default=None,
                   help="output directory (default: data/generated)")

    def run(args: argparse.Namespace) -> int:
        from platsim import extract

        return extract.main(check_only=args.check, out_dir=args.out or extract.DEFAULT_OUT)

    p.set_defaults(func=run)


def _add_divergences(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("divergences",
                       help="regenerate the Showdown-vs-decomp divergence ledger data/divergences.json")
    p.add_argument("--check", action="store_true",
                   help="regenerate in memory and exit 1 if the ledger file differs")
    p.add_argument("--out", type=Path, default=None, help="ledger path (default: data/divergences.json)")
    p.add_argument("--dump", type=Path, default=None,
                   help="use this sim/dump_dex.mjs output instead of running node")
    p.add_argument("--ledger", type=Path, default=None,
                   help="only validate an existing ledger file (exit 1 if an entry lacks a resolution)")

    def run(args: argparse.Namespace) -> int:
        from platsim.divergence import compare

        return compare.main(args.out or compare.LEDGER_PATH, dump_path=args.dump,
                            ledger_in=args.ledger, check_only=args.check)

    p.set_defaults(func=run)


def _add_validate(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("validate", help="legality check of a team (FR-003..FR-008c); exit 2 if illegal")
    p.add_argument("team", type=Path, help="team file: JSON (TeamCandidate / {'team': [...]}) or Showdown export text")
    p.add_argument("--json", action="store_true", help="print the violations as JSON")
    _add_legality_flags(p)
    _add_hm_flags(p)

    def run(args: argparse.Namespace) -> int:
        import json

        from platsim.legality.validator import format_violations, validate

        if not args.team.is_file():
            print(f"platsim validate: no such file: {args.team}", file=sys.stderr)
            return 1
        try:
            violations = validate(str(args.team), options=_legality(args), required_hms=tuple(args.require_hm))
        except (ValueError, KeyError) as e:
            print(f"platsim validate: cannot read {args.team}: {e}", file=sys.stderr)
            return 1
        opts = _legality(args)
        if not args.json:
            print("legality options: " + ", ".join(f"{k}={'on' if v else 'off'}" for k, v in opts.to_dict().items()))
        if args.json:
            print(json.dumps({"team": str(args.team), "legal": not violations,
                              "legality_options": _legality(args).to_dict(),
                              "violations": [v.to_dict() for v in violations]}, indent=2))
        elif violations:
            print(format_violations(violations))
            print(f"{args.team}: ILLEGAL - {len(violations)} violation(s)")
        else:
            print(f"{args.team}: legal (no violations)")
        return 2 if violations else 0

    p.set_defaults(func=run)


def _add_evaluate(sub: argparse._SubParsersAction) -> None:
    from platsim.budget import DEFAULT_PRESET, PRESETS

    p = sub.add_parser("evaluate", help="battle-test a fixed team (User Story 2); exit 2 if the team is illegal")
    p.add_argument("team", type=Path, help="team file: JSON (TeamCandidate / {'team': [...]}) or Showdown export text")
    p.add_argument("--runs", type=int, default=2000,
                   help="minimum full gauntlets (default 2000); more are added until the budget CI target is met")
    p.add_argument("--seed", default="0", help="master seed (any string; default '0')")
    p.add_argument("--workers", type=int, default=None, help="worker processes (default: CPU count)")
    from platsim.evaluate import DEFAULT_PLAYER_POLICY

    p.add_argument("--player-policy", default=DEFAULT_PLAYER_POLICY, help=f"player policy (default {DEFAULT_PLAYER_POLICY})")
    p.add_argument("--budget", choices=sorted(PRESETS), default=DEFAULT_PRESET,
                   help="budget preset (research R8): CI target for the gauntlet and Cynthia (default standard)")
    p.add_argument("--min-clear", type=float, default=0.75, help="qualification threshold (default 0.75, FR-015)")
    p.add_argument("--max-runs", type=int, default=20000, help="cap on runs when extending to the CI target")
    p.add_argument("--out", type=Path, default=None, help="output directory (default runs/evaluate-<time>-<hash>/)")
    from platsim.sampling import DEFAULT_FLOOR, DEFAULT_SAMPLING

    p.add_argument("--sampling", choices=("full", "adaptive"), default=DEFAULT_SAMPLING,
                   help=f"adaptive (default since feature 021: full gauntlets until the Elite Four is proven, then "
                        f"Cynthia-only runs from banked states) or full (every run a full gauntlet, the reference); default {DEFAULT_SAMPLING}")
    p.add_argument("--floor", type=float, default=DEFAULT_FLOOR,
                   help=f"adaptive only: Wilson 95%% lower bound each Elite Four member must reach (default {DEFAULT_FLOOR}; 0.9 to 1.0)")
    from platsim.battle_style import BATTLE_STYLES, DEFAULT_BATTLE_STYLE

    p.add_argument("--battle-style", choices=BATTLE_STYLES, default=DEFAULT_BATTLE_STYLE,
                   help=f"shift (the game's default: after a KO the trainer's next Pokemon is named and the player may switch "
                        f"for free) or set (Showdown's behaviour); default {DEFAULT_BATTLE_STYLE} (feature 023)")
    _add_legality_flags(p)
    _add_hm_flags(p)

    def run(args: argparse.Namespace) -> int:
        from platsim.evaluate import InvalidTeamInput, UsageError, evaluate, summary_text
        from platsim.legality.validator import format_violations

        if not args.team.is_file():
            print(f"platsim evaluate: no such file: {args.team}", file=sys.stderr)
            return 2
        try:
            report, paths = evaluate(args.team, runs=args.runs, seed=args.seed, workers=args.workers,
                                     player_policy=args.player_policy, budget=args.budget, threshold=args.min_clear,
                                     max_runs=args.max_runs, out_dir=args.out, legality=_legality(args),
                                     required_hms=tuple(args.require_hm), sampling=args.sampling, floor=args.floor,
                                     battle_style=args.battle_style)
        except InvalidTeamInput as e:
            if e.violations:
                print(format_violations(e.violations), file=sys.stderr)
            print(f"platsim evaluate: {e}", file=sys.stderr)
            return 2
        except UsageError as e:
            print(f"platsim evaluate: {e}", file=sys.stderr)
            return 2
        print(summary_text(report))
        for kind, path in paths.items():
            print(f"{kind}: {path}")
        return 0

    p.set_defaults(func=run)


def _add_optimize(sub: argparse._SubParsersAction) -> None:
    from platsim.budget import DEFAULT_PRESET, PRESETS

    p = sub.add_parser("optimize", help="optimize six species for the lowest average level after Cynthia (User Story 1)")
    p.add_argument("species", nargs="+", help="six species (display names or keys, e.g. Garchomp / garchomp)")
    p.add_argument("--min-clear", type=float, default=0.75, help="required full-gauntlet clear rate (default 0.75, FR-015)")
    p.add_argument("--seed", default="default", help="master seed (any string; default 'default')")
    p.add_argument("--workers", type=int, default=None, help="worker processes (default: CPU count; never changes results)")
    p.add_argument("--budget", choices=sorted(PRESETS), default=DEFAULT_PRESET,
                   help="simulation budget preset (research R8; 'quick' is for testing and never qualifies)")
    p.add_argument("--out", type=Path, default=None,
                   help="output directory (default runs/optimize-<hash of the request>/; re-running resumes from its state.json)")
    p.add_argument("--force-new", action="store_true",
                   help="start over even if --out holds a checkpoint (it is moved to superseded-N/); needed when the "
                        "checkpoint was made by different code or data, which is never resumed")
    from platsim.evaluate import DEFAULT_PLAYER_POLICY

    from platsim.optimizer.api import OptimizeRequest as _OR
    from platsim.sampling import DEFAULT_FLOOR as _FLOOR

    p.add_argument("--sampling", choices=("full", "adaptive"), default=_OR.sampling,
                   help=f"the confirmation stage's sampling (feature 022): full (the reference) or adaptive (feature 021's "
                        f"method; the level search and setup check keep full gauntlets); default {_OR.sampling}")
    p.add_argument("--floor", type=float, default=_FLOOR,
                   help=f"adaptive only: Wilson 95%% lower bound each Elite Four member must reach (default {_FLOOR}; 0.9 to 1.0)")
    p.add_argument("--player-policy", default=DEFAULT_PLAYER_POLICY,
                   help=f"strong player for the level search, setup check and confirmation (default {DEFAULT_PLAYER_POLICY}); "
                        "the screening stages keep greedy-v1 (018)")
    p.add_argument("--battle-style", choices=("set", "shift"), default=_OR.battle_style,
                   help=f"battle style of every stage's battles (feature 023): shift (the game's default) or set "
                        f"(Showdown's behaviour); default {_OR.battle_style}")
    p.add_argument("--no-status-offers", dest="status_offers", action="store_false",
                   help="turn off feature 043's role-based status-move offers and role check (the optimizer as before 043: "
                        "the setup check only)")
    p.add_argument("--no-field-offers", dest="field_offers", action="store_false",
                   help="turn off feature 044a's field-effect offers (weather moves with their rocks, Reflect / Light Screen with "
                        "Light Clay) and the role check's field phase (the optimizer as after 043)")
    p.add_argument("--no-heal-offers", dest="heal_offers", action="store_false",
                   help="turn off feature 045's drain, heal and sleep-set offers (Leech Seed, Ingrain, Aqua Ring, Wish; Dream "
                        "Eater beside the member's own sleep move; Big Root) and the role check's heal phase (the optimizer as "
                        "after 044a)")
    _add_legality_flags(p)
    _add_hm_flags(p)

    def run(args: argparse.Namespace) -> int:
        from platsim.optimizer.api import InvalidRequest, run_optimization

        if len(args.species) != 6:
            print(f"platsim optimize: exactly 6 species are required, got {len(args.species)}", file=sys.stderr)
            return 2
        req = optimize_request(args)
        try:
            res = run_optimization(req)
        except InvalidRequest as e:
            for name, why in e.reasons.items():
                print(f"  {name}: {why}", file=sys.stderr)
            print(f"platsim optimize: {e}", file=sys.stderr)
            return 2
        from platsim.report.json_report import EvaluationReport

        rep = EvaluationReport.from_json((res.out_dir / "result.json").read_text(encoding="utf-8"))
        if rep.no_qualifying is not None:
            nq = rep.no_qualifying
            print(f"{nq.message}: best clear rate {nq.best_clear_rate:.4f} [{nq.best_clear_ci95[0]:.4f}, "
                  f"{nq.best_clear_ci95[1]:.4f}] over {nq.best_n_runs} runs at start levels {nq.best_levels}")
        else:
            from platsim.evaluate import summary_text

            print("start levels " + " / ".join(f"{b.species} {b.start_level}" for b in rep.team.builds))
            print(summary_text(rep))
        for name in ("result.json", "result.xlsx", "result.csv", "team.txt", "state.json"):
            print(f"{name}: {res.out_dir / name}")
        return 0

    p.set_defaults(func=run)


def optimize_request(args: argparse.Namespace):
    """The OptimizeRequest for parsed `optimize` arguments (018: exposed for tests; includes --player-policy)."""
    from platsim.optimizer.api import OptimizeRequest

    return OptimizeRequest(species=tuple(args.species), min_clear=args.min_clear, seed=args.seed,
                          budget=args.budget, workers=args.workers, out_dir=args.out,
                          force_new=args.force_new, legality=_legality(args),
                          required_hms=tuple(args.require_hm), player_policy=args.player_policy,
                          sampling=args.sampling, floor=args.floor, battle_style=args.battle_style,
                          status_offers=getattr(args, "status_offers", True),
                          field_offers=getattr(args, "field_offers", True),
                          heal_offers=getattr(args, "heal_offers", True))


# serve, explain and report are appended below, each after its _add_* function.
_SUBCOMMANDS: list[Callable[[argparse._SubParsersAction], None]] = [_add_extract, _add_divergences, _add_validate,
                                                                 _add_evaluate, _add_optimize]


def _add_serve(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("serve", help="local web page and HTTP API (contracts/http-api.md); binds to 127.0.0.1 only")
    p.add_argument("--port", type=int, default=8000, help="port on 127.0.0.1 (default 8000)")
    p.add_argument("--runs-dir", type=Path, default=None, help="job directory (default: runs/)")

    def run(args: argparse.Namespace) -> int:
        from platsim.web.app import DEFAULT_RUNS_DIR, serve

        return serve(port=args.port, runs_dir=args.runs_dir or DEFAULT_RUNS_DIR)

    p.set_defaults(func=run)


_SUBCOMMANDS.append(_add_serve)


def _add_explain(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("explain", help="trace a legality fact or opponent detail to the decomp (User Story 3)")
    p.add_argument("subject", help="tmNN, hmNN, species:<key>, item:<key>, move:<key>, trainer:<key>, divergence:<id>")
    p.add_argument("--json", action="store_true", help="print the explanation as JSON")
    p.add_argument("--level", type=int, default=100, help="move:<key> only: level the learners are checked at (default 100)")

    def run(args: argparse.Namespace) -> int:
        from platsim import explain

        return explain.main(args.subject, as_json=args.json, level=args.level)

    p.set_defaults(func=run)


_SUBCOMMANDS.append(_add_explain)


def _add_report(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("report", help="re-render an existing run's report (source text only; no battle is re-run)")
    p.add_argument("--rerender", type=Path, required=True, metavar="RUN_DIR",
                   help="run directory holding result.json; its files are never modified")
    p.add_argument("--out", type=Path, default=None, help="output directory (default <RUN_DIR>-rerendered; must not exist "
                   "with report files in it)")

    def run(args: argparse.Namespace) -> int:
        from platsim.legality.movesources import NoNamedSource
        from platsim.report.rerender import RerenderError, rerender

        try:
            _rep, paths, changes = rerender(args.rerender, args.out)
        except (RerenderError, NoNamedSource) as e:
            print(f"platsim report: {e}", file=sys.stderr)
            return 2
        print(f"re-rendered {args.rerender} ({len(changes)} source change(s); battle numbers unchanged)")
        for c in changes:
            print(f"  {c}")
        for kind, path in paths.items():
            print(f"{kind}: {path}")
        return 0

    p.set_defaults(func=run)


_SUBCOMMANDS.append(_add_report)


def _add_bench(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("bench", help="time the battle player on the fixed seed set, single process and worker pool "
                                     "(feature 015; exit 1 if the two result digests differ)")
    from platsim.evaluate import DEFAULT_PLAYER_POLICY

    p.add_argument("--policy", default=DEFAULT_PLAYER_POLICY, help=f"player policy name (default {DEFAULT_PLAYER_POLICY})")
    p.add_argument("--n", type=int, default=20, help="gauntlets per team (default 20)")
    p.add_argument("--block", default="a", help="seed block: seeds prof-<block>-<team>-<i> (default a)")
    p.add_argument("--teams", type=lambda s: [t for t in s.split(",") if t], default=["bench", "ref"],
                   help="comma list of fixture teams: bench (policy_benchmark_team) and/or ref (reference_team)")
    p.add_argument("--trainers", type=lambda s: [t for t in s.split(",") if t], default=None,
                   help="comma list of trainers (default: all five League trainers)")
    p.add_argument("--workers", type=int, default=None, help="pool size (default: CPU count)")
    p.add_argument("--no-single", action="store_true", help="skip the single-process run (pool timing only)")
    p.add_argument("--json", action="store_true", help="print the merged JSON report instead of a table")

    def run(args: argparse.Namespace) -> int:
        from platsim.bench import run as bench_run

        return bench_run(args)

    p.set_defaults(func=run)


_SUBCOMMANDS.append(_add_bench)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="platsim")
    sub = parser.add_subparsers(dest="command", required=True)
    for add in _SUBCOMMANDS:
        add(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except PinError as e:
        print(f"platsim: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
