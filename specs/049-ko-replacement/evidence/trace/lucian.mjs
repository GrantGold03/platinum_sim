// 049 T008 (US1 scenario 2): re-score the diagnosis position (b2thr, Lucian, Weavile vs Mr. Mime, where the base and H = 1
// disagree) with matchW = 0 and each grid w, with H = 0 and 1. The base plays; scoring is read-only.
// usage (from sim/): node ../specs/049-ko-replacement/evidence/trace/lucian.mjs
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, '../../../../sim/');
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const R = JSON.parse(readFileSync(join(HERE, 'b2thr_reqs.json'), 'utf8'));
const D = JSON.parse(readFileSync(join(HERE, 'b2thr_disc.json'), 'utf8'));
const BASE = 'expectimax2-v4?kPly2=2&hitClear=1';
const base = G.playerPolicyFor(BASE), alt = G.playerPolicyFor(BASE + '&horizon=1');
const o = (w, h) => ({ ...E.V4_OPTS, kPly2: 2, hitClear: true, horizon: h, matchW: w, seedName: 'expectimax2-v4' });
let dumps = 0;
G.PLAYER_POLICIES.set(BASE, { ...base, choose(ctx) {
  const ca = alt.choose(ctx), cb = base.choose(ctx);
  const b = ctx.battle;
  if (dumps < 3 && ca !== cb && ctx.trainer.name === 'Lucian' && b.sides[1].active[0]?.species.name === 'Mr. Mime') {
    dumps++;
    const me = b.sides[0].active[0], foe = b.sides[1].active[0];
    console.log(`--- turn ${b.turn}: ${me.species.name} ${me.hp}/${me.maxhp} vs ${foe.species.name} ${foe.hp}/${foe.maxhp}`);
    for (const h of [0, 1]) for (const w of [0, 0.1, 0.25, 0.5, 1]) {
      const { acts, scores } = E.scoreActions(ctx, o(w, h), BASE);
      const best = acts[scores.indexOf(Math.max(...scores))];
      const lab = (a) => a.kind === 'move' ? a.id : `switch>${b.sides[0].pokemon[a.idx].species.name}`;
      console.log(`  H=${h} w=${w}: picks ${lab(best)}; ` + acts.map((a, i) => `${lab(a)}=${scores[i].toFixed(4)}`).filter((x) => !x.endsWith('-Infinity')).join('  '));
    }
  }
  return cb;
} });
const SEEDS = D.lost.map((x) => x[1]);
for (const seed of SEEDS) {
  if (dumps >= 3) break;
  G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed, player_policy: BASE, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
}
