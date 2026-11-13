# Flight deck

Global OpenCode setup: a small chain of command instead of one do-everything
agent. Everything here applies to every project, because this is
`~/.config/opencode`.

## Roster

| Agent | Callsign | Mode | Job |
| --- | --- | --- | --- |
| `planner` | Viper | primary | Read-only. Talk the mission through, inspect, ask, write the todo plan. |
| `orchestrator` | Iceman | primary | Mission control. Keep the ledger and route tasks to specialists. |
| `executor` | Maverick | all | Hands-on engineer. Edits, tests, debugging, verification. |
| `github` | Goose | subagent | Owns `gh`: PRs, issues, checks, releases. |
| `researcher` | Radar | subagent | Owns `webfetch` / `websearch`. Cited research briefs. |
| `reviewer` | Jester | subagent | Read-only adversarial review. |
| `docs` | Doc | subagent | OpenCode V2 docs specialist (local snapshot first). |

Each agent is a Markdown file in `agents/`. Frontmatter holds permissions;
the body is the system prompt.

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
