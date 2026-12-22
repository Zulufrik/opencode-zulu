# Flight deck

Global OpenCode setup: a small chain of command instead of one do-everything
agent. Everything here applies to every project, because this is
`~/.config/opencode`.

## Quick start

Install OpenCode on macOS/Linux:

```bash
curl -fsSL https://opencode.ai/v2/install | bash
# or
brew install anomalyco/tap/opencode-v2
```

Back up any existing config and clone this repo into place:

```bash
mv ~/.config/opencode ~/.config/opencode.bak 2>/dev/null || true
git clone https://github.com/Zulufrik/opencode-zulu.git ~/.config/opencode
```

Plugins in `opencode.jsonc` need network access, and GitHub work needs `gh`
auth. The orchestrator can work without the optional OpenViking plugin.

## Roster

| Agent | Callsign | Mode | Job |
| --- | --- | --- | --- |
| `maverick` | TARS | primary | Default agent. Primary hands-on engineer on Big Pickle. Edits, tests, debugging, verification. |
| `planner` | Viper | primary | Read-only. Talk the mission through, inspect, ask, write the todo plan. |
| `orchestrator` | Iceman | primary | Mission control. Keep the ledger and route tasks to specialists. |
| `executor` | Maverick | all | Hands-on engineer. Edits, tests, debugging, verification. |
| `github` | Goose | subagent | Owns `gh`: PRs, issues, checks, releases. |
| `researcher` | Radar | subagent | Owns `webfetch` / `websearch`. Cited research briefs. |
| `reviewer` | Jester | subagent | Read-only adversarial review. |
| `docs` | Doc | subagent | OpenCode V2 docs specialist (local snapshot first). |

Each agent is a Markdown file in `agents/`. Frontmatter holds permissions;
the body is the system prompt. `default_agent` is `maverick` in
`opencode.jsonc`.

## Orchestrator protocol

- **Ledger first:** keep one todo ledger, resume pending items, and never redo
  completed work.
- **Handoff template:** Goal / Scope / Context / Constraints / Acceptance
  criteria / Report format.
- **Retry limit:** at most 2 attempts per task (initial + one re-task), then
  stop and ask the user.
- **Parallelism:** at most 3 subagents at once; serialize work on the same
  files.
- **Evidence-based verification:** check every report against its acceptance
  criteria and real command output.
- **Final report format:** Changed / Verified / Not verified / Risks.

## Flow

```text
/plan  ->  /orchestrate  ->  executor / github / researcher / reviewer / docs
```

- `/plan <goal>` switches to `planner`, builds the todo ledger and a brief.
- `/orchestrate` switches to `orchestrator`, which splits and assigns the work.
- `/mission <goal>` is the one-shot version: plan if needed, then orchestrate.
- `/execute`, `/github`, `/research`, `/review`, `/docs` call one specialist
  directly.

Subagents start with fresh context, so a task must be self-contained when it is
handed off. The orchestrator includes goal, paths, constraints, acceptance
criteria, and report format in every prompt.

## Tool ownership

- `gh` is allowed only for `github`.
- `webfetch` / `websearch` are allowed only for `researcher` (and `docs` for
  `opencode.ai` URLs).
- Everyone else is denied those tools and must route the task.
- `executor` cannot launch subagents; the orchestrator owns routing.
- `planner` and `orchestrator` cannot edit files or run shell commands.

## OpenCode docs

- `docs/opencode/` is a local Markdown snapshot of <https://opencode.ai/docs>.
- `llms.txt` is the official page index; `index.md` is the docs home.
- `docs/refresh-opencode-docs.sh` refreshes the snapshot.
- The global config also loads the live `llms.txt` as an instruction and
  advertises the snapshot as the `opencode-docs` reference.

## Files

```text
~/.config/opencode/
├── opencode.jsonc        # global config: todo, instructions, reference, safety
├── agents/               # planner, orchestrator, executor, github, ...
├── commands/             # /plan, /orchestrate, /mission, /execute, ...
└── docs/                 # OpenCode V2 docs snapshot + refresh script
```

Edit a file and OpenCode reloads it; no restart needed. Use `/reload` if a
change does not appear.

## Validation

```bash
python3 scripts/validate.py
```

Checks agent and command frontmatter, agent cross-references, `opencode.jsonc`,
`.gitignore` requirements, and basic secret patterns. CI runs it on push and
pull request via `.github/workflows/validate.yml`.
