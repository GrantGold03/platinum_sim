// T050: expectimax2-v1 checks (1-2); expectimax2-v2 checks at the end.
//  1. Hypothetical-state model vs live battle: at real p1 decision points the game AI run on a
//     SHADOW copy of the current state (the path ply 2 uses) chooses exactly what it chooses on
//     the live battle through the live adapter, for the same RNG seeds. Positive control: on a
//     shadow whose opponent active is at 1 HP the AI's choice changes (Full Restore / switch), so
//     the shadow's modelled fields are really what the AI reads.
//  2. Plumbing on a hand-built position: every legal action gets a finite score and the policy
//     picks the super-effective KO move.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runGauntlet, PLAYER_POLICIES, registerPlayerPolicy } from '../gauntlet.mjs';
import { AIRng } from '../ai/choose.mjs';
import { DECOMP_AI } from '../ai/opponent.mjs';
import { expectimax2, makeContext, scoreActions, _internal, PARAMS, STATS, V1_OPTS, V2_OPTS, V4_OPTS, EXPECTIMAX2_V4, expectimax2v4 } from '../policy/expectimax2.mjs';
import { B, gd, leagueBattle } from './ai_fixtures.mjs';
import { loadTeam } from '../bench.mjs';

const TEAM = JSON.parse(readFileSync(new URL('../../tests/fixtures/policy_benchmark_team.json', import.meta.url), 'utf8')).team;
const key = (a) => `${a.kind}${a.slot ?? ''}${a.idx ?? ''}`;

test('AI on a shadow of the current state == AI on the live battle (same seeds)', (t) => {
  const inner = PLAYER_POLICIES.get('expectimax2-v1');
  let n = 0, agree = 0, changed = 0, controls = 0;
  const disagreements = [];
  registerPlayerPolicy({ name: 'shadow-probe', choose(ctx) {
    if (ctx.request?.active && !ctx.request.forceSwitch && ctx.battle.p2.requestState === 'move') {
      const X = makeContext(ctx);
      const T = _internal.cloneState(X.root);
      const vSh = _internal.viewOf(X, T);
      for (let k = 0; k < 4; k++) {
        const a = _internal.aiDecide(X, X.root, X.rootView, new AIRng(77 + k));
        const b = _internal.aiDecide(X, T, vSh, new AIRng(77 + k));
        n++;
        if (key(a) === key(b)) agree++; else disagreements.push([ctx.battle.turn, key(a), key(b)]);
      }
      // positive control: opponent active at 1 HP in the shadow
      const L = _internal.cloneState(X.root);
      const o = L.sides[1].mons[L.sides[1].active];
      if (o.hp > 1 && L.items.trainerItems.some((x) => x)) {
        controls++;
        o.hp = 1;
        const c = _internal.aiDecide(X, L, _internal.viewOf(X, L), new AIRng(77));
        const r = _internal.aiDecide(X, X.root, X.rootView, new AIRng(77));
        if (key(c) !== key(r)) changed++;
      }
    }
    return inner.choose(ctx);
  } });
  for (let i = 0; i < 2; i++) runGauntlet(gd, { team: TEAM, seed: `shadow-${i}`, player_policy: 'shadow-probe', opponent_policy: DECOMP_AI, stop_on_loss: false });
  t.diagnostic(`shadow==live ${agree}/${n}; 1-HP control changed the AI choice in ${changed}/${controls} positions`);
  assert.ok(n > 100, `only ${n} comparisons`);
  assert.deepEqual(disagreements, []);
  assert.equal(agree, n);
  assert.ok(controls > 10 && changed > controls / 2, `control changed ${changed}/${controls}`);
});

test('hand position: finite scores for every action; the super-effective move is chosen', () => {
  // Aaron's lead is Yanmega (Bug/Flying, res/trainers/data/elite_four_aaron.json:16).
  const { battle, trainer, p1 } = leagueBattle('elite_four_aaron', [
    B('infernape', 60, ['close_combat', 'flame_wheel', 'mach_punch', 'taunt'], 'ABILITY_BLAZE'),
    B('luxray', 60, ['thunder_fang', 'crunch', 'spark', 'scary_face'], 'ABILITY_INTIMIDATE'),
  ]);
  const ctx = { gd, battle, side: p1, request: p1.activeRequest, trainer };
  const { acts, scores, opp } = scoreActions(ctx);
  assert.deepEqual(acts.map((a) => a.choice), ['move 1', 'move 2', 'move 3', 'move 4', 'switch 2']);
  assert.ok(scores.every(Number.isFinite), JSON.stringify(scores));
  assert.ok(opp.length >= 1 && Math.abs(opp.reduce((s, x) => s + x.p, 0) - 1) < 1e-9);
  // Flame Wheel (Fire) is 2x on Bug/Flying; Close Combat and Mach Punch (Fighting) are 0.25x.
  assert.equal(expectimax2.choose(ctx), 'move 2');
  assert.ok(scores[1] > scores[0] && scores[1] > scores[2], JSON.stringify(scores));
});

// expectimax2-v2 (VERSIONS / HORIZON in sim/policy/expectimax2.mjs). The position is the start of
// the measured switch loop on the smoke-run finalist: Cynthia's Spiritomb (lead) at 65/143 HP vs our
// Infernape at 71/179; Flamethrower (Flame Plate) KOs Spiritomb in most rolls and Infernape moves
// first. v1 delays the KO (switches out: the replacement's turn would be inside its horizon); v2 takes
// the KO with a Fire move. The v1 half is the positive control that the position shows the bug.
function spiritombPosition() {
  const { battle, trainer, p1, p2 } = leagueBattle('champion_cynthia', [
    B('infernape', 59, ['fire_blast', 'flamethrower', 'close_combat', 'fire_punch'], 'ABILITY_BLAZE', 'flame_plate'),
    B('staraptor', 58, ['brave_bird', 'pluck', 'wing_attack', 'close_combat'], 'ABILITY_INTIMIDATE', 'sky_plate'),
    B('luxray', 58, ['thunderbolt', 'ice_fang', 'crunch', 'fire_fang'], 'ABILITY_RIVALRY', 'zap_plate'),
    B('garchomp', 59, ['earthquake', 'dragon_claw', 'stone_edge', 'aerial_ace'], 'ABILITY_SAND_VEIL', 'sitrus_berry'),
    B('gyarados', 58, ['aqua_tail', 'waterfall', 'ice_fang', 'strength'], 'ABILITY_INTIMIDATE', 'sitrus_berry'),
    B('gardevoir', 58, ['psychic', 'shadow_ball', 'magical_leaf', 'ice_punch'], 'ABILITY_SYNCHRONIZE', 'mind_plate'),
  ]);
  assert.equal(p2.active[0].species.id, 'spiritomb');
  p1.active[0].hp = 71;
  p2.active[0].hp = 65;
  battle.makeRequest();
  return { gd, battle, side: p1, request: p1.activeRequest, trainer };
}

test('v2 takes the KO that v1 delays by switching (horizon fix); v1 still switches (control)', () => {
  const v1 = PLAYER_POLICIES.get('expectimax2-v1');
  const v2 = PLAYER_POLICIES.get('expectimax2-v2');
  assert.ok(v1 && v2 && v1 !== v2);
  const c1 = v1.choose(spiritombPosition());
  const c2 = v2.choose(spiritombPosition());
  assert.match(c1, /^switch /, `v1 chose ${c1}`);
  const ctx = spiritombPosition();
  const fire = new Set(['fireblast', 'flamethrower', 'firepunch']);
  const slot = Number(c2.split(' ')[1]) - 1;
  assert.ok(c2.startsWith('move ') && fire.has(ctx.side.active[0].moveSlots[slot].id), `v2 chose ${c2}`);
});

test('v2 options: koStop and the fitted leaf weights; v1 options are the recorded ones', () => {
  assert.deepEqual({ ...V1_OPTS }, { koStop: false });
  assert.deepEqual({ ...V2_OPTS }, { koStop: true, wAlive: 0.25, wFR: 0.1 });
  assert.equal(PARAMS.W_ALIVE, 1.0); // v1's weight, used when an option is absent
  assert.equal(PARAMS.W_FR, 0.45);
});

// Feature 017 (FR-006, FR-007; contracts/policy-and-bench.md): the policy's damage tables read the root adapter's
// per-decision memo (015 damageInput) and copy the structs before fix(); fromShowdown is no longer imported.
test('017 damage inputs from the root adapter\'s memo: at most one conversion per live Pokemon and one field per side per decision; dropped between decisions; fromShowdown not imported', () => {
  const ctx = spiritombPosition();
  const r1 = scoreActions(ctx, V2_OPTS, 'expectimax2-v2');
  const ai = r1.X.rootView.ai;
  const cs1 = { ...ai.cacheStats };
  const alive = ctx.battle.sides.flatMap((s) => s.pokemon).filter((p) => p.hp > 0).length;
  assert.equal(cs1.decisions, 1, 'a fresh mirror adapter: this decision is its first');
  assert.ok(cs1.builds >= 2 && cs1.builds <= alive, `battler builds ${cs1.builds} (alive ${alive})`);
  assert.ok(cs1.fieldBuilds >= 1 && cs1.fieldBuilds <= 2, `field builds ${cs1.fieldBuilds}`);
  assert.ok(cs1.hits > cs1.builds, `hits ${cs1.hits} > builds ${cs1.builds}`);
  const entries = [...r1.X.dmg.values()].reduce((n, m) => n + m.size, 0); // 038: X.dmg is nested (packed number -> rest string)
  assert.ok(entries > 20, `${entries} damage-table entries`);
  assert.ok(cs1.hits >= entries, `hits ${cs1.hits} >= table entries ${entries}: the memo served every entry`);
  const r2 = scoreActions(ctx, V2_OPTS, 'expectimax2-v2');
  assert.equal(r2.X.rootView.ai, ai, 'the per-battle mirror adapter is reused');
  const cs2 = ai.cacheStats;
  assert.equal(cs2.decisions, 2);
  assert.ok(cs2.builds - cs1.builds >= 2, 'the conversions were dropped at the decision boundary and rebuilt');
  const src = readFileSync(new URL('../policy/expectimax2.mjs', import.meta.url), 'utf8');
  const imp = src.match(/^import \{([^}]*)\} from '\.\.\/damage\.mjs';$/m);
  assert.ok(imp, 'the policy imports from ../damage.mjs');
  assert.ok(!/\bfromShowdown\b/.test(imp[1]), `fromShowdown still imported: ${imp[0]}`);
});

// Feature 017 (FR-008; contracts/policy-and-bench.md): turn-order facts once per state, one speed pair per view.
test('017 speedInfo once per state: calls <= ply-2 nodes + root actions + 1; one speed pair on the root adapter', () => {
  const ctx = spiritombPosition();
  const s0 = STATS.speedInfo;
  const { X, acts } = scoreActions(ctx, V2_OPTS, 'expectimax2-v2');
  const calls = STATS.speedInfo - s0;
  assert.ok(calls > 0, 'speedInfo was used');
  assert.ok(calls <= X.nodes + acts.length + 1, `${calls} speedInfo calls for ${X.nodes} ply-2 nodes and ${acts.length} root actions`);
  assert.ok(X.rootView.ai.cacheStats.speedPairs <= 1, `root adapter built ${X.rootView.ai.cacheStats.speedPairs} speed pairs in its first decision`);
  assert.ok(X.rootView.ai.cacheStats.speedPairHits > 0, 'the root samples and the root turn resolution shared it');
});

// Feature 018 (contracts/policy-api.md): the search budget as version options; expectimax2-v4.
test('018 version options: v1/v2 unchanged, V4_OPTS, the floor counter, root samples and beam bounds', () => {
  assert.deepEqual({ ...V1_OPTS }, { koStop: false });
  assert.deepEqual({ ...V2_OPTS }, { koStop: true, wAlive: 0.25, wFR: 0.1 });
  assert.deepEqual({ ...V4_OPTS }, { koStop: true, wAlive: 0.25, wFR: 0.1, kRoot: 4, kPly2: 1, beam: 2, floor: 0.05, flinch: 'defend', weather: true, drainHeal: true, hazards: true }); // the 018 ladder's result; 030: the foe's flinches, v4 only; 040: weather; 041: drains and heals; 042: hazards
  assert.ok(Object.isFrozen(V4_OPTS));
  assert.equal(EXPECTIMAX2_V4, 'expectimax2-v4');
  assert.equal(expectimax2v4.name, EXPECTIMAX2_V4);
  const f0 = STATS.floored;
  const r2 = scoreActions(spiritombPosition(), V2_OPTS, 'expectimax2-v2');
  assert.equal(STATS.floored, f0, 'v2 never floors a branch');
  assert.ok(r2.acts.some((a) => a.kind === 'switch'), 'the position offers switches');
  const r4 = scoreActions(spiritombPosition(), V4_OPTS, EXPECTIMAX2_V4);
  // The floor: over one Aaron battle v4 leaf-values some low-weight first-ply branches; v2 never does.
  const one = (pol) => runGauntlet(gd, { team: loadTeam('bench'), seed: 'prof-a-bench-0', player_policy: pol, opponent_policy: DECOMP_AI, stop_on_loss: false, trainers: ['aaron'] });
  const f1 = STATS.floored; one('expectimax2-v2'); assert.equal(STATS.floored, f1, 'v2 never floors');
  one(EXPECTIMAX2_V4); assert.ok(STATS.floored > f1, `v4 floored ${STATS.floored - f1} branches over one Aaron battle`);
  const moveScores = r4.acts.map((a, i) => [a, r4.scores[i]]).filter(([a]) => a.kind === 'move').map(([, s]) => s);
  assert.ok(moveScores.length > 0 && moveScores.every(Number.isFinite), JSON.stringify(moveScores));
  const searchedSwitches = r4.acts.filter((a, i) => a.kind === 'switch' && Number.isFinite(r4.scores[i])).length;
  assert.ok(searchedSwitches <= V4_OPTS.beam, `${searchedSwitches} switches searched, beam ${V4_OPTS.beam}`);
  assert.ok(r4.opp.length <= V4_OPTS.kRoot, `${r4.opp.length} distinct root predictions, kRoot ${V4_OPTS.kRoot}`);
});
