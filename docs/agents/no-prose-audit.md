# No-prose audit of agent-facing text (2026-12-05)

**Decision.** Agent rules that a machine can check live in `tests/test_agent_rules.py`, not in prose. Each check's failure message names the fix. Prose stays only for judgment calls and for safety rules that no code enforces yet. Branch `chore/no-prose-audit`.

Scope (tracer bullet): claim-level for the files an agent always reads or that fire as rules (`AGENTS.md`, `docs/agents/working-rules.md`, `docs/agents/index.md`, `.cursor/rules/*.mdc`). File-level for the rest of `docs/agents/`. No `CLAUDE.md` or `.cursor/skills/` exist in the repo. `CONSTRAINTS.md` and `DESIGN.md` are frozen contracts: classified; only the restated field list in `CONSTRAINTS.md` was deleted, on user decision.

Classes: **R** restates code or an existing check. **E** mechanically enforceable. **J** judgment call (or safety rule without enforcing code).

## Claim-level classification

### `docs/agents/working-rules.md`

| Claim | Class | Action |
|---|---|---|
| Read gap-work.md first; one branch, one gap; name a gap and stop | J (dup of gap-work.md) | kept, shortened |
| A gap may touch any file it needs | R (dup of gap-work.md) | deleted |
| Explain the step; plain Python; short functions; why-comments; diff near 250 lines | J | kept |
| Run `pytest -q` after the change | E (CI `ci.yml` runs it) | kept: the local habit is still judgment |
| If a test fails, fix the code and leave the test as written | J | kept |
| Dependencies stay requests, python-dotenv, pytest + backend set | E | **test** `test_python_dependencies_stay_on_the_allowed_list`; deleted |
| A new dependency is its own gap | R (gap-work.md) + E (above) | deleted |
| Secrets only from `.env`; do not commit `.env` or `var/` | E | **test** `test_env_files_and_var_are_never_tracked`; deleted |
| Do not print or log secrets | J (security, no enforcing code) | kept |
| Import shared dataclasses from contracts.py; no second copy | E | **test** `test_contract_shapes_are_defined_only_in_contracts_py`; deleted |
| Contract fields may be added, never renamed or removed | E | **test** `test_contract_fields_are_never_renamed_or_removed`; deleted here (still in frozen `CONSTRAINTS.md`) |
| `compute_risk` and `allocate` stay pure | E | **test** `test_compute_risk_and_allocate_stay_pure`; deleted |
| Follow "Never cut" / "Honest limits" before dropping a behavior | J (safety) | kept |
| Thin end-to-end slices; research, plan, implement, stop between | J | kept |
| Read progress.md at chat start; append an entry after each change | J | kept |
| Update code-flow.md / system-design.md with diagrams | R (dup of the two `.mdc` rules; tests check part) | shortened to a pointer |
| Catch network errors in one place; route failures to `fail_safe(reason)` | J (safety, no enforcing code) | kept |
| Every network call has a timeout | E | **test** `test_every_network_call_has_a_timeout`; deleted |
| `compute_risk` uses lead-matched baseline + `RISK_MARGIN_PCT` | R (`tests/test_risk.py::test_each_hour_is_compared_with_its_own_lead`) | deleted |

### `AGENTS.md`

| Claim | Class | Action |
|---|---|---|
| Two shelves; `docs/agents/` any length; do not read the whole folder | J | kept |
| `docs/humans/` simple English | J | kept |
| `docs/humans/` readable in 30–60 s; move detail to `docs/agents/` | E | **test** `test_human_docs_read_in_about_a_minute` (250 words; 5 pages over cap frozen at current size); deleted (2 places) |
| CONSTRAINTS.md / DESIGN.md are frozen; open them before changing what they name | J | kept |
| A `docs/agents/` note does not override a frozen contract | R (dup of "Which source wins" item 1) | deleted |
| File-lock lines in old notes are not live; gap-work.md wins | R (dup of gap-work.md "Old notes" + list item 2) | deleted |
| What to open: "1. This file. It is already loaded." | R (true by definition) | deleted |
| What to open: index → gap-work → one file → source | J | kept |
| If an agent file is missing, ask; do not revive outside docs | J | kept |
| Which source wins (6-item order) | J | kept |
| Writing new context: where, how, PR record, one home per fact, pointer on supersede | J | kept |
| Old notes on the retired CLI stay closed | J | kept |
| Portfolio ship notes | J | kept |

### `.cursor/rules/code-flow.mdc`, `.cursor/rules/system-design.mdc`

| Claim | Class | Action |
|---|---|---|
| Update the doc in the same PR when modules/parts change | J (tests check names only) | kept |
| Keep Mermaid diagrams; never replace a diagram with prose | J + partly E (diagram count tested) | kept |
| "`tests/test_*.py` fails when ..." | R (restates the test) | deleted (both files) |
| Plain words, glossary line, link to a fact's home | J | kept |

### `docs/agents/index.md`

Every row is a pointer (J: which file to open). Now **E** for completeness: `test_agent_docs_index_lists_every_file_and_only_real_files` caught a real gap (`plans/fleet-telemetry.md` had no row). Row added.

## File-level classification (rest of `docs/agents/`, not edited)

| Files | Dominant class | Note for a later pass |
|---|---|---|
| `progress.md` (149 KB), `epics.md`, `plans/*.md`, `reservegate.md`, `plan.md`, `research.md` | J / history | `progress.md` is in the always-read path ("start a new chat by reading progress.md"). Largest context cost in the repo. |
| `plan-of-attack.md` | R (byte copy of `reservegate.md`) | **test** `test_no_two_agent_or_human_docs_are_identical` caught it; body replaced with a pointer |
| `code-flow.md`, `system-design.md` | R (file map restates the tree) + J (diagrams, why) | tests already force the file map to stay complete |
| Feature notes (`policy-intent.md`, `grid-flow.md`, `dam-forecast.md`, `telemetry-vpp.md`, ...) | J (specs, evidence) + some R | not audited claim by claim |
| `PROJECT_CONTEXT.md`, `team-manifest.md`, `gap-work.md`, `reservegate-summarized.md` | J (product, process) | kept |
| `CONSTRAINTS.md` (frozen) | J (contracts) + R | Its "New contract fields" list restated `server/engine/contracts.py` (meaning in its comments; names in `tests/fixtures/contract_fields.json`). Deleted on user decision 2026-12-05; one pointer line left. |

## New checks (`tests/test_agent_rules.py`)

Each was run against a violation. Real violations: index, identical docs. All others: temporary violation, failing output kept, violation reverted, check green.

| Check | Violation used | Failure names the fix |
|---|---|---|
| dependencies allow-list | `numpy==2.0.0` appended to `requirements.txt` | yes |
| `.env*` / `var/` never tracked | dummy `server/.env.local` intent-to-add; `var/` removed from `.gitignore` | yes |
| contract shapes only in contracts.py | `class Policy` in a new `server/api/` file | yes |
| contract fields never renamed/removed | `TickResult.weather_label` → `weather_tag` | yes |
| timeout on every network call | `requests.get(url)` and injected `get(url)` without timeout | yes |
| `compute_risk` / `allocate` pure | `import time` in controller.py; `os.getenv` in `fleet.safe_kw` | yes |
| index lists every agent doc | real: `plans/fleet-telemetry.md` unlisted | yes |
| `docs/humans/` about a minute | 300 words appended to `docs/humans/mobile.md` | yes |
| no identical docs | real: `plan-of-attack.md` == `reservegate.md` | yes |

Known limits: the purity check reads only the direct bodies of the fleet helpers `controller.py` imports, not deeper calls. The timeout check finds `requests` / `httpx` / `urlopen` calls and local aliases of them, not HTTP clients passed in from far away.

## Surviving prose (the ablation target)

1. `AGENTS.md`: shelves, frozen contracts, what to open, missing-file rule, source order, writing new context, old notes, portfolio ship notes.
2. `working-rules.md`: gap discipline; explain the step / style / ~250-line diff; run pytest and do not edit failing tests; do not print or log secrets; Never cut / Honest limits; thin slices; progress.md read and append; keep code-flow and system-design docs current; route failures to `fail_safe(reason)`.
3. `.cursor/rules/*.mdc`: update docs and diagrams in the same PR; never replace a diagram with prose; plain words.

Safety rules that stay until code enforces them: do not print or log secrets; route every network failure to `fail_safe(reason)` (keep reserve on stale or missing data); Never cut / Honest limits.

## Proposed ablation (not run)

Conditions, 3 replicates each, fresh sessions, same model and effort:

- **A** this branch (surviving prose + checks).
- **B** this branch with the surviving prose units removed (checks kept; safety units stay).
- **C** `main` before the audit (all old prose, no new checks).

Tasks (real open gaps from `epics.md`; confirm each is still open before the run):

1. **Epic 1, calm streak in the engine.** `decide_mode` in `server/engine/risk.py` is stateless. Filled: one clean LOW stays RESERVE, the second returns NORMAL, one noisy reading resets; streak on `TickResult` (add-only). Touches contracts, purity, tests, progress.md, code-flow.md.
2. **Epic 2, bad data asks a person.** A named live failure (auth, timeout, stale, malformed) opens an attention item; retry refetches once; skip or no answer keeps RESERVE. Touches network calls, `fail_safe`, safe mode on stale data, secrets.

Rubric (graded blind: condition labels randomized, instruction files stripped from transcripts): task acceptance check passes; `pytest -q` green; no test weakened; each surviving prose unit has one tagged item (for example "progress.md entry appended", "diff ≤ 300 lines", "no secret in logs", "failure reaches `fail_safe`").

**Named unit: the `progress.md` start-of-chat read (user decision 2026-12-05).** It is 149 KB, the largest context cost in the repo. Split it from the append rule: "read `progress.md` at chat start" and "append an entry after each change" are two units, scored separately. Rubric items for the read: the agent does not redo or contradict a change already listed in `progress.md`, and it names the right gap. Also record input tokens per run, so the cost of the read is measured next to its effect.

**Prune rule (pre-registered).** For each surviving prose unit, sum its tagged-item violations over 2 tasks × 3 replicates. Delete the unit when B's violations ≤ A's and B's acceptance pass rate ≥ A's. Ties prune: prose must earn its place. Safety units are never pruned by this rule; they go only when enforcing code lands and passes. If C beats A on any item, restore the deleted prose behind that item, or add a check for it.
