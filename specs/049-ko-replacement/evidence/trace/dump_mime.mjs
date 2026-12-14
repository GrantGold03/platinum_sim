// Scratch diagnostic (R3): dump scores and field at Lucian T4 Weavile vs Mr. Mime where base and H = 1 disagree.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const P = '/tmp/claude-1000/s/467657096261/scratchpad/';
const R = JSON.parse(readFileSync(P + 'b2thr_reqs.json', 'utf8'));
const SEEDS = JSON.parse(readFileSync(P + 'b2thr_seeds.json', 'utf8'));
const D = JSON.parse(readFileSync(P + 'b2thr_disc.json', 'utf8'));
const BASE = 'expectimax2-v4?kPly2=2&hitClear=1', ALT = BASE + '&horizon=1';
const base = G.playerPolicyFor(BASE), alt = G.playerPolicyFor(ALT);
const oB = { ...E.V4_OPTS, kPly2: 2, hitClear: true, seedName: 'expectimax2-v4' };
const oA = { ...oB, horizon: 1 };
let dumps = 0;
const mon = (p) => `${p.species.name} ${p.hp}/${p.maxhp} st=${p.status || '-'} item=${p.item || '-'} boosts=${JSON.stringify(Object.fromEntries(Object.entries(p.boosts).filter(([, v]) => v)))} vol=${Object.keys(p.volatiles).join(',')} moves=${p.moveSlots.map((m) => m.id + ':' + m.pp).join(',')}`;
G.PLAYER_POLICIES.set(BASE, { ...base, choose(ctx) {
  const ca = alt.choose(ctx), cb = base.choose(ctx);
  const b = ctx.battle;
  if (dumps < 3 && ca !== cb && ctx.trainer.name === 'Lucian' && b.sides[1].active[0]?.species.name === 'Mr. Mime') {
    dumps++;
    console.log(`--- turn ${b.turn} weather=${b.field.weather || '-'} base=${cb} alt=${ca}`);
    for (const s of b.sides) { console.log(` side ${s.id} cond=${JSON.stringify(Object.fromEntries(Object.entries(s.sideConditions).map(([k, v]) => [k, v.duration ?? v.layers ?? 1])))}`); for (const p of s.pokemon) console.log('   ' + (p.isActive ? '*' : ' ') + mon(p)); }
    for (const [tag, o, nm] of [['base', oB, BASE], ['H=1', oA, ALT]]) {
      const { acts, scores } = E.scoreActions(ctx, o, nm);
      console.log(`  ${tag}: ` + acts.map((a, i) => `${a.choice}${a.id ? '(' + a.id + ')' : ''}=${scores[i].toFixed(4)}`).join('  '));
    }
    const log = b.log.filter((l) => /^\|(move|switch|-damage|-heal|-sidestart|-sideend|-boost|-status|turn)\|/.test(l));
    console.log('  recent: ' + log.slice(-14).join(' / '));
  }
  return cb;
} });
for (const [i] of D.lost.slice(0, 30)) {
  if (dumps >= 3) break;
  G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: SEEDS[i], player_policy: BASE, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
}
