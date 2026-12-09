"""Optimizer orchestration (T065; spec User Story 1, FR-015-FR-019, SC-001-SC-004; research.md R8).

`run_optimization(OptimizeRequest, progress) -> OptimizeResult` (the interface in optimizer/api.py).

OBJECTIVE (stated in every result, Constitution IV): among teams whose full-gauntlet clear rate meets
the threshold (FR-015), minimise the expected average level of the six members after the Champion is
defeated, with final level gap <= 10 (FR-016).

Stages (each checkpointed in <out>/state.json; a re-run with the same request resumes from it, only if the
code fingerprint matches - see _State; `--force-new` starts over)
-------------------------------------------------------------------------------------------------
0. resolve: species names -> SPECIES_* (candidates.resolve_species; InvalidRequest = CLI exit 2).
1. prune / candidates (candidates.py, allocation.py, resources.py): source variants, legal move pools,
   dominance pruning, movesets by marginal coverage, held items; contested single-copy TMs and items
   allocated across the team by coverage gained (026) so the offered sets are buildable; team-wide copy
   limits still enforced (resources.repair falls back to the member's next-best set as the safety net).
   Pass A uses move legality at Lv 100 to build a calibration baseline.
2. calibrate (greedy-v1): the lowest uniform level U_g at which the baseline clears >= 50% with
   greedy-v1 (bisection; `rounds[0]` runs per point; seeds derive_seed(f"{seed}|calibrate", i, 0)),
   so the screen is run where candidates differ. Pass B then rebuilds the candidates with move legality
   at ref = U_g - 5 (heuristic: the strong player needs fewer levels than greedy-v1, R7, and the level
   search will go below U_g; moves are kept legal there). Screening vector: max(U_g, member minimum).
3. ability_screen (abilities.choose_ability, T060, greedy-v1, FR-008c) on the pass-B baseline, per
   member; the result applies to every candidate with that member's source variant. A finalist member
   whose variant was not tested is screened again on the finalist team.
4. screen (screen.py, greedy-v1): successive halving over up to N_CANDIDATES teams = the baseline,
   every single-member variation (moveset x item x source variant), then seeded random combinations;
   rounds and the top-third rule from the budget preset; finalists = best two.
5. level_search (levels.py; the strong player `req.player_policy`, default expectimax2-v4 since 018): bisection on the
   uniform level, then the setup check, then the balanced per-member descent; each point PASS/FAIL by the sequential rule
   in levels.py.
   setup check (the strong player): for each member with a modelled setup moveset (candidates.py step 6),
   the team with that set vs the current team at the bisection levels, `ability_screen` paired runs
   (seeds derive_seed(f"{seed}|setup", i, 0)), McNemar exact; adopted only if significantly better
   (alpha 0.05), otherwise the attack set is kept (FR-019: not "better" without support).
   043 role check (default; `--no-status-offers` restores the setup check above): each member's role sets
   (candidates.py, roles), in shape order, at most 2 for an Attacker (its setup set counts, one fixed batch as above)
   and 3 for a Bulky attacker or Support member; every other role set by a sequential test: batches of `ability_screen`
   runs (batch b on seeds i in [b*N, (b+1)*N)), at most 4, adopted at McNemar exact p < 0.05 with the set ahead, stopped
   at p >= 0.5 or when not ahead; a set the copies left cannot build is skipped (not counted); a member stops at its first
   adoption; the held item by research R7 (specs/043-role-status-offers).
   044a field phase (default; `--no-field-offers` restores 043's role check): after the role sets, on the team they leave,
   by the same sequential test, seeds and outcome cache (specs/044-field-effect-offers, research R5, R6): the weathers in
   order of their scoring value (candidates.field_plan), each on up to two setters, each played as a weather team (the
   setter's weather set with its rock, every teammate's attacks re-ranked under the weather, status moves and items kept by
   R7); the second setter on top of the first when the first was adopted; once a weather is adopted the others are
   skipped; then one screen setter (Reflect, Light Screen or both with Light Clay). Members adopted among the role sets are
   not field setters; unbuildable teams are skipped and the next-placed member takes the place. Every entry, skip and
   teammate change is recorded with the role check's entries.
   045 heal phase (default; `--no-heal-offers` restores 044a's role check): last, on the team the earlier phases leave, by the
   same test, seeds and cache (specs/045-drain-heal-offers, research R3 to R6): each member's best heal set (Leech Seed,
   Ingrain, Aqua Ring or Wish) or sleep set (its own sleep move and Dream Eater), built on its current set (status moves kept,
   the remaining slots its best attacks, under the adopted weather if any; at least two attacks; the added move exempt from
   the role bound), the members in order of the set's score; Big Root to a set the game raises while no other member holds
   it, else 043's item rule without Big Root. Each member is tested once; skips are recorded.
6. confirm (evaluate.evaluate_team, the `platsim evaluate` path): the winner at its final levels,
   `confirm_min` runs of the strong player; a preset with a CI target (`ci_half_width`) runs more until the target is met and
   while the CI straddles the threshold (the straddle extension capped at the preset's `borderline_max_runs`), up
   to max(DEFAULT_MAX_RUNS, 4 x confirm_min) runs in all; Cynthia top-up (T057); loss causes.
   If the confirmed rate misses the threshold or is borderline, every start level is raised by 1; if
   only the final gap (> 10) fails, the lowest members are raised by 1; the confirm is repeated at most
   MAX_CONFIRM_BUMPS times; then "no qualifying team". The runner-up is played on the SAME seeds at the same levels (raised to its floors if needed)
   and compared by McNemar exact (FR-019). It replaces the winner only if significantly better AND it
   passes the same confirm checks; otherwise the comparison is reported (possibly "indistinguishable").
7. report: the independent validator runs on the final team (any violation is a hard error,
   Constitution III); result.json / result.xlsx / result.csv / team.txt via report.write_all.

Determinism (SC-004): every stage consumes worker results in request order and stops at the first index
that meets its rule; every seed is derived from the request seed; result.json contains no wall-clock
time or path. So identical requests give identical results for any worker count. Timings go to
state.json only.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

from platsim import pins, version
from platsim.budget import get_preset
from platsim.evaluate import DEFAULT_PLAYER_POLICY
from platsim.legality import movesources as MS
from platsim.optimizer import candidates as C
from platsim.optimizer import resources as R
from platsim.optimizer.api import InvalidRequest, OptimizeRequest, OptimizeResult, Progress, ProgressCallback
from platsim.optimizer.levels import LevelSearch, Point, team_key
from platsim.optimizer.screen import ScreenResult, successive_halving
from platsim.sim.seeds import SCHEME, derive_seed
from platsim.stats import mcnemar_exact, mcnemar_exact_p, wilson_ci
from platsim.report.provenance import member_defaults_block

STATE_VERSION = 3  # 2: balanced descent (levels.py); 3: strong player expectimax2-v2 (a v1 state is not resumed)
CALIBRATION_TARGET = 0.5
REF_MARGIN = 5
N_CANDIDATES = 81
MAX_CONFIRM_BUMPS = 2
# 018: the strong player is the request's `player_policy` (default platsim.evaluate.DEFAULT_PLAYER_POLICY).
SCREEN_POLICY = "greedy-v1"
OPPONENT = "decomp-ai"


def _log(msg: str) -> None:
    print(f"platsim optimize: {msg}", file=sys.stderr, flush=True)


def job_fingerprint(consts: list[str], req: OptimizeRequest) -> dict:
    fp = {"species": list(consts), "min_clear": req.min_clear, "seed": str(req.seed), "budget": req.budget,
          "legality_options": req.legality.to_dict(compact=True), "state_version": STATE_VERSION}
    if req.player_policy != DEFAULT_PLAYER_POLICY:  # 018: another strong player is another job; the default is unchanged
        fp["player_policy"] = req.player_policy
    if req.required_hms:  # 006 FR-009: only when set, so default fingerprints (and resume) are unchanged
        fp["required_hms"] = list(req.required_hms)
    # 022: the confirmation's sampling and floor, only when non-default (same rule)
    if req.sampling != OptimizeRequest.sampling:
        fp["sampling"] = req.sampling
    if req.floor != OptimizeRequest.floor:
        fp["floor"] = req.floor
    if req.battle_style != OptimizeRequest.battle_style:  # 023: same rule
        fp["battle_style"] = req.battle_style
    if not req.status_offers:  # 043: same rule
        fp["status_offers"] = False
    if not req.field_offers:  # 044a: same rule
        fp["field_offers"] = False
    if not req.heal_offers:  # 045: same rule
        fp["heal_offers"] = False
    return fp


def default_out_dir(fp: dict) -> Path:
    h = hashlib.sha256(json.dumps(fp, sort_keys=True).encode()).hexdigest()[:12]
    return pins.REPO_ROOT / "runs" / f"optimize-{h}"


class _State:
    """<out>/state.json: the job fingerprint (request), the code fingerprint (platsim/version.py:
    sim + platsim code hashes, node/python versions, pinned commits, data hash, ledger version) and the
    stage checkpoints. A resume is refused when the job differs, or when any behaviour field of the code
    fingerprint differs (version.BEHAVIOUR_KEYS), so one result never mixes code versions. With
    `force_new` the old checkpoint and result files are moved to <out>/superseded-N/ and the job starts
    over."""

    def __init__(self, path: Path, fp: dict, code: dict, force_new: bool = False):
        self.path = path
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            problem = None
            if data.get("fingerprint") != fp:
                problem = (f"{path.parent} holds a different optimize job ({data.get('fingerprint')})")
            else:
                diff = version.fingerprint_diff(data.get("code"), code)
                if diff:
                    what = ("it records no code fingerprint (written before code versioning)" if not data.get("code")
                            else "; ".join(f"{k}: checkpoint {a!r}, now {b!r}" for k, (a, b) in diff.items()))
                    problem = (f"{path} was produced by different code/data, refusing to resume and mix versions: "
                               f"{what}")
            if problem and not force_new:
                raise InvalidRequest(f"{problem}. Re-run with --force-new to start over in this directory (the old "
                                     "checkpoint and results are moved to a superseded-N/ subdirectory), or use "
                                     "another --out.")
            if force_new:
                moved = _supersede(path.parent)
                _log(f"--force-new: previous checkpoint and results moved to {moved}")
            else:
                self.data = data
                if any(data["code"].get(k) != code.get(k) for k in ("repo_commit", "repo_dirty")):
                    _log(f"note: repo commit/dirty state differs from the checkpoint ({data['code'].get('repo_commit')}, "
                         f"dirty={data['code'].get('repo_dirty')}); code hashes match, resuming")
                _log(f"resuming from {path} (stages done: {sorted(self.data.get('stages', {}))})")
                return
        self.data = {"fingerprint": fp, "code": code, "stages": {}, "level_points": {}, "timing": {}}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".json.part")
        tmp.write_text(json.dumps(self.data, indent=1, sort_keys=True), encoding="utf-8")
        os.replace(tmp, self.path)

    def stage(self, name: str):
        return self.data["stages"].get(name)

    def done(self, name: str, value, seconds: float | None = None) -> None:
        self.data["stages"][name] = value
        if seconds is not None:
            self.data["timing"][name] = round(seconds, 1)
        self.save()


def _supersede(out: Path) -> Path:
    """Move state.json and the result files of `out` into a fresh out/superseded-N/ (nothing is deleted)."""
    n = 1
    while (out / f"superseded-{n}").exists():
        n += 1
    dest = out / f"superseded-{n}"
    dest.mkdir(parents=True)
    for name in ("state.json", "result.json", "result.xlsx", "result.csv", "team.txt"):
        if (out / name).exists():
            os.replace(out / name, dest / name)
    return dest


class _Progress:
    def __init__(self, cb: ProgressCallback | None):
        self.cb = cb

    def __call__(self, stage: str, runs_done: int = 0, runs_planned: int | None = None, best=None, detail: str = "",
                 **extra) -> None:
        if detail:
            _log(f"[{stage}] {detail}")
        if self.cb:
            try:
                self.cb(Progress(stage, runs_done, runs_planned, best, detail, dict(extra)))
            except Exception as e:  # noqa: BLE001 - a broken UI callback must not kill the job
                _log(f"progress callback failed: {e!r}")


# ---------------------------------------------------------------------------------------------
# helpers


def _apply_abilities(specs, abilities: dict) -> tuple:
    out = []
    for slot, s in enumerate(specs):
        a = abilities.get(f"{slot}|{s.variant}")
        if a:
            s = R.MemberSpec(s.species, s.variant, s.moves, s.item, a["ability"], a["reason"])
        else:
            s = R.MemberSpec(s.species, s.variant, s.moves, s.item, None, None)
        out.append(s)
    return tuple(out)


def _member_options(mcs: dict) -> list[tuple[str, tuple, str | None]]:
    """(variant key, moveset, item) choices of one member, the baseline first. 024: today's sets only (the movesets
    before each variant's `extras` suffix), so the screen's capped candidate list is identical to the pre-024 one."""
    out = []
    for vkey, mc in mcs.items():
        for ms in mc.movesets[:len(mc.movesets) - mc.extras]:
            for item in mc.items[ms]:
                out.append((vkey, ms, item))
    return out


EXTRA_KINDS = ("variable_power", "accuracy_item", "crit_item", "flinch_item", "choice_item", "item_deviation")  # 031: flinch_item; 034: choice_item


def _member_extra_options(mcs: dict) -> list[tuple[str, tuple[str, tuple, str | None]]]:
    """(kind, (variant key, moveset, item)) options screened beyond the cap as single-slot deviations of the baseline.
    024 (FR-006b): one per appended variable-power set with its first held-item candidate. 025 (FR-003, FR-004): one per
    item-conditioned extra set with its conditioning item (kinds accuracy_item, crit_item), then one `item_deviation` per
    (base or 024 set, appended item) pair: the set as today with Wide Lens or Razor Claw."""
    out = []
    for vkey, mc in mcs.items():
        appended = mc.movesets[len(mc.movesets) - mc.extras:]
        for ms in appended:
            if mc.extra_kind.get(ms, "variable_power") == "variable_power":
                out.append(("variable_power", (vkey, ms, mc.items[ms][0])))
        for ms in appended:
            kind = mc.extra_kind.get(ms, "variable_power")
            if kind != "variable_power":
                out.append((kind, (vkey, ms, mc.item_extras.get(ms, mc.items[ms][0]))))
        for ms in mc.movesets[:len(mc.movesets) - mc.extras]:
            for item in mc.items_extra.get(ms, []):
                out.append(("item_deviation", (vkey, ms, item)))
        for ms in appended:
            if mc.extra_kind.get(ms, "variable_power") == "variable_power":
                for item in mc.items_extra.get(ms, []):
                    out.append(("item_deviation", (vkey, ms, item)))
    return out


def _build_cands(consts, led, ref_level: int, status_offers: bool = True, field_offers: bool = True,
                 heal_offers: bool = True) -> tuple[list[dict], dict]:
    """Every member's candidate lists, then the team's contested single-copy resources resolved (026, story 3:
    optimizer/allocation.py); returns (cands, allocation record). 043: with status_offers each member also gets its role sets;
    044a: with both on, its field offers. 045: with status_offers and heal_offers on, its heal and sleep offers."""
    from platsim.optimizer.allocation import allocate

    out = []
    for c in consts:
        out.append({v.key: C.member_candidates(c, v, ref_level, led, team=tuple(consts), status_offers=status_offers,
                                                 field_offers=field_offers, heal_offers=heal_offers)
                    for v in C.variants(c, led)})
    return allocate(consts, led, out)


def _baseline(cands, consts) -> tuple:
    specs = []
    for c, mcs in zip(consts, cands):
        vkey, mc = next(iter(mcs.items()))
        ms = mc.movesets[0]
        specs.append(R.MemberSpec(c, vkey, ms, mc.items[ms][0]))
    return tuple(specs)


def _ranked(cands, specs) -> list:
    return [cands[i][s.variant].ranked for i, s in enumerate(specs)]


def _summary(p: Point | None) -> dict | None:
    if p is None:
        return None
    lo, hi = wilson_ci(p.wins, p.n) if p.n else (0.0, 1.0)
    return {"levels": p.levels, "clear_rate": round(p.rate, 4), "ci95": [round(lo, 4), round(hi, 4)], "runs": p.n,
            "avg_final_level": round(p.avg_final, 2) if p.avg_final is not None else None}


def _check(results: list[dict]) -> None:
    for r in results:
        if not r.get("ok"):
            raise RuntimeError(f"gauntlet failed: {r.get('error')}")


def _paired(pool, team: list[dict], master: str, n: int, policy: str, battle_style: str = "set", start: int = 0) -> list[bool]:
    """n gauntlets on seeds derive_seed(master, i, 0) for i in [start, start + n) (043: `start` for the role check's batches)."""
    reqs = [{"op": "gauntlet", "team": team, "seed": derive_seed(master, i, 0), "player_policy": policy,
             "opponent_policy": OPPONENT, "stop_on_loss": True, "log": "none", "battle_style": battle_style}
            for i in range(start, start + n)]
    rs = pool.map(reqs)
    _check(rs)
    for r in rs:
        if (r["player_policy"], r["opponent_policy"], r.get("battle_style", "set")) != (policy, OPPONENT, battle_style):
            raise RuntimeError(f"worker ran {r['player_policy']}/{r['opponent_policy']}/{r.get('battle_style', 'set')}")
    return [bool(r["cleared"]) for r in rs]


# ---------------------------------------------------------------------------------------------
# main


def run_optimization(req: OptimizeRequest, progress: ProgressCallback | None = None) -> OptimizeResult:
    from platsim.availability.ledger import build_ledger
    from platsim.sim.pool import WorkerPool

    t_start = time.perf_counter()
    prog = _Progress(progress)
    try:
        preset = get_preset(req.budget)
    except ValueError as e:
        raise InvalidRequest(str(e)) from e
    if not 0.0 < float(req.min_clear) <= 1.0:
        raise InvalidRequest(f"min_clear must be in (0, 1], got {req.min_clear}")
    if req.workers is not None and req.workers < 1:
        raise InvalidRequest(f"workers must be >= 1, got {req.workers}")
    prog("resolve", detail=f"resolving {list(req.species)}")
    # Every legality / candidate query below reads the options from this ledger view (Ledger.with_options).
    led = build_ledger().with_options(req.legality)
    consts = C.resolve_species(req.species, led)
    if req.required_hms:  # 006 FR-005: refuse an impossible HM requirement before any battle
        missing = MS.unlearnable_moves(consts, req.required_hms, led)
        if missing:
            reasons = {k: MS.unlearnable_text(k) for k in missing}
            raise InvalidRequest("required HMs no team member can learn: " + "; ".join(reasons.values()), reasons)
    fp = job_fingerprint(consts, req)
    out = Path(req.out_dir) if req.out_dir else default_out_dir(fp)
    # The pool starts first: its hello (agreed by every worker) gives the sim code hash and data
    # fingerprint that the checkpoint must match before anything is resumed.
    pool = WorkerPool(req.workers)
    try:
        state = _State(out / "state.json", fp, version.code_fingerprint(pool.hello), force_new=req.force_new)
        if state.stage("report") and (out / "result.json").is_file():
            prog("done", detail=f"already complete: {out}")
            return OptimizeResult(out, bool(state.stage("report")["qualified"]))
        state.save()
        qualified = _run(req, preset, led, consts, out, state, pool, prog)
    finally:
        pool.close()
    state.data["timing"]["total_s_this_session"] = round(time.perf_counter() - t_start, 1)
    state.save()
    prog("done", detail=f"wrote {out} (qualified={qualified})")
    return OptimizeResult(out, qualified)


def _run(req, preset, led, consts, out: Path, state: _State, pool, prog) -> bool:
    from platsim.evaluate import run_full_gauntlets, worker_team
    from platsim.legality.validator import validate

    seed = str(req.seed)
    thr = float(req.min_clear)
    hello = pool.hello
    for need, key in ((req.player_policy, "policies"), (SCREEN_POLICY, "policies"), (OPPONENT, "opponent_policies")):
        if need not in hello[key]:
            raise RuntimeError(f"worker does not offer {need!r} ({key}: {hello[key]})")
    if req.battle_style not in hello.get("battle_styles", ("set",)):  # 023
        raise RuntimeError(f"worker does not offer battle style {req.battle_style!r} ({hello.get('battle_styles')})")

    def wteam(specs, levels):
        r = R.realize(specs, levels, led, required_hms=req.required_hms)
        if isinstance(r, R.Refusal):
            return None
        return worker_team(r.team, led)

    # -- 1-2: candidates pass A + calibration ---------------------------------------------------
    t0 = time.perf_counter()
    prog("prune", detail="building candidates (pass A, move legality at Lv 100)")
    cands_a, _ = _build_cands(consts, led, 100, req.status_offers, req.field_offers, req.heal_offers)
    base_a = R.repair(_baseline(cands_a, consts), [100] * 6, led, _ranked(cands_a, _baseline(cands_a, consts)), required_hms=req.required_hms)
    if isinstance(base_a, R.Refusal):
        raise InvalidRequest(f"no legal team can be formed: {base_a.reason}")
    base_a = base_a[0]
    cal = state.stage("calibrate")
    if cal is None:
        floors_a = [R.member_floor(s, led) for s in base_a]
        lo_u = max(1, max(floors_a) - 10)
        n_cal = preset.screening_rounds[0]
        points = {}

        def rate(u: int) -> float:
            levels = [max(u, f) for f in floors_a]
            team = wteam(base_a, levels)
            res = _paired(pool, team, f"{seed}|calibrate", n_cal, SCREEN_POLICY, req.battle_style)
            points[str(u)] = {"levels": levels, "runs": n_cal, "cleared": sum(res)}
            prog("calibrate", runs_done=len(points) * n_cal, detail=f"greedy-v1 at U={u}: {sum(res)}/{n_cal} cleared")
            return sum(res) / n_cal

        lo, hi = lo_u - 1, 100  # invariant: rate(hi) >= target or hi == 100
        if rate(100) >= CALIBRATION_TARGET:
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if rate(mid) >= CALIBRATION_TARGET:
                    hi = mid
                else:
                    lo = mid
        cal = {"u_greedy": hi, "target": CALIBRATION_TARGET, "runs_per_point": n_cal, "points": points,
               "baseline_a": R.spec_to_json(base_a), "floors_a": floors_a,
               "seeds": f"derive_seed('{seed}|calibrate', i, 0)", "policy": SCREEN_POLICY}
        state.done("calibrate", cal, time.perf_counter() - t0)
    u_g = cal["u_greedy"]
    ref = max(1, u_g - REF_MARGIN)
    prog("prune", detail=f"building candidates (pass B, move legality at Lv {ref}; screening level {u_g})")
    cands, allocation = _build_cands(consts, led, ref, req.status_offers, req.field_offers, req.heal_offers)
    screen_levels = [max(u_g, max(mc.ref_level for mc in mcs.values())) for mcs in cands]
    b = R.repair(_baseline(cands, consts), screen_levels, led, _ranked(cands, _baseline(cands, consts)), required_hms=req.required_hms)
    if isinstance(b, R.Refusal):
        raise InvalidRequest(f"no legal team can be formed: {b.reason}")
    baseline, base_notes = b
    if state.stage("prune") is None:
        state.done("prune", {"ref_level": ref, "screen_levels": screen_levels,
                             "members": [{k: mc.summary() for k, mc in mcs.items()} for mcs in cands],
                             "baseline": R.spec_to_json(baseline), "baseline_repairs": base_notes,
                             "allocation": allocation})  # 026

    # -- 3: abilities ----------------------------------------------------------------------------
    from platsim.optimizer.abilities import choose_ability

    abilities = state.stage("ability_screen")
    if abilities is None:
        t0 = time.perf_counter()
        abilities = {}
        team = R.realize(baseline, screen_levels, led, required_hms=req.required_hms).team
        for slot, s in enumerate(baseline):
            prog("ability_screen", runs_done=slot, runs_planned=6, detail=f"slot {slot + 1} {C.display_name(s.species)}")
            ch = choose_ability(pool, team.builds, slot, seed=seed, budget=preset.name, ledger=led, battle_style=req.battle_style)
            abilities[f"{slot}|{s.variant}"] = {"ability": ch.ability, "reason": ch.reason, "stats": ch.stats,
                                                "tested_on": "pass-B baseline at the screening levels"}
        state.done("ability_screen", abilities, time.perf_counter() - t0)

    # -- 4: screen -------------------------------------------------------------------------------
    scr = state.stage("screen")
    if scr is None:
        t0 = time.perf_counter()
        opts = [_member_options(mcs) for mcs in cands]
        base_idx = []
        for slot, s in enumerate(baseline):
            k = (s.variant, s.moves, s.item)
            base_idx.append(opts[slot].index(k) if k in opts[slot] else None)
        combos: list[tuple] = [tuple(base_idx)]
        for slot in range(6):
            for j in range(len(opts[slot])):
                if j != base_idx[slot]:
                    c = list(base_idx)
                    c[slot] = j
                    combos.append(tuple(c))
        rng = random.Random(int(hashlib.sha256(f"{seed}|screen-candidates".encode()).hexdigest(), 16))
        tries = 0
        while len(combos) < 4 * N_CANDIDATES and tries < 20 * N_CANDIDATES:
            tries += 1
            c = tuple(rng.randrange(len(o)) for o in opts)
            if c not in combos:
                combos.append(c)
        # 024 (FR-006b): the extras ride beyond the cap as single-slot deviations of the baseline, one per appended set
        extra_opts = [_member_extra_options(mcs) for mcs in cands]
        extra_specs = []  # (kind, specs); 025: three kinds beyond the 024 variable-power one, in `EXTRA_KINDS` order per slot
        for slot in range(6):
            for ekind, o in extra_opts[slot]:
                extra_specs.append((ekind, tuple(R.MemberSpec(consts[slot], *o) if s == slot else baseline[s] for s in range(6))))
        teams_specs, seen, dropped = [], set(), []
        extras_screened = {k: 0 for k in EXTRA_KINDS}
        for kind, c in [("combo", c) for c in combos] + [("extra", e) for e in extra_specs]:
            if kind == "combo" and len(teams_specs) >= N_CANDIDATES:
                continue
            if kind == "extra":
                ekind, specs = c
            elif c == tuple(base_idx):
                specs = baseline
            else:
                specs = tuple(baseline[s] if j is None else R.MemberSpec(consts[s], *opts[s][j]) for s, j in enumerate(c))
            specs = _apply_abilities(specs, abilities)
            rr = R.repair(specs, screen_levels, led, _ranked(cands, specs), required_hms=req.required_hms)
            if isinstance(rr, R.Refusal):
                dropped.append({"combo": R.spec_to_json(specs) if kind == "extra" else list(c), "reason": rr.reason})
                continue
            if kind == "extra" and ekind != "variable_power":
                # 025: an item-conditioned set or an item deviation whose appended item the repair took away is not that
                # option any more (the set with its usual item is a base candidate already)
                changed = [i for i in range(6) if specs[i] != baseline[i]]
                if changed and rr[0][changed[0]].item != specs[changed[0]].item:
                    dropped.append({"combo": R.spec_to_json(specs), "reason": f"{ekind}: appended item repaired away; " + "; ".join(rr[1][:2])})
                    continue
            specs = rr[0]
            key = json.dumps(R.spec_to_json(specs))
            if key in seen:
                continue
            real = R.realize(specs, screen_levels, led, required_hms=req.required_hms)
            v = validate(real.team, led, required_hms=req.required_hms)
            if v:  # the optimizer is not trusted (Constitution III): never screened
                dropped.append({"combo": R.spec_to_json(specs) if kind == "extra" else list(c), "reason": "validator: " + "; ".join(x.message for x in v[:3])})
                continue
            seen.add(key)
            teams_specs.append(specs)
            if kind == "extra":
                extras_screened[ekind] += 1
        extras_screened["total"] = sum(extras_screened[k] for k in EXTRA_KINDS)
        prog("screen", detail=f"{len(teams_specs)} candidate teams at levels {screen_levels} ({extras_screened['total']} extras beyond the cap: "
                              + ", ".join(f"{extras_screened[k]} {k}" for k in EXTRA_KINDS) + ")")
        wteams = [worker_team(R.realize(s, screen_levels, led, required_hms=req.required_hms).team, led) for s in teams_specs]
        res = successive_halving(pool, wteams, seed=seed, rounds=preset.screening_rounds, battle_style=req.battle_style,
                                 progress=lambda d, p, best, sc, r: prog(
                                     "screen", runs_done=d, runs_planned=p,
                                     best={"candidate": best, "cleared": sc[0], "runs": sc[2]},
                                     detail=f"round {r}: best candidate {best} cleared {sc[0]}/{sc[2]}"))
        scr = {"levels": screen_levels, "candidates": [R.spec_to_json(s) for s in teams_specs], "extras_screened": extras_screened,  # 024; 025: a dict by kind plus total
               "labels": [[m.label() for m in s] for s in teams_specs], "dropped": dropped,
               "result": res.to_dict(), "policy": SCREEN_POLICY, "seeds": f"derive_seed('{seed}|screen', i, 0)",
               "finalists": res.order[:2]}
        state.done("screen", scr, time.perf_counter() - t0)
    res = ScreenResult.from_dict(scr["result"])
    finalists = [R.spec_from_json(scr["candidates"][i]) for i in scr["finalists"]]

    # ability re-screen for finalist members whose variant was not tested
    for fi, specs in enumerate(finalists):
        for slot, s in enumerate(specs):
            k = f"{slot}|{s.variant}"
            if k not in abilities:
                team = R.realize(specs, screen_levels, led, required_hms=req.required_hms).team
                ch = choose_ability(pool, team.builds, slot, seed=seed, budget=preset.name, ledger=led, battle_style=req.battle_style)
                abilities[k] = {"ability": ch.ability, "reason": ch.reason, "stats": ch.stats,
                                "tested_on": f"finalist {fi + 1} at the screening levels"}
                state.done("ability_screen", abilities)
        finalists[fi] = _apply_abilities(specs, abilities)

    # -- 5: level search -------------------------------------------------------------------------
    margin = preset.ci_half_width if preset.ci_half_width is not None else 0.02
    memo = state.data["level_points"]
    ls_state = state.data["stages"].setdefault("level_search", {})
    t0 = time.perf_counter()

    def make_search(specs) -> LevelSearch:
        floors = [R.member_floor(s, led) for s in specs]

        def on_point(p: Point) -> None:
            state.save()
            prog("level_search", runs_done=p.n, best=_summary(p),
                 detail=f"levels {p.levels}: {p.wins}/{p.n} cleared -> {p.decision}"
                        + (f", avg final {p.avg_final:.2f}" if p.avg_final else ""))

        return LevelSearch(pool, lambda lv: wteam(specs, lv), floors, seed=seed, budget=preset.name, threshold=thr, policy=req.player_policy, battle_style=req.battle_style,
                           margin=margin, key=team_key(R.spec_to_json(specs)), memo=memo, on_point=on_point,
                           on_batch=lambda lv, n, w: prog("level_search", runs_done=n,
                                                          detail=f"levels {lv}: {w}/{n} so far"))

    winner = finalists[0]
    search = make_search(winner)
    u, pt = search.bisect_uniform(u_g)
    ls_state["bisection"] = {"start_u": u_g, "u": u, "point": _summary(pt), "floors": search.floors}
    state.save()
    if u is None:
        best = max(search.points, key=lambda p: (p.rate, -sum(p.levels)))
        return _no_qualifying(req, preset, led, consts, out, state, hello, best, winner,
                              "U = 100 (every member at Lv 100 or its floor) does not pass the level-search rule")

    levels = list(pt.levels)
    # setup check (expectimax2) at the bisection levels; 043: the role check when req.status_offers (research R5, R6)
    setup = ls_state.get("setup_check")
    if setup is None:
        setup = []
        n_set = preset.ability_screen
        cur_team = wteam(winner, levels)
        if not req.status_offers:  # the optimizer before 043, unchanged
            cur = _paired(pool, cur_team, f"{seed}|setup", n_set, req.player_policy, req.battle_style)
            for slot, s in enumerate(winner):
                mc = cands[slot].get(s.variant)
                if mc is None or not mc.setup_moveset or s.moves == mc.setup_moveset:
                    continue
                alt = list(winner)
                alt[slot] = R.MemberSpec(s.species, s.variant, mc.setup_moveset, s.item, s.ability, s.ability_reason)
                alt = tuple(alt)
                alt_team = wteam(alt, levels)
                entry = {"slot": slot + 1, "moves": list(mc.setup_moveset), "levels": levels}
                if alt_team is None:
                    entry["result"] = "not buildable at these levels with the copies left; skipped"
                    setup.append(entry)
                    continue
                prog("setup_check", detail=f"slot {slot + 1}: {alt[slot].label()} vs current ({n_set} paired runs)")
                alt_res = _paired(pool, alt_team, f"{seed}|setup", n_set, req.player_policy, req.battle_style)
                cmp = mcnemar_exact(alt_res, cur)
                entry.update({"n_paired": cmp.n, "clear_rate_setup": cmp.a_rate, "clear_rate_current": cmp.b_rate,
                              "setup_only": cmp.a_only, "current_only": cmp.b_only, "p_value": cmp.p_value,
                              "verdict": {"A": "setup better", "B": "current better"}.get(cmp.verdict, "indistinguishable")})
                if cmp.verdict == "A":
                    winner, cur = alt, alt_res
                    entry["adopted"] = True
                else:
                    entry["adopted"] = False
                setup.append(entry)
        else:
            entry_s: list[float] = []
            winner = _role_check(pool, req, seed, winner, levels, cands, wteam, cur_team, n_set, led, consts, prog,
                                 setup, entry_s, field=req.field_offers, heal=req.heal_offers)
            state.data["timing"]["setup_check_entries_s"] = entry_s
        ls_state["setup_check"] = setup
        ls_state["winner_after_setup"] = R.spec_to_json(winner)
        state.save()
    else:
        winner = R.spec_from_json(ls_state["winner_after_setup"])
    search = make_search(winner)
    p0 = search.test(levels)
    if not p0.passed:  # the adopted setup set must still pass at the bisection levels
        u2, p0 = search.bisect_uniform(u)
        if u2 is None:
            best = max(search.points, key=lambda p: (p.rate, -sum(p.levels)))
            return _no_qualifying(req, preset, led, consts, out, state, hello, best, winner, "no passing level vector")
        levels = list(p0.levels)
    if "descent" not in ls_state:
        levels, best_pt, trace = search.descend(levels, p0)
        ls_state["descent"] = {"levels": levels, "point": _summary(best_pt), "trace": trace}
        state.data["timing"]["level_search"] = round(time.perf_counter() - t0, 1)
        state.save()
    levels = ls_state["descent"]["levels"]

    # -- 6: confirm ------------------------------------------------------------------------------
    return _confirm(req, preset, led, consts, out, state, pool, prog, winner, finalists, levels, cands, abilities,
                    hello, wteam)


def _run_mix(rep) -> dict:
    """022: the confirmation attempt's run mix from the report's sampling fields (zeros/None for full)."""
    d = rep.sampling_detail or {}
    return {"sampling": rep.sampling, "full_runs": d.get("full_runs", rep.n_runs if rep.sampling == "full" else None),
            "cynthia_only_runs": d.get("cynthia_only_runs", 0), "switch_run": d.get("switch_run"),
            "banked_states": d.get("banked_states"), "extension": d.get("extension")}


def paired_outcomes_full(a_results, b_results):
    """The full method's pairing (by run index) in the 022 record shape."""
    from platsim.optimizer.pairing import paired_outcomes

    return paired_outcomes(list(a_results), [], list(b_results), [])


def _comparison_record(cmp, paired) -> dict:
    """022: the comparison record; `cmp` is None when no same-kind pair exists."""
    base = {"n_paired": paired.pairs, "pairs": paired.pairs, "full_pairs": paired.full_pairs,
            "cynthia_only_pairs": paired.cynthia_only_pairs, "excluded": paired.excluded,
            "test": "McNemar exact (two-sided), alpha 0.05, paired by run kind and seed (optimizer/pairing.py)"}
    if cmp is None:
        return {**base, "clear_rate_winner": None, "clear_rate_runner_up": None, "winner_only": 0, "runner_up_only": 0,
                "p_value": None, "verdict": "no same-kind pairs"}
    return {**base, "clear_rate_winner": cmp.a_rate, "clear_rate_runner_up": cmp.b_rate,
            "winner_only": cmp.a_only, "runner_up_only": cmp.b_only, "p_value": cmp.p_value,
            "verdict": {"A": "winner better", "B": "runner-up better"}.get(cmp.verdict, "indistinguishable")}


def _confirm_ok(rep, preset, thr) -> bool:
    if rep.no_qualifying is not None or rep.n_runs == 0:
        return False
    hw = (rep.clear_ci95[1] - rep.clear_ci95[0]) / 2
    return (rep.clear_rate >= thr and not rep.borderline and rep.final_level_gap_max is not None
            and rep.final_level_gap_max <= 10 and (preset.ci_half_width is None or hw <= preset.ci_half_width))


# ---------------------------------------------------------------------------------------------
# 043: the role check (specs/043-role-status-offers, research R5 to R7; clarify Q2, Q3)

ROLE_ALPHA = 0.05  # clarify Q3 (C′): adopt at p < 0.05 with the role set ahead
ROLE_STOP_P = 0.5  # stop at p >= 0.5
ROLE_MAX_BATCHES = 4


def sequential_verdict(a_only: int, b_only: int, batches: int) -> str:
    """After a batch, from the cumulative discordant counts (a = the role set cleared and the current team did not):
    "adopt" | "stop" | "continue" (clarify Q3, C′)."""
    p = mcnemar_exact_p(a_only, b_only)
    if a_only > b_only and p < ROLE_ALPHA:
        return "adopt"
    if a_only <= b_only or p >= ROLE_STOP_P or batches >= ROLE_MAX_BATCHES:
        return "stop"
    return "continue"


# R7: held items whose effect needs an attack in the set; a role set without the attack they act on is tested with its first
# held-item candidate instead. Type boosters need an attack of their type; Choice items always change (a lock into a status
# move); Big Root needs a move it boosts.
_ATTACK_ITEM_EFFECTS = frozenset({C.POWER_UP_SE, C.ACCURACY_UP_EFFECT, C.CRITRATE_UP_EFFECT, C.HP_RESTORE_ON_DMG_EFFECT,
                                  C.BOOST_REPEATED_EFFECT, C.ZOOM_LENS_EFFECT, C.FLINCH_ITEM_EFFECT, C.QUICK_CLAW_EFFECT})
_CHOICE_EFFECTS = frozenset({C.CHOICE_SPATK_EFFECT, C.CHOICE_ATK_EFFECT, C.CHOICE_SPEED_EFFECT})


def role_set_item(const: str, moves: tuple[str, ...], item: str | None, led, team, level: int) -> str | None:
    """R7: the item a role set is tested with: the member's current item when it still acts on the set, else the set's first
    held-item candidate (the HP berry first)."""
    from platsim.decomp.items import load_items
    from platsim.decomp.moves import load_moves

    mv = load_moves()
    atk = [m for m in moves if C.is_attack(mv[m]) or m in C.OFFERED_VARIABLE]
    keep = item is not None
    if keep:
        he = next(it for it in load_items().values() if it.key == item).hold_effect
        boosted = [t for t, effs in C.type_boost_items().items() if he in effs]
        if he in _CHOICE_EFFECTS:
            keep = False
        elif boosted:
            keep = any(mv[m].type in boosted for m in atk)
        elif he in C.POWER_UP_BY_CLASS.values():
            keep = any(C.POWER_UP_BY_CLASS.get(mv[m].category) == he for m in atk)
        elif he in _ATTACK_ITEM_EFFECTS:
            keep = bool(atk)
        elif he == C.BIG_ROOT_EFFECT:
            keep = any(m in C.BIG_ROOT_MOVES for m in moves)
    return item if keep else C.held_item_candidates(const, moves, led, team, level)[0]


def _role_check(pool, req, seed, winner, levels, cands, wteam, cur_team, n_set, led, consts, prog, entries, entry_s,
                field: bool = False, heal: bool = False):
    """Per member in slot order, its role sets in shape order, at most ROLE_BOUND[role] tested (unbuildable sets skipped and
    not counted); today's setup set one fixed batch, every other role set the sequential test; a member stops at its first
    adoption. Batch b uses seeds derive_seed(f"{seed}|setup", i, 0) for i in [b*N, (b+1)*N): batch 0 is today's seeds. The
    current team's outcomes are extended batch by batch and kept while it is unchanged. Appends to `entries`; returns the
    winner. 044a: with `field`, the field phase (_field_phase) follows on the team this loop leaves, with the same seeds, test
    and outcome cache. 045: with `heal`, the heal phase (_heal_phase) follows last, the same way."""
    master = f"{seed}|setup"
    cur: list[bool] = []

    def cur_upto(n: int) -> list[bool]:
        if len(cur) < n:
            cur.extend(_paired(pool, cur_team, master, n - len(cur), req.player_policy, req.battle_style, start=len(cur)))
        return cur[:n]

    adopted_slots: set[int] = set()  # 044a: phase-1 adoptions (not field setters)
    for slot, s in enumerate(winner):
        mc = cands[slot].get(s.variant)
        if mc is None or not mc.role_sets:
            continue
        role = mc.role["role"]
        tested = 0
        for rs in mc.role_sets:
            if tested >= C.ROLE_BOUND[role]:
                break
            if s.moves == rs.moves:
                continue
            kind = "setup" if rs.shape == "setup" else "role"
            item = s.item if kind == "setup" else role_set_item(s.species, rs.moves, s.item, led, tuple(consts), levels[slot])
            alt = list(winner)
            alt[slot] = R.MemberSpec(s.species, s.variant, rs.moves, item, s.ability, s.ability_reason)
            alt = tuple(alt)
            alt_team = wteam(alt, levels)
            entry = {"slot": slot + 1, "moves": list(rs.moves), "levels": levels, "kind": kind, "role": role,
                     "shape": rs.shape, "item": item}
            if alt_team is None:
                entry["result"] = "not buildable at these levels with the copies left; skipped"
                entries.append(entry)
                continue
            tested += 1
            t0 = time.perf_counter()
            if kind == "setup":
                prog("setup_check", detail=f"slot {slot + 1}: {alt[slot].label()} vs current ({n_set} paired runs)")
                alt_res = _paired(pool, alt_team, master, n_set, req.player_policy, req.battle_style)
                cmp = mcnemar_exact(alt_res, cur_upto(n_set))
                adopted = cmp.verdict == "A"
                entry["batches"] = 1
            else:
                alt_res = []
                looks = []
                while True:
                    b = len(looks)
                    prog("setup_check", detail=f"slot {slot + 1}: {alt[slot].label()} vs current (role set, batch {b + 1})")
                    alt_res += _paired(pool, alt_team, master, n_set, req.player_policy, req.battle_style, start=b * n_set)
                    cmp = mcnemar_exact(alt_res, cur_upto(len(alt_res)))
                    looks.append({"n": cmp.n, "setup_only": cmp.a_only, "current_only": cmp.b_only, "p": cmp.p_value})
                    v = sequential_verdict(cmp.a_only, cmp.b_only, len(looks))
                    if v != "continue":
                        break
                adopted = v == "adopt"
                entry.update({"batches": len(looks), "looks": looks})
            entry_s.append(round(time.perf_counter() - t0, 1))
            entry.update({"n_paired": cmp.n, "clear_rate_setup": cmp.a_rate, "clear_rate_current": cmp.b_rate,
                          "setup_only": cmp.a_only, "current_only": cmp.b_only, "p_value": cmp.p_value,
                          "verdict": ("setup better" if adopted else "current better" if cmp.verdict == "B"
                                      else "indistinguishable"),
                          "adopted": adopted})
            entries.append(entry)
            if adopted:
                winner, cur_team = alt, alt_team
                cur[:] = alt_res
                adopted_slots.add(slot)
                break
    if not field and not heal:
        return winner

    def play(alt, alt_team, label):
        """044a: the sequential test of one field set (045: or heal set) against the current team (043's rule, seeds and
        cache)."""
        nonlocal cur_team
        t0 = time.perf_counter()
        alt_res: list[bool] = []
        looks = []
        while True:
            b = len(looks)
            prog("setup_check", detail=f"{label} vs current ({'heal' if label.endswith(' set') else 'field'} set, batch {b + 1})")
            alt_res += _paired(pool, alt_team, master, n_set, req.player_policy, req.battle_style, start=b * n_set)
            cmp = mcnemar_exact(alt_res, cur_upto(len(alt_res)))
            looks.append({"n": cmp.n, "setup_only": cmp.a_only, "current_only": cmp.b_only, "p": cmp.p_value})
            v = sequential_verdict(cmp.a_only, cmp.b_only, len(looks))
            if v != "continue":
                break
        adopted = v == "adopt"
        sec = round(time.perf_counter() - t0, 1)
        entry_s.append(sec)
        fields = {"batches": len(looks), "looks": looks, "n_paired": cmp.n, "clear_rate_setup": cmp.a_rate,
                  "clear_rate_current": cmp.b_rate, "setup_only": cmp.a_only, "current_only": cmp.b_only,
                  "p_value": cmp.p_value, "verdict": ("setup better" if adopted else "current better" if cmp.verdict == "B"
                                                      else "indistinguishable"),
                  "adopted": adopted}  # the time goes to state.json only (entry_s): result.json carries no wall-clock time
        if adopted:
            cur_team = alt_team
            cur[:] = alt_res
        return fields, adopted, alt_res

    if field:
        winner = _field_phase(play, winner, cands, levels, led, consts, wteam, adopted_slots, entries)
    if heal:
        weather = next((e["weather"] for e in entries if e.get("kind") == "weather" and e.get("adopted")), None)
        winner = _heal_phase(play, winner, cands, levels, led, consts, wteam, weather, entries)
    return winner


# ---------------------------------------------------------------------------------------------
# 044a: the field phase of the role check (specs/044-field-effect-offers, research R5, R6; contracts/field-check.md)

def _status_moves(moves) -> tuple[str, ...]:
    from platsim.decomp.moves import load_moves

    mv = load_moves()
    return tuple(m for m in moves if not (C.is_attack(mv[m]) or m in C.OFFERED_VARIABLE))


def weather_team(winner, cands, weather: str, setters, levels, led, consts, wteam):
    """R6: the team as the field phase plays `weather`: each setter in `setters` (slots) holds its weather set with the rock;
    every other member keeps its status moves and gets its best attacks under the weather for the other slots, its item kept
    while it acts on them (043's rule R7), else its first held-item candidate. Built setters first (a refused setter makes the
    whole team unbuildable: returns None), then teammates in slot order; a teammate whose re-ranked set the copies refuse keeps
    its set (`kept`). Returns (specs, worker team, team_changes) or None."""
    rock = C.field_item(weather, led)
    alt = list(winner)
    for slot in setters:
        s = winner[slot]
        mc = cands[slot][s.variant]
        alt[slot] = R.MemberSpec(s.species, s.variant, mc.weather_sets[weather], rock, s.ability, s.ability_reason)
    team = wteam(tuple(alt), levels)
    if team is None:
        return None
    changes = []
    for slot, s in enumerate(winner):
        if slot in setters:
            continue
        mc = cands[slot].get(s.variant)
        if mc is None or not mc.field_offers:
            continue
        st = _status_moves(s.moves)
        n = 4 - len(st)
        atk = mc.weather_attacks[weather].get(n, ()) if n > 0 else ()
        moves = tuple(atk) + st
        if not moves or moves == s.moves or set(moves) == set(s.moves):
            continue
        item = role_set_item(s.species, moves, s.item, led, tuple(consts), levels[slot])
        trial = list(alt)
        trial[slot] = R.MemberSpec(s.species, s.variant, moves, item, s.ability, s.ability_reason)
        t_team = wteam(tuple(trial), levels)
        ch = {"slot": slot + 1, "moves_before": list(s.moves), "moves_after": list(moves), "item_before": s.item,
              "item_after": item, "kept": t_team is None}
        if t_team is not None:
            alt, team = trial, t_team
        else:
            ch["moves_after"], ch["item_after"] = list(s.moves), s.item
        changes.append(ch)
    for slot in setters:
        s = winner[slot]
        changes.append({"slot": slot + 1, "moves_before": list(s.moves), "moves_after": list(alt[slot].moves),
                        "item_before": s.item, "item_after": alt[slot].item, "kept": False, "setter": True})
    changes.sort(key=lambda c: c["slot"])
    return tuple(alt), team, changes


def _field_phase(play, winner, cands, levels, led, consts, wteam, adopted_slots: set, entries) -> tuple:
    """R5: after 043's loop. `play(alt_team, label)` runs the sequential test against the current team and returns
    (entry fields, adopted, alt outcomes); the caller replaces the current team's outcomes on adoption. Weathers in order of
    their best value: for each, its setters in order (skipping members adopted in phase 1 and unbuildable teams, the next-placed
    member taking their place), at most two tested; the second against the team as it then stands (on top of the first when it
    was adopted); once a weather is adopted the rest are skipped. Then the best-placed screen setter that is neither adopted in
    phase 1 nor an adopted weather setter. Returns the winner."""
    mcs = [cands[slot].get(s.variant) for slot, s in enumerate(winner)]
    plan = C.field_plan(mcs, [s.species for s in winner])
    weather_done = None
    setters_adopted: list[int] = []
    for w, best, setters in plan.weathers:
        if weather_done is not None:
            entries.append({"kind": "weather", "weather": w, "value": best, "result": f"skipped: weather {weather_done} adopted"})
            continue
        tested = 0
        for slot, value in setters:
            if tested >= 2:
                break
            s = winner[slot]
            base = {"slot": slot + 1, "kind": "weather", "weather": w, "value": value, "levels": levels,
                    "moves": list(mcs[slot].weather_sets[w]), "item": C.field_item(w, led)}
            if slot in adopted_slots:
                entries.append({**base, "result": "skipped: member adopted in phase 1"})
                continue
            setters_now = tuple(setters_adopted) + (slot,)
            built = weather_team(winner, cands, w, setters_now, levels, led, consts, wteam)
            if built is None:
                entries.append({**base, "setters": [x + 1 for x in setters_now],
                                "result": "not buildable at these levels with the copies left; skipped"})
                continue
            alt, alt_team, changes = built
            tested += 1
            fields, adopted, _ = play(alt, alt_team, f"slot {slot + 1}: {w} ({len(setters_now)} setter(s))")
            entries.append({**base, "setters": [x + 1 for x in setters_now], "team_changes": changes, **fields})
            if adopted:
                winner = alt
                setters_adopted.append(slot)
                weather_done = w
        # a weather counts as done once any setter of it was adopted (the loop above already tested its second setter)
    for slot, moves, score in plan.screens:
        if slot in adopted_slots or slot in setters_adopted:
            entries.append({"slot": slot + 1, "kind": "screen", "moves": list(moves), "value": score, "levels": levels,
                            "item": C.field_item("screens", led),
                            "result": "skipped: member adopted in phase 1" if slot in adopted_slots
                            else "skipped: member adopted as a weather setter"})
            continue
        s = winner[slot]
        item = C.field_item("screens", led)
        if weather_done is not None:  # the screen setter's attacks under the adopted weather, as its teammates' are
            scr = tuple(m for m in moves if C.is_screen(m))
            moves = tuple(cands[slot][s.variant].weather_attacks[weather_done].get(4 - len(scr), ())) + scr
        alt = list(winner)
        alt[slot] = R.MemberSpec(s.species, s.variant, tuple(moves), item, s.ability, s.ability_reason)
        alt = tuple(alt)
        alt_team = wteam(alt, levels)
        base = {"slot": slot + 1, "kind": "screen", "moves": list(moves), "value": score, "levels": levels, "item": item}
        if alt_team is None:
            entries.append({**base, "result": "not buildable at these levels with the copies left; skipped"})
            continue
        fields, adopted, _ = play(alt, alt_team, f"slot {slot + 1}: screens")
        entries.append({**base, **fields})
        if adopted:
            winner = alt
        break  # one screen setter tested per team (clarify Q2)
    return winner


# ---------------------------------------------------------------------------------------------
# 045: the heal phase of the role check (specs/045-drain-heal-offers, research R3 to R6; contracts/heal-check.md)

BIG_ROOT = "big_root"


def _is_heal_attack(m: str) -> bool:
    """An attack for the heal sets' two-attack rule: 026's attacks, the offered variable-power moves and Dream Eater."""
    from platsim.decomp.moves import load_moves

    return C.is_attack(load_moves()[m]) or m in C.OFFERED_VARIABLE or C.is_dream_eater(m)


def _coverage(const: str, moves, level: int, weather: str | None) -> float:
    return C.coverage([C.move_value(const, m, level, weather=weather) for m in moves]) if moves else 0.0


def heal_set(s, mc, weather: str | None, br_free: bool, level: int) -> dict:
    """R3, R4: the member's best heal or sleep set built on its current set `s`: its status moves kept, the added move(s)
    (a heal move; or the best sleep move, unless the set holds one, and Dream Eater), the remaining slots its best attacks
    (under the adopted weather when there is one); at least two attacks (Dream Eater counts). Value at Big Root's factor when
    `br_free` and the game raises the move; loss = 1 - coverage(new attacks) / coverage(current attacks); score = value - loss.
    Returns the best option {kind, moves, added, value, loss, score, raised} or {"result": reason}."""
    status = tuple(m for m in s.moves if not _is_heal_attack(m))
    cur_atk = [m for m in s.moves if _is_heal_attack(m) and not C.is_dream_eater(m)]
    cov0 = _coverage(s.species, cur_atk, level, weather)
    br = C.big_root_factor()
    opts = []
    for m, _ in mc.heal_moves:
        if m in s.moves:
            continue
        raised = C.big_root_raises(m)
        opts.append(("heal", (m,), False, C.heal_value(m, br if raised and br_free else 1.0), raised))
    if mc.sleep_offer and not any(C.is_dream_eater(m) for m in s.moves):
        have = [m for m in status if m in C.sleep_moves([m])]
        sl = have[0] if have else mc.sleep_offer[0]
        opts.append(("sleep", (() if have else (sl,)), True, C.sleep_value(sl, br if br_free else 1.0), True))
    if not opts:
        return {"result": "skipped: no offer"}
    best = None
    for kind, added, de, value, raised in opts:
        st = status + added
        n = 4 - len(st) - (1 if de else 0)
        if n + (1 if de else 0) < 2:
            continue
        if weather is not None and mc.field_offers:
            atk = tuple(mc.weather_attacks[weather].get(n, ())) if n > 0 else ()
        else:
            atk = tuple(mc.best_attacks.get(n, ())) if n > 0 else ()
        loss = 1 - _coverage(s.species, atk, level, weather) / cov0 if cov0 else 0.0
        moves = atk + (("MOVE_DREAM_EATER",) if de else ()) + st
        o = {"kind": kind, "moves": moves, "added": list(added) + (["MOVE_DREAM_EATER"] if de else []),
             "value": round(value, 6), "loss": round(loss, 6), "score": round(value - loss, 6), "raised": raised}
        if best is None or (-o["score"], o["kind"] != "heal", o["moves"]) < (-best["score"], best["kind"] != "heal", best["moves"]):
            best = o
    return best if best is not None else {"result": "skipped: fewer than two attacks"}


def heal_item(s, moves, raised: bool, br_free: bool, led, consts, level: int) -> str | None:
    """R5: Big Root when the game raises the set's move and no other member holds it; else 043's role-set item, never Big Root
    (its one copy is taken, or it does nothing for the set)."""
    if raised and br_free:
        return BIG_ROOT
    item = role_set_item(s.species, tuple(moves), s.item, led, tuple(consts), level)
    if item != BIG_ROOT:
        return item
    return next((i for i in C.held_item_candidates(s.species, tuple(moves), led, tuple(consts), level) if i != BIG_ROOT), None)


def _heal_phase(play, winner, cands, levels, led, consts, wteam, weather: str | None, entries) -> tuple:
    """R6: after the field phase (or 043's loop when it is off). Each member's best set (heal_set, Big Root assumed free) orders
    the members (score, ties to the lower slot); each is then rebuilt on the team as it stands (Big Root free or not), given its
    item (heal_item), built under the copy limits and played once. Returns the winner."""
    order = []
    for slot, s in enumerate(winner):
        mc = cands[slot].get(s.variant)
        if mc is None or not getattr(mc, "heal_offers", False):
            continue
        hs = heal_set(s, mc, weather, True, levels[slot])
        if "result" in hs:
            if hs["result"] != "skipped: no offer":
                entries.append({"slot": slot + 1, "kind": "heal", "moves_before": list(s.moves), "levels": levels,
                                "result": hs["result"]})
            continue
        order.append((-hs["score"], slot))
    for _, slot in sorted(order):
        s = winner[slot]
        mc = cands[slot][s.variant]
        br_free = not any(o.item == BIG_ROOT for j, o in enumerate(winner) if j != slot)
        hs = heal_set(s, mc, weather, br_free, levels[slot])
        base = {"slot": slot + 1, "kind": hs.get("kind", "heal"), "moves_before": list(s.moves), "levels": levels}
        if "result" in hs:
            entries.append({**base, "result": hs["result"]})
            continue
        item = heal_item(s, hs["moves"], hs["raised"], br_free, led, consts, levels[slot])
        base.update({"moves": list(hs["moves"]), "added": hs["added"], "item": item, "big_root": item == BIG_ROOT,
                     "value": hs["value"], "loss": hs["loss"], "score": hs["score"]})
        alt = list(winner)
        alt[slot] = R.MemberSpec(s.species, s.variant, tuple(hs["moves"]), item, s.ability, s.ability_reason)
        alt = tuple(alt)
        alt_team = wteam(alt, levels)
        if alt_team is None:
            entries.append({**base, "result": "not buildable at these levels with the copies left; skipped"})
            continue
        fields, adopted, _ = play(alt, alt_team, f"slot {slot + 1}: {base['kind']} set")
        entries.append({**base, **fields})
        if adopted:
            winner = alt
    return winner


def _confirm(req, preset, led, consts, out, state, pool, prog, winner, finalists, levels, cands, abilities, hello, wteam) -> bool:
    from platsim.evaluate import DEFAULT_MAX_RUNS, evaluate_team, run_full_gauntlets
    from platsim.stats import mcnemar_exact

    seed, thr = str(req.seed), float(req.min_clear)
    master = f"{seed}|confirm"
    extend = preset.ci_half_width is not None
    max_runs = max(DEFAULT_MAX_RUNS, 4 * preset.confirm_min) if extend else preset.confirm_min
    attempts = []
    t0 = time.perf_counter()
    rep = ev = real = None
    lv = list(levels)
    for bump in range(MAX_CONFIRM_BUMPS + 1):
        real = R.realize(winner, lv, led, required_hms=req.required_hms)
        if isinstance(real, R.Refusal):
            raise RuntimeError(f"winner not buildable at {lv}: {real.reason}")
        prog("confirm", runs_planned=preset.confirm_min,
             detail=f"winner at levels {lv} ({req.player_policy}, {req.sampling} sampling, >= {preset.confirm_min} runs)")
        rep, ev = evaluate_team(real.team, led, pool, runs=preset.confirm_min, seed=master, player_policy=req.player_policy,
                                budget=preset.name, threshold=thr, max_runs=max_runs, extend_borderline=extend,
                                borderline_max_runs=preset.borderline_max_runs, sampling=req.sampling, floor=req.floor,
                                battle_style=req.battle_style,
                                on_batch=lambda n, w: prog("confirm", runs_done=n, runs_planned=preset.confirm_min,
                                                           best={"levels": lv, "clear_rate": round(w / max(n, 1), 4)},
                                                           detail=f"{w}/{n} cleared"))
        ok = _confirm_ok(rep, preset, thr)
        attempts.append({"levels": list(lv), "runs": rep.n_runs, "clear_rate": rep.clear_rate, "ci95": list(rep.clear_ci95),
                         "borderline": rep.borderline, "final_level_gap_max": rep.final_level_gap_max,
                         "expected_avg_final_level": rep.expected_avg_final_level, "passes_confirm_checks": ok,
                         **_run_mix(rep)})
        state.data["stages"]["confirm_attempts"] = attempts
        state.save()
        if ok or bump == MAX_CONFIRM_BUMPS or all(x >= 100 for x in lv):
            break
        gap_only = (rep.clear_rate >= thr and not rep.borderline and rep.final_level_gap_max is not None
                    and rep.final_level_gap_max > 10)
        if gap_only:  # raise the lowest members (the gap, not the rate, failed)
            low = min(lv)
            lv = [min(100, x + 1) if x == low else x for x in lv]
        else:
            lv = [min(100, x + 1) for x in lv]
    if not _confirm_ok(rep, preset, thr):
        best = Point(attempts[-1]["levels"], rep.n_runs, round(rep.clear_rate * rep.n_runs), rep.final_level_gap_max,
                     rep.expected_avg_final_level, "fail")
        return _no_qualifying(req, preset, led, consts, out, state, hello, best, winner,
                              "the confirm stage did not meet the threshold / CI / gap checks", attempts=attempts)
    # runner-up, paired on the same seeds and run count
    comparison = None
    chosen, chosen_real, chosen_rep = winner, real, rep
    if len(finalists) > 1 and finalists[1] != finalists[0]:
        ru = finalists[1]
        ru_lv = [max(a, R.member_floor(s, led) or 100) for a, s in zip(lv, ru)]
        ru_real = R.realize(ru, ru_lv, led, required_hms=req.required_hms)
        if isinstance(ru_real, R.Refusal):
            comparison = {"result": f"runner-up not buildable at {ru_lv}: {ru_real.reason}"}
        else:
            from platsim.evaluate import worker_team

            if req.sampling == "adaptive":
                # 022: the runner-up on the same method and seeds; paired by kind and seed (optimizer/pairing.py)
                from platsim.optimizer.pairing import paired_outcomes
                from platsim.sampling import run_adaptive

                prog("confirm", detail=f"runner-up at levels {ru_lv}, {rep.n_runs} runs (adaptive, paired by kind and seed)")
                ru_runs = run_adaptive(pool, worker_team(ru_real.team, led), master=master, min_runs=rep.n_runs,
                                       max_runs=rep.n_runs, target=None, player_policy=req.player_policy, floor=req.floor,
                                       battle_style=req.battle_style)
                paired = paired_outcomes(ev.results, ev.cynthia_only_results, ru_runs.full_results, ru_runs.cynthia_only_results)
                reuse = {"sampling": "adaptive", "floor": req.floor, "adaptive_runs": ru_runs}
                full2 = None
            else:
                prog("confirm", detail=f"runner-up at levels {ru_lv}, {len(ev.results)} paired runs")
                full2 = run_full_gauntlets(pool, worker_team(ru_real.team, led), master=master, min_runs=len(ev.results),
                                           max_runs=len(ev.results), target=None, player_policy=req.player_policy,
                                           battle_style=req.battle_style)
                paired = paired_outcomes_full(ev.results, full2.results)
                reuse = {"full": full2}
            cmp = mcnemar_exact(paired.a_flags, paired.b_flags) if paired.pairs else None
            comparison = {"runner_up": R.spec_to_json(ru), "runner_up_labels": [m.label() for m in ru],
                          "levels_winner": lv, "levels_runner_up": ru_lv, **_comparison_record(cmp, paired)}
            if cmp is not None and cmp.verdict == "B":
                rep2, _ = evaluate_team(ru_real.team, led, pool, runs=rep.n_runs, seed=master, player_policy=req.player_policy,
                                        budget=preset.name, threshold=thr, max_runs=rep.n_runs, battle_style=req.battle_style, **reuse)
                if _confirm_ok(rep2, preset, thr):
                    chosen, chosen_real, chosen_rep = ru, ru_real, rep2
                    comparison["switched_to_runner_up"] = True
                    lv = ru_lv
                else:
                    comparison["switched_to_runner_up"] = False
                    comparison["note"] = "runner-up better on clear rate but failed the confirm checks"
    state.data["stages"]["confirm"] = {"attempts": attempts, "comparison": comparison}
    state.data["timing"]["confirm"] = round(time.perf_counter() - t0, 1)
    state.save()
    return _report(req, preset, led, out, state, chosen, chosen_real, chosen_rep, lv, comparison, abilities)


def _canonical(x):
    """022: stage records with keys in sorted order, so result.json is byte-identical whether or not the job was
    resumed (a resumed job reloads its stage records from the checkpoint, whose key order differs from a fresh run's)."""
    return json.loads(json.dumps(x, sort_keys=True))


def _optimizer_provenance(req, preset, state: _State, extra: dict | None = None) -> dict:
    st = state.data["stages"]
    d = {
        "objective": "minimise expected average final level after Cynthia among teams with clear rate >= threshold "
                     "and final gap <= 10 (FR-016)",
        "request": {"species": state.data["fingerprint"]["species"], "min_clear": req.min_clear,
                    "seed": str(req.seed), "budget": preset.name, "legality_options": req.legality.to_dict(),
                    **({"required_hms": list(req.required_hms)} if req.required_hms else {}),
                    "battle_style": req.battle_style,  # 023
                    **({} if req.status_offers else {"status_offers": False}),  # 043
                    **({} if req.field_offers else {"field_offers": False}),  # 044a
                    **({} if req.heal_offers else {"heal_offers": False})},  # 045
        "budget_preset": {"name": preset.name, "screening_rounds": list(preset.screening_rounds),
                          "ability_screen": preset.ability_screen, "confirm_min": preset.confirm_min,
                          "ci_half_width": preset.ci_half_width, "qualifying": preset.qualifying},
        "policy_per_stage": {"calibrate": SCREEN_POLICY, "ability_screen": SCREEN_POLICY, "screen": SCREEN_POLICY,
                             "level_search": req.player_policy, "setup_check": req.player_policy, "confirm": req.player_policy,
                             "opponent": OPPONENT},
        # 022: the confirmation's sampling; the other stages keep full gauntlets
        "sampling_per_stage": {"level_search": "full", "setup_check": "full", "confirm": req.sampling, "floor": req.floor},
        "seeds": {"scheme": SCHEME, "calibrate": f"{req.seed}|calibrate", "screen": f"{req.seed}|screen",
                  "ability_screen": "abilities.screen_master(seed, slot)", "level_search": f"{req.seed}|levels",
                  "setup_check": f"{req.seed}|setup", "confirm": f"{req.seed}|confirm",
                  "candidate_sampling": f"random.Random(sha256('{req.seed}|screen-candidates'))"},
        "stages": {k: _canonical(st.get(k)) for k in ("calibrate", "prune", "ability_screen", "screen", "level_search", "confirm")},
        "level_points": [_canonical(state.data["level_points"][k]) for k in sorted(state.data["level_points"])],
        "heuristics": "candidate generation, coverage scoring and item choice are heuristics over candidates "
                      "(optimizer/candidates.py docstring); legality comes from legality/movesources.py and the ledger "
                      "and is re-checked by the independent validator; the screen's capped list is built from the base "
                      "options and every appended option (024 variable-power sets, 025 item-conditioned sets, 025 "
                      "Wide Lens/Razor Claw on base sets) is screened beyond the cap as a single-slot deviation of the "
                      "baseline (extras_screened by kind)"
                      + ("; 043: each member's role (base stats), its role sets (shapes per role) and the status-move values "
                         "that fill them are search tuning, not game facts; a role set is adopted only by the role check's "
                         "paired runs" if req.status_offers else "")
                      + ("; 044a: the field offers' scoring rule (unitless coverage gains under each weather for the setter and "
                         "its teammates, the League's Fire / Water and sand / hail chip terms; a screen's halved League damage "
                         "share minus the attack it displaces) only orders weathers, setters and screen sets; a field set is "
                         "adopted only by the role check's paired runs" if req.status_offers and req.field_offers else "")
                      + ("; 045: the heal and sleep sets' scoring rule (League-averaged heal over a 4-turn stay, Big Root's "
                         "factor, Dream Eater's assumed half-bar hit, minus the coverage the set gives up) only orders the members "
                         "and so who is offered Big Root first; a heal or sleep set is adopted only by the role check's paired runs"
                         if req.status_offers and req.heal_offers else ""),
    }
    if extra:
        d.update(extra)
    return d


def _member_notes(state: _State, specs, led) -> list[str]:
    """026 (FR-009a): one line per member whose chosen set carries filler moves (dead moves with no live replacement),
    from the prune stage's candidate summaries."""
    members = (state.stage("prune") or {}).get("members") or []
    out = []
    for slot, sp in enumerate(specs):
        summ = (members[slot] if slot < len(members) else {}).get(sp.variant) or {}
        key = "|".join(sp.moves)
        dead = summ.get("dead_moves", {}).get(key) or []
        reason = (summ.get("filler_reasons") or {}).get(key) or summ.get("no_live_reason")  # 027: the set's own reason first
        if dead and reason:
            names = ", ".join(C.display_move(m) for m in dead)
            out.append(f"{C.display_name(sp.species)}: {names} {'are' if len(dead) > 1 else 'is'} filler: {reason}")
    return out


def _report(req, preset, led, out, state, specs, real, rep, levels, comparison, abilities) -> bool:
    from platsim.legality.validator import format_violations, showdown_name, validate
    from platsim.report import write_all

    finals = [round(x) for x in rep.expected_final_levels] if rep.expected_final_levels else None
    v = validate(real.team, led, finals, required_hms=req.required_hms)
    if v:
        raise RuntimeError("the optimized team FAILED the independent legality validator (Constitution III):\n"
                           + format_violations(v))
    from platsim.report.sources import team_sources

    rep.obtained_from, rep.held_item_sources, rep.held_item_source_refs = team_sources(real.team, led)
    rep.resources = R.resource_lines(real, led)
    rep.provenance["optimizer"] = _optimizer_provenance(req, preset, state, {
        "member_defaults": member_defaults_block(real.team),  # 025
        "allocation": (state.stage("prune") or {}).get("allocation"),  # 026
        "final_levels_start": list(levels), "runner_up_comparison": comparison,
        "final_team_labels": [m.label() for m in (R.place_required_hms(specs, levels, led, req.required_hms)[0]
                                                  if req.required_hms else specs)]})
    rep.provenance["validator"] = {"violations": 0, "final_levels_checked": finals}
    rep.member_notes = _member_notes(state, specs, led)  # 026 (FR-009a)
    if req.status_offers:  # 043 (FR-011): each member's role, from the prune stage's summaries
        members = (state.stage("prune") or {}).get("members") or []
        rep.member_roles = [((members[i] if i < len(members) else {}).get(sp.variant) or {}).get("role", {}).get("role")
                            or C.role_of(sp.species)["role"] for i, sp in enumerate(specs)]
    if req.required_hms:  # 006 FR-008: the constraint the result was made under
        rep.provenance["required_hms"] = list(req.required_hms)
    if comparison and comparison.get("verdict") == "indistinguishable":
        rep.warnings.append("Winner and runner-up are statistically indistinguishable on paired runs; "
                            "the winner is the screening winner.")
    paths = write_all(rep, out, showdown_name)
    state.done("report", {"qualified": rep.qualified, "paths": {k: str(p.name) for k, p in paths.items()}})
    return rep.qualified


def _no_qualifying(req, preset, led, consts, out, state, hello, best: Point, specs, why: str, attempts=None) -> bool:
    from platsim.evaluate import _divergences, code_version_fields
    from platsim.legality.validator import showdown_name
    from platsim.report import write_all
    from platsim.report.json_report import EvaluationReport, NoQualifying

    n = max(best.n, 1)
    ci = wilson_ci(best.wins, n)
    divs, _ = _divergences()
    nq = NoQualifying(best_clear_rate=best.wins / n, best_clear_ci95=ci, best_n_runs=best.n, best_levels=list(best.levels),
                      species=[C.display_name(c) for c in consts],
                      message=f"No qualifying team found ({why})")
    rep = EvaluationReport(
        team=None, n_runs=best.n, clear_rate=best.wins / n, clear_ci95=ci, per_battle={}, champion_rate=None,
        champion_ci95=None, champion_battles=0, budget_preset=preset.name, expected_final_levels=[],
        expected_avg_final_level=best.avg_final, final_level_gap_max=best.gap, loss_causes=[],
        threshold=float(req.min_clear), qualified=False, borderline=False, player_policy=req.player_policy,
        opponent_policy=OPPONENT, seeds={"master": str(req.seed), "scheme": SCHEME}, battle_style=req.battle_style,
        decomp_commit=hello["decomp_commit"], showdown_commit=hello["showdown_commit"],
        divergence_ledger_version=hello["divergence_ledger_version"], **code_version_fields(hello),
        divergences=divs, no_qualifying=nq,
        warnings=[f"No qualifying team: {why}. Best clear rate {best.wins}/{best.n} at start levels {best.levels}."],
        provenance={"legality_options": req.legality.to_dict(), "optimizer": _optimizer_provenance(req, preset, state, {
            "member_defaults": member_defaults_block(None),  # 025
            "best_team_labels": [m.label() for m in specs], "best_team": R.spec_to_json(specs),
            "confirm_attempts": attempts}), **({"required_hms": list(req.required_hms)} if req.required_hms else {})},
    )
    write_all(rep, out, showdown_name)
    state.done("report", {"qualified": False, "no_qualifying": True})
    return False


__all__ = ["run_optimization", "default_out_dir", "job_fingerprint"]
