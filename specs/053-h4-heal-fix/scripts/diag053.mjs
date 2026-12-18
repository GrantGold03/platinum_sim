// 053 diagnosis (read-only): replay R0 gauntlets with every player decision logged, and break down chosen positions.
//   node diag053.mjs replay <player v5|h4> <reqs.json> <g0> <g1> <out.jsonl>
//   node diag053.mjs breakdown <reqs.json> <g> <trainer> <turn> [player v5|h4]
// The player is wrapped through PLAYER_POLICIES (as 051's scratch scripts did); nothing in sim/ changes.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../../../sim') + '/';
const { DIVERGENCES_PATH, GENERATED_DIR, loadGameData } = await import(ROOT + 'gamedata.mjs');
const G = await import(ROOT + 'gauntlet.mjs');
const E = await import(ROOT + 'policy/expectimax2.mjs');
const I = E._internal;
const gd = loadGameData({ dir: GENERATED_DIR, divergencesPath: DIVERGENCES_PATH });

export const PLAYERS = {
  v5: 'expectimax2-v5',
  h4: 'expectimax2-v4?kPly2=2&hitClear=1&horizon=4',
};
const mon = (p) => (p ? { sp: p.species.name, hp: Math.round((100 * p.hp) / p.maxhp), st: p.status || '' } : null);
const lines = (L) => (Array.isArray(L) ? L : String(L ?? '').split('\n'));

// Per battle log: turn -> outcome of our (p1) move in that turn: 'fail' (-fail/-immune), 'miss', or 'ok'.
export function moveOutcomes(log) {
  const out = new Map();
  let turn = 0;
  const L = lines(log);
  for (let i = 0; i < L.length; i++) {
    const p = L[i].split('|');
    if (p[1] === 'turn') turn = +p[2];
    else if (p[1] === 'move' && p[2]?.startsWith('p1') && !out.has(turn)) {
      const n = (L[i + 1] ?? '').split('|')[1];
      out.set(turn, n === '-fail' || n === '-immune' ? 'fail' : n === '-miss' ? 'miss' : 'ok');
    }
  }
  return out;
}

function replay(player, reqsPath, g0, g1, outPath) {
  const R = JSON.parse(readFileSync(reqsPath, 'utf8'));
  const name = PLAYERS[player];
  const inner = G.playerPolicyFor(name);
  let rec = null;
  G.PLAYER_POLICIES.set(name, { ...inner, choose(ctx, ...rest) {
    const c = inner.choose(ctx, ...rest);
    const b = ctx.battle;
    const req = ctx.request;
    const m = /^move (\d)/.exec(c);
    rec.push({ trainer: ctx.trainer.name.toLowerCase(), turn: b.turn, me: mon(b.sides[0].active[0]), foe: mon(b.sides[1].active[0]),
      choice: c, forced: !!req?.forceSwitch, move: m && req?.active?.[0] ? req.active[0].moves[+m[1] - 1].id : null });
    return c;
  } });
  const out = [];
  for (let g = g0; g < g1; g++) {
    rec = [];
    const r = G.runGauntlet(gd, { op: 'gauntlet', id: `d${g}`, team: R.team, seed: R.seeds[g], player_policy: name,
      opponent_policy: R.opp, stop_on_loss: true, log: 'full', battle_style: 'shift' });
    const trainers = r.battles.map((x) => x.trainer);
    const outcomes = r.battles.map((_, i) => moveOutcomes(r.log?.[i]));
    // Battle index: decisions arrive in battle order; a trainer change starts the next battle.
    let bi = 0;
    for (const d of rec) {
      while (bi < trainers.length - 1 && !d.trainer.includes(trainers[bi]) && !trainers[bi].includes(d.trainer)) bi++;
      d.battle = bi;
      if (d.move) {
        const o = outcomes[bi].get(d.turn);
        d.failed = o === 'fail';
        d.missed = o === 'miss';
      }
    }
    const lost = r.battles.find((x) => !x.won);
    out.push(JSON.stringify({ g, player, cleared: !!r.cleared, lost_at: lost ? lost.trainer : null, first_seed: r.battles[0].seed,
      trainers, decisions: rec }));
  }
  writeFileSync(outPath, out.join('\n') + '\n');
}

// Root breakdown at one position: every option's score under H = 1 (v5) and H = 4, and per opponent reply the leaf at both.
function breakdown(reqsPath, g, trainer, turn, player = 'v5') {
  const R = JSON.parse(readFileSync(reqsPath, 'utf8'));
  const name = PLAYERS[player];
  const inner = G.playerPolicyFor(name);
  const sets = [['H=1', E.V5_OPTS], ['H=4', { ...E.V5_OPTS, horizon: 4 }]];
  const hp = (S, s) => { const a = S.sides[s].mons[S.sides[s].active]; return a ? `${a.hp}/${a.maxhp}${a.status ? ' ' + a.status : ''}` : 'none'; };
  let done = false;
  G.PLAYER_POLICIES.set(name, { ...inner, choose(ctx, ...rest) {
    const c = inner.choose(ctx, ...rest);
    const b = ctx.battle;
    if (!done && ctx.trainer.name.toLowerCase().includes(trainer) && b.turn === turn && !ctx.request?.forceSwitch) {
      done = true;
      const m = (p) => `${p.species.name} ${p.hp}/${p.maxhp}${p.status ? ' ' + p.status : ''}`;
      console.log(`--- g${g} ${ctx.trainer.name} T${turn} ${player} chose ${c}: ${m(b.sides[0].active[0])} vs ${m(b.sides[1].active[0])}`);
      for (const [tag, O] of sets) {
        const { X, acts, scores, opp } = E.scoreActions(ctx, O, name);
        const S = X.root;
        console.log(`[${tag}] root me ${hp(S, 0)} foe ${hp(S, 1)}; opp ` + opp.map((o) => `${o.p.toFixed(2)}:${o.act.kind}${o.act.id ? '/' + o.act.id : ''}`).join(' '));
        acts.forEach((a, i) => {
          const lab = a.kind === 'switch' ? `switch${a.idx}` : a.id ?? a.choice;
          console.log(`  ${lab} q=${scores[i] == null ? '-' : scores[i].toFixed(3)}`);
          if (a.kind !== 'move') return;
          for (const { p, act } of opp) for (const br of I.resolveTurn(X, S, a, act)) {
            const X1 = { ...X, opts: { ...X.opts, horizon: 1 } };
            const X4 = { ...X, opts: { ...X.opts, horizon: 4 } };
            console.log(`    vs ${act.kind}${act.id ? '/' + act.id : ''} p=${(p * br.p).toFixed(3)} -> me ${hp(br.S, 0)} foe ${hp(br.S, 1)}`
              + ` leafH0=${I.leafValue({ ...X, opts: { ...X.opts, horizon: 0 } }, br.S).toFixed(3)} leafH1=${I.leafValue(X1, br.S).toFixed(3)} leafH4=${I.leafValue(X4, br.S).toFixed(3)}`);
          }
        });
      }
    }
    return c;
  } });
  G.runGauntlet(gd, { op: 'gauntlet', id: 'b', team: R.team, seed: R.seeds[g], player_policy: name, opponent_policy: R.opp,
    stop_on_loss: true, log: 'none', battle_style: 'shift' });
  if (!done) console.log(`no decision at g${g} ${trainer} T${turn} for ${player}`);
}

const [mode, ...a] = process.argv.slice(2);
if (mode === 'replay') replay(a[0], a[1], +a[2], +a[3], a[4]);
else if (mode === 'breakdown') breakdown(a[0], +a[1], a[2], +a[3], a[4]);
else if (mode) { console.error('usage: replay|breakdown'); process.exit(2); }
