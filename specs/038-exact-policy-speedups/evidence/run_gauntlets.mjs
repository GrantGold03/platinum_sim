// Profiling harness: a fixed set of gauntlets in ONE process, with a policy, printing STATS and a digest.
// usage: node [--cpu-prof ...] [--import register.mjs] run_gauntlets.mjs --policy expectimax2-v4 --n 20 [--style shift]
// (038: copied from runs/017-evidence/scratchpad/prof4; --style added, default shift)
//          [--block a] [--teams bench,ref] [--trainers aaron,bertha,...] [--out file.json]
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const REPO = '/home/grant/Desktop/platinum_sim';
const { loadGameData } = await import(`${REPO}/sim/gamedata.mjs`);
const { runGauntlet } = await import(`${REPO}/sim/gauntlet.mjs`);
const X2 = await import(`${REPO}/sim/policy/expectimax2.mjs`);
const { AGGREGATE } = await import(`${REPO}/sim/ai/opponent.mjs`);

const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i >= 0 ? process.argv[i + 1] : d; };
const policy = arg('policy', 'expectimax2-v2');
const N = Number(arg('n', 20));
const block = arg('block', 'a');
const teamNames = arg('teams', 'bench,ref').split(',');
const trainers = arg('trainers', '') ? arg('trainers').split(',') : undefined;
const out = arg('out', '');
const style = arg('style', 'shift'); // 038: today's default battle style (023)

const TEAMS = {
  bench: JSON.parse(readFileSync(`${REPO}/tests/fixtures/policy_benchmark_team.json`, 'utf8')).team,
  ref: JSON.parse(readFileSync(`${REPO}/tests/fixtures/reference_team.json`, 'utf8')).builds,
};
const gd = loadGameData();
const digest = createHash('sha256');
let cleared = 0, battles = 0, turns = 0, gauntlets = 0;
const perGauntlet = [];
const t0 = process.hrtime.bigint();
for (const tn of teamNames) {
  for (let i = 0; i < N; i++) {
    const seed = `prof-${block}-${tn}-${i}`;
    const req = { team: TEAMS[tn], seed, player_policy: policy, opponent_policy: 'decomp-ai', stop_on_loss: false, battle_style: style };
    if (trainers) req.trainers = trainers;
    const g0 = process.hrtime.bigint();
    const r = runGauntlet(gd, req);
    const gms = Number(process.hrtime.bigint() - g0) / 1e6;
    digest.update(JSON.stringify(r));
    gauntlets++;
    if (r.cleared) cleared++;
    battles += r.battles.length;
    for (const b of r.battles) turns += b.turns;
    perGauntlet.push({ seed, cleared: r.cleared, battles: r.battles.map((b) => [b.trainer, b.won, b.turns, b.log_hash.slice(7, 19)]), ms: +gms.toFixed(1) });
  }
}
const wall = Number(process.hrtime.bigint() - t0) / 1e9;
const S = X2.STATS;
const summary = {
  policy, style, N, block, teams: teamNames, trainers: trainers ?? 'league', gauntlets, cleared, battles, turns,
  wall_s: +wall.toFixed(3), gauntlets_per_s: +(gauntlets / wall).toFixed(4),
  digest: digest.digest('hex'),
  stats: { ...S, hook: undefined },
  per_decision_ms: S.decisions ? +(S.ms / S.decisions).toFixed(3) : null,
  ai_calls_per_decision: S.decisions ? +(S.aiCalls / S.decisions).toFixed(1) : null,
  ai_ms_share_of_policy: S.ms ? +(S.aiMs / S.ms).toFixed(3) : null,
  view_ms_share_of_policy: S.ms ? +(S.viewMs / S.ms).toFixed(3) : null,
  policy_ms_share_of_wall: +((S.ms / 1000) / wall).toFixed(3),
  opponent_ai_aggregate: AGGREGATE,
  hook: globalThis.__PH ? globalThis.__PH.report() : null,
  node: process.version, argv: process.execArgv,
};
console.log(JSON.stringify(summary, null, 1));
if (out) writeFileSync(out, JSON.stringify({ summary, perGauntlet }, null, 1));
