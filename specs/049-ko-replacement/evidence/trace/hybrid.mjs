// Scratch experiment (R3): base policy everywhere, H = 1's choice only when the trainer is Lucian and the foe is MODE's species
// (or everywhere for Lucian with MODE=lucian). Outputs per-index cleared and lost-at for pairing with the base cache.
import { readFileSync, writeFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const P = '/tmp/claude-1000/s/467657096261/scratchpad/';
const R = JSON.parse(readFileSync(P + 'b2thr_reqs.json', 'utf8'));
const SEEDS = JSON.parse(readFileSync(P + 'b2thr_seeds.json', 'utf8'));
const [start, count, mode, out] = process.argv.slice(2);
const BASE = 'expectimax2-v4?kPly2=2&hitClear=1', ALT = BASE + '&horizon=1';
const base = G.playerPolicyFor(BASE), alt = G.playerPolicyFor(ALT);
let flips = 0;
G.PLAYER_POLICIES.set(BASE, { ...base, choose(ctx) {
  const foe = ctx.battle.sides[1].active[0]?.species.name;
  if (ctx.trainer.name === 'Lucian' && !ctx.request?.forceSwitch && (mode === 'lucian' || foe === mode)) {
    const ca = alt.choose(ctx), cb = base.choose(ctx);
    if (ca !== cb) flips++;
    return ca;
  }
  return base.choose(ctx);
} });
const res = [];
for (let i = +start; i < +start + +count; i++) {
  const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed: SEEDS[i], player_policy: BASE, opponent_policy: R.opp, stop_on_loss: true, log: 'none', battle_style: 'shift' });
  res.push([i, !!r.cleared, r.battles.find((x) => !x.won)?.trainer ?? null]);
}
writeFileSync(out, JSON.stringify({ flips, res }));
