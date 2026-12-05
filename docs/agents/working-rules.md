# Working rules

Read `docs/agents/gap-work.md` before you edit. Work only the named gap. One branch, one gap. If the chat has not named a gap, name one and stop for a go-ahead.

The person you are helping is new to this repo. Explain the step, then make the change. Use plain Python, short functions, and comments that say why. Keep the diff near 250 lines.

Run `pytest -q` after the change. If a test fails, fix the code and leave the test as written.

Do not print or log secrets.

Before you drop a behavior, follow the "Never cut" and "Honest limits" sections of `docs/agents/team-manifest.md`.

Build one thin end-to-end slice at a time. Research, then plan, then implement, and stop between phases.

Start a new chat by reading `docs/agents/progress.md`. Append a short entry to it after each change.

Keep `docs/agents/code-flow.md` and `docs/agents/system-design.md` current, diagrams included (rules: `.cursor/rules/code-flow.mdc`, `.cursor/rules/system-design.mdc`).

Catch network errors in one place and route every failure to `fail_safe(reason)`.

Checked by `tests/test_agent_rules.py`, not restated here: the dependency list, no tracked `.env` or `var/`, one home for contract shapes, contract fields never renamed or removed, a timeout on every network call, and pure `compute_risk` / `allocate`. `tests/test_risk.py` checks the lead-matched baseline rule.
