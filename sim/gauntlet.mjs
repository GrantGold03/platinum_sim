// The `gauntlet` op (T035, contracts/worker-protocol.md ops 2 and 4).
//
// Runs the requested trainers in order with one persistent player party state:
//   - between battles HP, status and fainted members are restored (every battle is a fresh
//     Showdown Battle, so this is automatic); PP carries over unless
//     availability.json `pp_restore_between_battles` is true (T026; default false) (FR-012);
//     levels and exp persist; a consumed held item (berry eaten, etc.) stays consumed;
//   - turn limit or draw (Showdown tie) counts as a loss (spec Edge Cases);
//   - `stop_on_loss` (default true) stops at the first loss;
//   - `start_state` {levels, exp, pp, items} overrides the builds' starting values (op 4);
//   - with `log` "summary" or "full", each battle carries `state_before` (start_state shape).
//
// Seeds: battle i of a request uses deriveSeed(request.seed, 0, i) (sim/seeds.mjs), unless the
// request passes `seeds` (one per trainer). Every battle's seed is echoed in the result.
//
// Policies. The player may request `greedy-v1` (T049, sim/policy/greedy.mjs),
// `expectimax2-v2` (the strong player, sim/policy/expectimax2.mjs) or `expectimax2-v1` (T050, kept
// for reproducing recorded results; see the VERSIONS note there); the opponent defaults to `decomp-ai`
// (T045-T047). The player defaults to `placeholder-default`, which sends Showdown's `default`
// choice (first legal move / first legal switch). It is NOT a player policy; its name is reported
// in every result (`player_policy`, `opponent_policy`) so no result produced with it can be
// mistaken for a real evaluation. Policies register with registerPlayerPolicy /
// registerOpponentPolicy.
//   policy = { name, choose(ctx) -> Showdown choice string, afterTurn?(ctx), shiftChoice?(ctx, incoming) }
//   ctx = { gd, battle, side, request, trainer, bag (opponent bag items, mutable), members }
// 023 Shift battle style (`battle_style: 'shift'`; `'set'`, the default, is Showdown's behaviour):
// after a turn in which the trainer's active fainted and the player's did not, the trainer AI's
// replacement (chosen first, against the player's current active, as in the game) is named to
// the player policy through `shiftChoice(ctx, incoming) -> { choice: null | 'switch N', reason }`;
// on a switch the player's standing Pokemon gets Showdown's switchFlag before the switch request
// is rebuilt, so both sides switch instantly with no move between and one turn end, through the
// engine's own choice path (research R1). Policies without the hook stay. Under `set` no line of
// this path runs: results, log hashes and the replay digests are byte-identical to before 023.
import { createHash } from 'node:crypto';
import { deriveSeed } from './seeds.mjs';
import { ExpTracker } from './exp.mjs';
import { InvalidTeam, P1_NAME, newBattle, opponentMembers, playerMember } from './team.mjs';
import { greedy } from './policy/greedy.mjs';
import { expectimax2, expectimax2v2, expectimax2v4, expectimax2v5, makeExpectimax2, EXPECTIMAX2_V4, V4_OPTS } from './policy/expectimax2.mjs';
import { decompAI } from './ai/opponent.mjs';

export const PLACEHOLDER = 'placeholder-default';
const placeholder = { name: PLACEHOLDER, choose: () => 'default' };
export const PLAYER_POLICIES = new Map([[PLACEHOLDER, placeholder]]);
export const OPPONENT_POLICIES = new Map([[PLACEHOLDER, placeholder]]);
export const registerPlayerPolicy = (p) => PLAYER_POLICIES.set(p.name, p);
export const registerOpponentPolicy = (p) => OPPONENT_POLICIES.set(p.name, p);
registerPlayerPolicy(greedy); // `greedy-v1` (T049, sim/policy/greedy.mjs)
registerPlayerPolicy(expectimax2); // `expectimax2-v1` (T050, sim/policy/expectimax2.mjs, research R7)
registerPlayerPolicy(expectimax2v2); // `expectimax2-v2` (sim/policy/expectimax2.mjs VERSIONS / HORIZON)
registerPlayerPolicy(expectimax2v4); // `expectimax2-v4` (018: smaller search budget, validated reference-first)
registerPlayerPolicy(expectimax2v5); // `expectimax2-v5` (050: the v5 retune; a named player, v4 stays the default)

// 018 candidate policies (specs/018-expectimax2-v4/contracts/policy-api.md): a name of the form
// `expectimax2-v4?kRoot=4&kPly2=1&beam=1&floor=0.02` is a v4 variant with those knobs, built once, cached under the
// full name (so results name exactly what played) and seeded from the base name 'expectimax2-v4', so a candidate with
// v4's own knobs is byte-identical to v4. Only the ladder's comparison script uses these; the shipped policy is the
// plain name. Unknown keys, repeats or out-of-range values are a request error.
const CANDIDATE_KEYS = {
  kRoot: (v) => (/^\d+$/.test(v) && +v >= 1 && +v <= 32 ? +v : undefined),
  kPly2: (v) => (/^\d+$/.test(v) && +v >= 1 && +v <= 32 ? +v : undefined),
  beam: (v) => (/^\d+$/.test(v) && +v >= 1 && +v <= 5 ? +v : undefined),
  floor: (v) => (/^\d+(\.\d+)?$/.test(v) && +v >= 0 && +v <= 0.5 ? +v : undefined),
  shellBell: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 028: the reference arm of the player check
  resistBerries: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 029: the reference arm of the player check
  lum: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 033: the reference arm of the player check
  choiceLock: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 034: the reference arm of the player check
  metronome: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 035: the reference arm of the player check
  quickClaw: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 036
  zoomLens: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 036
  blackSludge: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 036
  bigRoot: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 037
  weather: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 040: the reference arm of the player check
  drainHeal: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 041
  hazards: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 042
  hitClear: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 046: the move-hit record cleared after every action (v5 R1)
  horizonAttack: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 048: each horizon step has both actives' attacks (v5 R2b)
  matchW: (v) => (/^\d(\.\d{1,2})?$/.test(v) && +v <= 2 && Math.abs(Math.round(+v * 20) - +v * 20) < 1e-9 ? +v : undefined), // 049: leaf matchup term weight, with the predicted post-KO replacement (v5 R3a)
  wFR: (v) => (/^\d(\.\d{1,2})?$/.test(v) && +v <= 2 && Math.abs(Math.round(+v * 20) - +v * 20) < 1e-9 ? +v : undefined), // 051: the leaf's value per usable trainer Full Restore (v5 retune R3, do-nothing moves)
  hzCap: (v) => (/^[012]$/.test(v) ? +v : undefined), // 053: race-capped horizon, k extra steps past floor(turns to KO)
  horizon: (v) => (/^\d$/.test(v) && +v <= 8 ? +v : undefined), // 047: end-of-turn steps rolled forward before a leaf is scored (v5 R2)
  flinchAtk: (v) => (/^(0(\.\d+)?|1(\.0+)?)$/.test(v) ? +v : undefined), // 030 diagnosis: weight on the player's own flinch odds
  crn: (v) => (v === '0' ? false : v === '1' ? true : undefined), // 030 diagnosis: common random numbers below the root
  flinch: (v) => (v === '0' ? false : v === '1' ? true : v === 'attack' || v === 'defend' ? v : undefined), // 030: reference arm; attack/defend: diagnosis
};
function parseCandidate(name) {
  const query = name.slice(EXPECTIMAX2_V4.length + 1);
  if (!query) throw new RequestError('invalid_policy', `invalid expectimax2-v4 candidate ${name}: empty query`);
  const knobs = {};
  for (const part of query.split('&')) {
    const eq = part.indexOf('=');
    const key = eq >= 0 ? part.slice(0, eq) : part;
    const parse = CANDIDATE_KEYS[key];
    if (!parse) throw new RequestError('invalid_policy', `invalid expectimax2-v4 candidate ${name}: unknown key ${key}`);
    if (key in knobs) throw new RequestError('invalid_policy', `invalid expectimax2-v4 candidate ${name}: repeated key ${key}`);
    const value = eq >= 0 ? parse(part.slice(eq + 1)) : undefined;
    if (value === undefined) throw new RequestError('invalid_policy', `invalid expectimax2-v4 candidate ${name}: bad value for ${key}`);
    knobs[key] = value;
  }
  return knobs;
}
/** The player policy for a request's `player_policy`: a registered name, or an expectimax2-v4 candidate. */
export function playerPolicyFor(name) {
  const registered = PLAYER_POLICIES.get(name);
  if (registered) return registered;
  if (typeof name === 'string' && name.startsWith(`${EXPECTIMAX2_V4}?`)) {
    const policy = makeExpectimax2(name, { ...V4_OPTS, ...parseCandidate(name), seedName: EXPECTIMAX2_V4 });
    PLAYER_POLICIES.set(name, policy);
    return policy;
  }
  throw new RequestError('internal', `unknown player_policy ${name} (known: ${[...PLAYER_POLICIES.keys()].filter((k) => !k.includes('?'))})`);
}
registerOpponentPolicy(decompAI); // `decomp-ai`: the game's trainer AI (T045-T047, sim/ai/opponent.mjs)

export const BATTLE_STYLES = ['set', 'shift']; // 023
export const DEFAULT_TURN_LIMIT = 1000; // Showdown's own hard limit (pokemon-showdown/sim/battle.ts:1843)

export class RequestError extends Error {
  constructor(kind, msg) { super(msg); this.kind = kind; }
}

function findTrainer(gd, name) {
  const n = String(name).toLowerCase();
  const t = gd.trainers.find((x) => x.key === n || x.name.toLowerCase() === n);
  if (!t) throw new RequestError('invalid_team', `unknown trainer ${name}`);
  return t;
}

export const stripTimestamps = (lines) => lines.filter((l) => !l.startsWith('|t:|'));
const hashLog = (lines) => `sha256:${createHash('sha256').update(stripTimestamps(lines).join('\n')).digest('hex')}`;

function snapshot(party) {
  return {
    levels: party.map((m) => m.level),
    exp: party.map((m) => m.exp),
    pp: party.map((m) => [...m.pp]),
    moves: party.map((m) => [...m.moves]),
    items: party.map((m) => m.itemRec?.key ?? null),
  };
}

// Read PP and held item back from the finished battle into the party state.
function collect(gd, battle, party) {
  for (const p of battle.sides[0].pokemon) {
    const m = party[p.platsimSlot];
    m.pp = p.baseMoveSlots.map((s) => s.pp);
    // A held item Showdown knows that is gone at the end (eaten berry, used Focus Sash, Fling)
    // is consumed. A knocked-off item comes back after the battle in gen 4 (Showdown
    // `itemKnockedOff`). No League mon has Thief/Covet/Trick/Knock Off/Pluck/Bug Bite
    // (trainers.json), so the player cannot lose an item to the opponent.
    const sdItem = m.itemRec ? gd.sdItem.get(m.itemRec.key) : undefined;
    if (sdItem && !p.item && !p.itemKnockedOff) m.itemRec = null;
  }
}

// 023: the Shift offer. Called when the trainer must replace a fainted Pokemon and the player
// need not (`!p1.requestState && p2.requestState === 'switch'`), with the trainer's choice `c2`
// already made (the game's order: the AI picks against the player's current active, then the
// prompt). Returns p1's choice string: '' to stay (today's path exactly) or 'switch N' after the
// engine was told to expect it (switchFlag set BEFORE makeRequest, sim/side.ts:1118-1125). The
// game's gate (battle_controller_player.c:4144-4160): the player's active is standing and the
// player has a replacement with HP; the trainer having another Pokemon is implied by its request.
export const shiftWanted = (p1, p2) => !p1.requestState && p2.requestState === 'switch';
export function shiftOffer(battle, playerPolicy, ctx, c2, trainer, rec) {
  const [p1, p2] = battle.sides;
  const m = /^switch (\d+)$/.exec(c2);
  if (!m) return '';
  const incoming = p2.pokemon[Number(m[1]) - 1];
  const active = p1.active[0];
  if (!incoming || !active || active.hp <= 0) return '';
  const bench = p1.pokemon.filter((p) => !p.isActive && p.hp > 0);
  if (bench.length === 0) return '';
  rec.offers += 1;
  const ans = playerPolicy.shiftChoice?.(ctx, incoming) ?? { choice: null, reason: 'no hook' };
  const choice = ans.choice ?? null;
  const reason = String(ans.reason ?? '');
  let target = null;
  if (choice !== null) {
    const sm = /^switch (\d+)$/.exec(String(choice));
    target = sm ? p1.pokemon[Number(sm[1]) - 1] : null;
    if (!target || target.isActive || target.hp <= 0) throw new Error(`shiftChoice: illegal answer ${choice} from ${playerPolicy.name}`);
  }
  const answer = target ? `switches to ${target.species.name}` : 'stays';
  battle.add('-message', `shift: ${trainer.name} is about to send in ${incoming.species.name}; player ${answer} (${reason})`);
  rec.events.push({ turn: battle.turn, incoming: incoming.species.name, answer: target ? target.species.name : 'stay', reason });
  if (!target) return '';
  rec.switches += 1;
  active.switchFlag = true;
  battle.makeRequest('switch');
  return choice;
}

export function runGauntlet(gd, req) {
  const playerPolicy = playerPolicyFor(req.player_policy ?? PLACEHOLDER); // 018: registered names and v4 candidates
  const oppPolicy = OPPONENT_POLICIES.get(req.opponent_policy ?? 'decomp-ai'); // default: the game's AI (spec FR-010)
  if (!oppPolicy) throw new RequestError('internal', `unknown opponent_policy ${req.opponent_policy}`);
  if (!Array.isArray(req.team) || req.team.length < 1 || req.team.length > 6) {
    throw new RequestError('invalid_team', `team must have 1-6 members, got ${req.team?.length}`);
  }
  if (typeof req.seed !== 'string' && !Array.isArray(req.seeds)) throw new RequestError('internal', 'seed is required');
  const trainerNames = req.trainers ?? ['aaron', 'bertha', 'flint', 'lucian', 'cynthia'];
  const trainers = trainerNames.map((n) => findTrainer(gd, n));
  const logMode = req.log ?? 'none';
  const stopOnLoss = req.stop_on_loss ?? true;
  const turnLimit = req.turn_limit ?? DEFAULT_TURN_LIMIT;
  const ppRestore = gd.availability?.pp_restore_between_battles === true;
  const battleStyle = req.battle_style ?? 'set';
  if (!BATTLE_STYLES.includes(battleStyle)) throw new RequestError('internal', `unknown battle_style ${req.battle_style}`);
  const shift = battleStyle === 'shift';

  const ss = req.start_state;
  let party;
  try {
    party = req.team.map((b, i) => playerMember(gd, b, i, ss ? {
      level: ss.levels?.[i], exp: ss.exp?.[i], pp: ss.pp?.[i], moves: ss.moves?.[i], item: ss.items ? ss.items[i] : undefined,
    } : {}));
  } catch (e) {
    throw e instanceof InvalidTeam ? new RequestError('invalid_team', e.message) : e;
  }

  const battles = [];
  const expEvents = [];
  const fullLogs = [];
  let cleared = true;
  for (const [i, trainer] of trainers.entries()) {
    if (ppRestore && i > 0) for (const m of party) m.pp = m.moves.map((k) => gd.moves[k].pp);
    const seed = req.seeds?.[i] ?? deriveSeed(req.seed, 0, i);
    const before = snapshot(party);
    const opponent = opponentMembers(gd, trainer);
    const battle = newBattle(gd, { seed, player: party, opponent });
    // The turn-1 requests were built inside the Battle constructor, before fixupSide reset PP
    // (Showdown's 3 PP Ups, carried-over PP). Rebuild them from the live state so a policy that
    // reads `request` (pp, disabled) sees what Showdown will validate against. Found by T049:
    // with carried-over PP 0 the stale request offered a move Showdown then rejected.
    battle.makeRequest();
    new ExpTracker(gd, battle, party, { trainerBattle: true, battleIndex: i, events: expEvents });
    const bag = [...trainer.bag_items];
    const ctxFor = (side) => ({ gd, battle, side, request: side.activeRequest, trainer, bag,
      members: side === battle.sides[0] ? party : opponent });

    let end = null;
    const shiftRec = shift ? { offers: 0, switches: 0, events: [] } : null;
    while (!battle.ended) {
      if (battle.turn > turnLimit) { end = 'turn_limit'; break; }
      const [p1, p2] = battle.sides;
      let c1 = p1.requestState ? playerPolicy.choose(ctxFor(p1)) : '';
      const c2 = p2.requestState ? oppPolicy.choose(ctxFor(p2)) : '';
      if (shift && shiftWanted(p1, p2)) {
        c1 = shiftOffer(battle, playerPolicy, ctxFor(p1), c2, trainer, shiftRec);
      }
      battle.makeChoices(c1, c2);
      playerPolicy.afterTurn?.(ctxFor(p1));
      oppPolicy.afterTurn?.(ctxFor(p2));
    }
    if (!end) end = battle.winner === P1_NAME ? 'win' : battle.winner ? 'loss' : 'tie';
    const won = end === 'win';
    collect(gd, battle, party);
    const rec = { trainer: trainer.name.toLowerCase(), won, end, turns: battle.turn, seed, log_hash: hashLog(battle.log) };
    if (logMode === 'summary' || logMode === 'full') rec.state_before = before;
    if (shiftRec) rec.shift = shiftRec; // 023: only under Shift (Set results stay byte-identical)
    battles.push(rec);
    if (logMode === 'full') fullLogs.push(stripTimestamps(battle.log));
    if (!won) {
      cleared = false;
      if (stopOnLoss) break;
    }
  }
  if (battles.length < trainers.length) cleared = false;

  const final = snapshot(party);
  return {
    cleared,
    battles,
    final_levels: final.levels,
    final_state: final,
    exp_events: expEvents,
    log: logMode === 'full' ? fullLogs : null,
    player_policy: playerPolicy.name,
    opponent_policy: oppPolicy.name,
    pp_restore_between_battles: ppRestore,
    turn_limit: turnLimit,
    ...(shift ? { battle_style: 'shift' } : {}), // 023: echoed only under Shift
  };
}
