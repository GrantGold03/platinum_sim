// Scratch (R3): print the Lucian battle, base vs hybrid (H = 1 choice vs Mr. Mime only), for given indices.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const P = '/tmp/claude-1000/s/467657096261/scratchpad/';
const R = JSON.parse(readFileSync(P + 'b2thr_reqs.json', 'utf8'));
const SEEDS = JSON.parse(readFileSync(P + 'b2thr_seeds.json', 'utf8'));
const BASE = 'expectimax2-v4?kPly2=2&hitClear=1', ALT = BASE + '&horizon=1';
const base = G.playerPolicyFor(BASE), alt = G.playerPolicyFor(ALT);
let hybrid = false;
G.PLAYER_POLICIES.set(BASE, { ...base, choose(ctx) {
  const foe = ctx.battle.sides[1].active[0]?.species.name;
  if (hybrid && ctx.trainer.name === 'Lucian' && !ctx.request?.forceSwitch && foe === 'Mr. Mime') { const ca = alt.choose(ctx); base.choose(ctx); return ca; }
  return base.choose(ctx);
} });
for (const i of process.argv.slice(2).map(Number)) {
  for (const h of [false, true]) {
    hybrid = h;
    const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: SEEDS[i], player_policy: BASE, opponent_policy: R.opp, stop_on_loss: true, log: 'full', battle_style: 'shift' });
    const li = r.battles.findIndex((x) => x.trainer === 'lucian'); const b = { ...r.battles[li], log: r.log[li] };
    const lines = (b.log ?? []).filter((l) => /^\|(move|switch|faint|turn|-heal|-sidestart)\|/.test(l)).map((l) => l.replace(/\|\[from\].*$/, '').replace(/p[12]a: /g, ''));
    console.log(`#${i} ${h ? 'HYBRID' : 'BASE'} won=${b.won} turns=${b.turns}\n  ` + lines.slice(0, 70).join(' ').replace(/\|turn\|/g, '\n  T'));
  }
}
