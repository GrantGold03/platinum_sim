// Scratch diagnostic (R3): counterfactual decisions. Play the base policy; at each move/switch decision also ask the
// H = 1 policy (same position) and tally disagreements by trainer and kind. Positive control: base clears match the cache.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [reqFile, cacheFile, start, count, altQ] = process.argv.slice(2);
const R = JSON.parse(readFileSync(reqFile, 'utf8'));
const cache = JSON.parse(readFileSync(cacheFile, 'utf8'));
const SEEDS = JSON.parse(readFileSync('/tmp/claude-1000/s/467657096261/scratchpad/b2thr_seeds.json', 'utf8'));
const BASE = 'expectimax2-v4?kPly2=2&hitClear=1';
const ALT = altQ ?? 'expectimax2-v4?kPly2=2&hitClear=1&horizon=1';
const base = G.playerPolicyFor(BASE); const alt = G.playerPolicyFor(ALT);
const T = {}; const EX = []; let decisions = 0, dis = 0;
const label = (ctx, c) => {
  const req = ctx.request; const b = ctx.battle;
  const mv = /^move (\d)/.exec(c); if (mv && req?.active?.[0]) return req.active[0].moves[+mv[1] - 1].id;
  const sw = /^switch (\d)/.exec(c); if (sw) return 'switch>' + b.sides[0].pokemon[+sw[1] - 1]?.species.name;
  return c;
};
G.PLAYER_POLICIES.set(BASE, { ...base, choose(ctx) {
  const ca = alt.choose(ctx);
  const cb = base.choose(ctx);
  if (!ctx.request?.forceSwitch && ctx.request?.active?.[0]) {
    decisions++;
    const tr = ctx.trainer.name; T[tr] ??= { n: 0, dis: 0, kinds: {} }; T[tr].n++;
    if (ca !== cb) {
      dis++; T[tr].dis++;
      const lb = label(ctx, cb), la = label(ctx, ca);
      const kind = `${lb.startsWith('switch') ? 'switch' : 'move'}->${la.startsWith('switch') ? 'switch' : 'move'}`;
      T[tr].kinds[kind] = (T[tr].kinds[kind] ?? 0) + 1;
      const me = ctx.battle.sides[0].active[0]; const foe = ctx.battle.sides[1].active[0];
      const pct = (p) => `${p.species.name}:${Math.round(100 * p.hp / p.maxhp)}${p.status ? '/' + p.status : ''}`;
      EX.push(`${tr} T${ctx.battle.turn} ${pct(me)} vs ${pct(foe)}: base ${lb} | alt ${la}`);
    }
  }
  return cb;
} });
let match = 0, n = 0;
const IDX = start === 'disc' ? (() => { const D = JSON.parse(readFileSync('/tmp/claude-1000/s/467657096261/scratchpad/b2thr_disc.json', 'utf8')); return [...D.lost, ...D.gain].map((x) => x[0]); })()
  : Array.from({ length: +count }, (_, k) => +start + k);
for (const i of IDX) {
  const seed = SEEDS[i];
  const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: R.team, seed, player_policy: BASE, opponent_policy: R.opp,
    stop_on_loss: true, log: 'none', battle_style: 'shift' });
  n++; if (!!r.cleared === cache.cleared[i]) match++;
}
console.log(`ALT=${ALT}`);
console.log(`control: base clears match cache on ${match}/${n}`);
console.log(`decisions ${decisions}, disagree ${dis} (${(100 * dis / decisions).toFixed(1)}%)`);
for (const [k, v] of Object.entries(T)) console.log(`  ${k}: ${v.dis}/${v.n} (${(100 * v.dis / v.n).toFixed(1)}%) ${JSON.stringify(v.kinds)}`);
console.log(EX.filter((x) => x.startsWith('Lucian')).slice(0, 80).join('\n'));
