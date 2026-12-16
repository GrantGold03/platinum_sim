// Scratch (051 research R1): at chosen positions, score every root action under several option sets, real and patched copy.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const C = await import('/tmp/claude-1000/s/467657096261/scratchpad/d051/simcopy/policy/expectimax2.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [team, gi, trainer, turnsArg] = [process.argv[2], +process.argv[3], process.argv[4], process.argv[5]];
const turns = new Set(turnsArg.split(',').map(Number));
const R = JSON.parse(readFileSync(`/tmp/claude-1000/s/467657096261/scratchpad/d051/${team}_reqs.json`, 'utf8'));
const NAME = 'expectimax2-v5';
const inner = G.playerPolicyFor(NAME);
const REF = { ...E.V4_OPTS, kPly2: 2, seedName: 'expectimax2-v4' };
const sets = [['v5', E, E.V5_OPTS], ['v5 noFRLeaf', C, { ...E.V5_OPTS, noFRLeaf: true }], ['ref', E, REF], ['ref noFRLeaf', C, { ...REF, noFRLeaf: true }], ['v5 H=0', E, { ...E.V5_OPTS, horizon: 0 }]];
const mon = (p) => `${p.species.name} ${p.hp}/${p.maxhp}${p.status ? ' ' + p.status : ''}`;
G.PLAYER_POLICIES.set(NAME, { ...inner, choose(ctx, ...rest) {
  const c = inner.choose(ctx, ...rest);
  const b = ctx.battle;
  if (ctx.trainer.name.toLowerCase().includes(trainer) && turns.has(b.turn)) {
    console.log(`--- ${ctx.trainer.name} T${b.turn} chose ${c}: ${mon(b.sides[0].active[0])} vs ${mon(b.sides[1].active[0])} foeSide=${Object.keys(b.sides[1].sideConditions)} mySlot=${JSON.stringify(b.sides[0].slotConditions?.[0] ?? {})}`);
    for (const [tag, M, o] of sets) {
      const { acts, scores } = M.scoreActions(ctx, o, NAME);
      console.log(`  ${tag.padEnd(13)} ` + acts.map((a, i) => `${a.kind === 'switch' ? 'sw' + a.idx : a.id ?? a.choice}=${scores[i] == null ? '-' : scores[i].toFixed(3)}`).join(' '));
    }
  }
  return c;
} });
G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: R.seeds[gi], player_policy: NAME, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
