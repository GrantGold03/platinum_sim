# Data Model: Seeds-test timestamp flake

## Battle log

- An ordered list of strings (`battle.log`), one protocol line each.
- **Timestamp line**: starts with `|t:|`, followed by whole Unix seconds of wall-clock time. Not determined by the seed.
- **Every other line**: determined by the seed, the teams and the choices; must match line for line between two
  replays of the same seed.
- **Stripped log**: the list with timestamp lines removed, other lines unchanged and in their original order
  (`stripTimestamps`). A line containing `|t:|` anywhere but its start is not a timestamp line and stays.
