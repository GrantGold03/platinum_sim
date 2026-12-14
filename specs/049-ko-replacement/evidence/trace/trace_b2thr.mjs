// Scratch diagnostic (R3): on b2thr seeds where the base clears and H = 1 does not (or the reverse),
// replay both policies and report the first decision where they differ, and where the H = 1 run lost.
import { readFileSync } from 'node:fs';
const ROOT = '/home/grant/Desktop/platinum_sim/sim/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });
const [discFile, which, nMax] = [process.argv[2], process.argv[3] ?? 'lost', +process.argv[4] || 1e9];
const D = JSON.parse(readFileSync(discFile, 'utf8'));
const NAMES = { base: 'expectimax2-v4?kPly2=2&hitClear=1', h1: 'expectimax2-v4?kPly2=2&hitClear=1&horizon=1' };
let LOG = null;
for (const name of Object.values(NAMES)) {
  const inner = G.playerPolicyFor(name);
  const wrap = (fn, tag) => (ctx, ...rest) => {
    const c = fn(ctx, ...rest);
    if (LOG) {
      const b = ctx.battle; const me = b.sides[0].active[0]; const foe = b.sides[1].active[0];
      const req = ctx.request; let what = tag === "s" ? "shift:" + JSON.stringify(c) : String(c);
      const mv = /^move (\d)/.exec(c);
      if (mv && req?.active?.[0]) what = req.active[0].moves[+mv[1] - 1].id;
      const sw = /^switch (\d)/.exec(c);
      if (sw) what = 'switch>' + b.sides[0].pokemon[+sw[1] - 1]?.species.name;
      const pct = (p) => p ? `${p.species.name}:${Math.round(100 * p.hp / p.maxhp)}${p.status ? '/' + p.status : ''}` : '-';
      LOG.push({ key: `${ctx.trainer.name}|T${b.turn}|${tag}|${pct(me)}|${pct(foe)}`, what, forced: !!req?.forceSwitch });
    }
    return c;
  };
  G.PLAYER_POLICIES.set(name, { ...inner, choose: wrap(inner.choose.bind(inner), 'c'),
    ...(inner.shiftChoice ? { shiftChoice: wrap(inner.shiftChoice.bind(inner), 's') } : {}) });
}
const run = (name, seed) => {
  LOG = [];
  const r = G.runGauntlet(gd, { op: 'gauntlet', id: 'd', team: D.team, seed, player_policy: name, opponent_policy: D.opp,
    stop_on_loss: true, log: 'none', battle_style: 'shift' });
  const lostAt = r.battles.find((x) => !x.won)?.trainer ?? null;
  return { log: LOG, cleared: r.cleared, lostAt };
};
const firstDiv = {}; const lostAt = {}; const kinds = {};
let n = 0;
for (const [i, seed] of D[which].slice(0, nMax)) {
  const a = run(NAMES.base, seed); const b = run(NAMES.h1, seed);
  let k = 0;
  while (k < a.log.length && k < b.log.length && a.log[k].key === b.log[k].key && a.log[k].what === b.log[k].what) k++;
  const da = a.log[k]; const db = b.log[k];
  const tr = (db ?? da)?.key.split('|')[0];
  firstDiv[tr] = (firstDiv[tr] ?? 0) + 1;
  const loser = which === 'lost' ? b.lostAt : a.lostAt;
  lostAt[loser] = (lostAt[loser] ?? 0) + 1;
  const cat = (x) => !x ? 'none' : x.what.startsWith('switch') ? 'switch' : 'move';
  const kk = `base ${cat(da)} -> h1 ${cat(db)}`; kinds[kk] = (kinds[kk] ?? 0) + 1;
  if (n++ < 40) console.log(`#${i} cleared base=${a.cleared} h1=${b.cleared} lost=${loser} | div@${k}: ${da?.key} base=${da?.what} | h1=${db?.what}${db && db.key !== da?.key ? ' (state ' + db.key + ')' : ''}`);
}
console.log('first divergence at trainer:', JSON.stringify(firstDiv));
console.log('lost at:', JSON.stringify(lostAt));
console.log('kinds:', JSON.stringify(kinds));
