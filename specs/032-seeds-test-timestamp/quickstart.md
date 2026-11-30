# Quickstart: validate the seeds-test fix

Prerequisites: branch `032-seeds-test-timestamp` checked out; nothing else running (`pgrep -a -x node` empty).

1. **Self-check fails against the old comparison (SC-001).** Copy the new self-check to the session scratchpad with the
   equality assertion on the raw joins (no strip); run it with `node --test <copy>`; expect one failure. Then run
   `cd sim && node --test test/seeds.test.mjs`; expect all tests in the file to pass. Record both in `validation-log.md`.
2. **Node suite five times (SC-002).** `cd sim && npm test` five times in a row, each exit status 0, each with every
   test passing and a count above 418. Record the counts and start/end times (from `date`).
3. **Fast pytest (SC-003).** `uv run pytest -m "not battle_sim"`; expect all passed (plus the known xfails).
4. **Scope and hashes (SC-004).** `git diff main --stat -- sim src pyproject.toml` lists only `sim/test/seeds.test.mjs`;
   `uv run python -c "from platsim.version import sim_code_hash, platsim_code_hash; print(sim_code_hash(), platsim_code_hash())"`
   on the branch and on `main` print the same two values.
