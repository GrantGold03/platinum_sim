// 035 (H4, Metronome): load-time corrections of Showdown's item behaviour to the game's (the vendored engine stays untouched).
// Ledger entry `mech-metronome-count` (data/divergences.json, resolution "corrected").
//
// The game (pokeplatinum battle_lib.c:6160 BattleSystem_UpdateMetronomeCount, :6181 BattleSystem_VerifyMetronomeCount): when a
// holder uses a move (not during Thrash or Uproar, not on the executing turn of a two-turn move, not while move-locked), the count
// rises by 1 up to 10 if the move is the remembered one, else becomes 0 and the move is remembered; if the move then had no effect
// (a miss, an immunity) and it was the remembered one with a count above 0, the count drops by 1 (the rise is taken back). A switch
// forgets the move (the volatile restarts on switch-in). Showdown's gen4 rule instead counts only when the previous use succeeded,
// resets after a miss, and has no cap.
const PATCHED = Symbol.for('platsim.itemPatches');

export function applyItemDexPatches(data) {
  if (data[PATCHED]) return data[PATCHED];
  const applied = [];
  const met = data.Items.metronome;
  if (!met || !met.condition) throw new Error('item patches: no metronome condition in the Showdown data');
  met.condition = {
    ...met.condition,
    onTryMove(pokemon, target, move) {
      if (!pokemon.hasItem('metronome')) { pokemon.removeVolatile('metronome'); return; }
      if (move.callsMove) return;
      const v = pokemon.volatiles;
      if (v.lockedmove || v.uproar || v.twoturnmove) return; // the game skips these turns
      const st = this.effectState;
      if (st.lastMove === move.id) {
        if (st.numConsecutive < 10) st.numConsecutive++;
      } else {
        st.numConsecutive = 0;
        st.lastMove = move.id;
      }
    },
    onAfterMove(pokemon, target, move) {
      const st = this.effectState;
      // no effect (a miss, an immunity): the game takes back this use's rise
      if (pokemon.moveThisTurnResult === false && st.lastMove === move.id && st.numConsecutive > 0) st.numConsecutive--;
    },
  };
  applied.push('mech-metronome-count');
  data[PATCHED] = applied;
  return applied;
}
