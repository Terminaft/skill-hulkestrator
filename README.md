# hulkestrator

A skill for Codex and Claude Code: the agent becomes a coordinator and hands the task to Orca workers by role — plan, code, tests, acceptance. The name is "Hulk" plus "orchestrator".

The skill runs only when you name it. Its full name works, and so does the short name "hulk" in any language and form: "do it through hulk", "делаем через халк", "через халка". The agent never picks it from a task description that does not name it.

The agent talks to you in the language you write in: questions, options, progress, and reports. Commands, worker specs, and commits stay in English.

## How it works

1. The coordinator sets the task's complexity from 1 to 10. You can give it in the call: "complexity 7". Otherwise it estimates the number itself and shows it in the line-up question, where you can correct it.
2. It checks which vendors are available and how much of their limits is left.
3. It offers three or four line-ups of models and efforts, the recommended one first, each with an approximate duration and limit cost. Nothing starts until you choose.
4. It creates the `feature/<name>` child worktree through the `feature-flow` skill and runs the stages one after another as separate Orca workers. The workers are visible in the Orca sidebar, and the main chat stays short.
5. Along the way it posts a progress list: one item per stage with its state and time, then the time left and the finish time.
6. Acceptance findings go back to the worker that wrote the code, then acceptance rechecks.
7. After the `accepted` verdict the coordinator closes the feature through `feature-flow` and reports the cost: time, tokens, and percent of the limits per stage.

## Discussing the task before the call

You can talk the task through with the agent first and call the skill afterwards. The coordinator writes everything you agreed on into `agreed.md` for the workers: what to build, what was ruled out, which options you chose. The plan stage still runs: its worker turns those decisions into an implementation plan without reopening them. If the plan is already complete and the stage is not needed, say "the plan is ready" or "skip the plan stage". Acceptance checks the result against those decisions too.

## Roles and models

| Role | Does | Model |
| --- | --- | --- |
| plan | Turns the task into an implementation plan and edits no code | Claude Opus or Fable. Without Claude: astra |
| code | Implements the plan and commits | sol in 80–90% of runs, otherwise Opus |
| tests | Writes tests and runs the project's checks | sol or terra |
| acceptance | Checks the result against the task and edits nothing | astra |

The newest model of each family is always used: for Codex the highest version in the `codex debug models` catalog, for Claude the `opus` and `fable` aliases. The tests stage runs only when the task changes code.

Only Claude and Codex are in use. Cursor is in reserve: the coordinator neither checks nor offers it until you ask for Cursor in the call. Then, if the recommended line-up has code on Opus, the next option is the same Opus in Cursor, marked "alternative". Accounts are not switched when a limit runs out.

## Effort

The levels in use are `low`, `medium`, `high`, `xhigh`. `max` and `ultra` are never used.

Codex models run one step above Claude on the same work. Tests and acceptance sit one step below code. The plan never runs at `low`.

| Complexity | Plan: Claude | Code: Claude | Code: Codex | Tests, acceptance: Codex |
| --- | --- | --- | --- | --- |
| 1–3 | `medium` | `low` | `medium` | `low` |
| 4–6 | `high` | `medium` | `high` | `medium` |
| 7–10 | `high` | `high` | `xhigh` | `high` |

When Claude is unavailable and astra writes the plan, its effort is one step higher: `high` at complexity 1–3, `xhigh` at 4–10.

Complexity changes more than the effort: from 7 the tests are written by sol instead of terra, from 8 the plan may go to Fable, and at 9–10 the coordinator may ask permission for Claude at `xhigh`. The time estimates and the expected number of fix rounds depend on it as well.

| Complexity | What the task looks like |
| --- | --- |
| 1–2 | A wording, a constant, a change in one file |
| 3 | A small change inside one module, no new contract |
| 4–5 | A feature in one area that follows patterns the project already has |
| 6 | A feature across two modules, or one new contract |
| 7–8 | Several modules or a shared layer; a new contract, schema, navigation or DI change |
| 9–10 | A change of architecture, concurrency, a data migration, or requirements that are not settled |

Claude at `xhigh` is used only on your word. When the coordinator believes the task cannot be done well without it, it first asks a separate question: "May I use Claude at xhigh effort?"

## Limits

Limits are counted by what is left.

- A vendor is unavailable when it is not signed in, Orca reports an error, or a window has less than 10% left.
- When Claude has less than 30% of its 5-hour or weekly limit left, code always goes to Codex, and line-ups with code on Opus are not offered.
- When Codex has less than 30% left and Claude has room, Opus is recommended for code.
- Fable has its own weekly limit: when it runs low, Opus writes the plan.

The percent left is shown in the line-up question.

## Time and cost estimates

Time is counted for agents that work around the clock: the duration from start to finish and a clock time, never converted into working days. Stages in one worktree run in sequence and add up; parallel workers count as the longest of them.

Estimates come from the history of runs in this repository: medians per role, model, and effort for tasks of similar complexity. Until there are three such runs, time comes from the starting table in the skill, and the coordinator says plainly that the limit cost has not been measured yet.

After a run the coordinator shows a table per stage: model, time, tokens, percent of the limit spent. A record of each stage is added to the history.

## During a run

- **State.** The coordinator keeps a checkpoint file and, after a session restart, continues from the same place without asking its questions again.
- **Silence.** When a worker is silent for 15 minutes, the coordinator asks it for a status. After 30–40 minutes of silence it tells you, but does not stop the worker itself.
- **Economy.** When the coordinator is Claude and the burn rate shows that the 5-hour limit will not last, it switches to economy mode: it posts only stage results, reads only worker reports, and wakes less often. If that is not enough, it asks you whether to move the remaining Claude stages to Codex, lower their effort, or wait for the reset.
- **Questions.** Every question to you and every answer goes through the coordinator's chat. Workers ask the coordinator instead of waiting for you in their own chat.
- **Emulator.** When the project is an app and the result has to be seen on a device, the line-up question comes with a second one: whether to run acceptance on the emulator.

## Working files

| Where | What | When it is removed |
| --- | --- | --- |
| `<worktree>/.hulkestrator/` | The plan, the decisions from the chat, and the worker specs | Automatically after acceptance passes. Kept while a run is unfinished |
| `<git-dir>/hulkestrator/<name>.json` | The checkpoint of the run | After the feature is closed |
| `<git-dir>/hulkestrator/history.jsonl` | The stage history used for estimates | Never |

The `.hulkestrator/` folder is excluded from git through `.git/info/exclude`; the project's `.gitignore` is not changed. To keep the plan, tell the coordinator where to copy it.

## Coordinator rules

- Workers run only in the child worktree, never in the primary checkout.
- Agents are never launched through `codex exec`, `nohup`, or a background shell: Orca does not show those.
- No stage starts on a model or effort you did not choose.
- Fixes go to the existing worker through `orchestration send`; no new worker is started for a fix.
- After three rejected acceptance rounds the coordinator stops and shows the open defects.
- When a worker hits a limit, the coordinator does not move the stage to another vendor on its own; it offers replacements.
- Workers do not push, merge into `main`, or deploy.

Details are in [SKILL.md](skills/hulkestrator/SKILL.md).

## Requirements

- Orca with the `orca orchestration` and `orca account list` commands.
- Python 3 for the helper script (standard library only).
- The [feature-flow](https://github.com/Terminaft/skill-feature-flow) skill, which creates and closes the worktree.
- The `codex` and `claude` agents. `cursor-agent` is needed only if you bring Cursor out of reserve.

## Installation

### Codex and Orca

```sh
git clone https://github.com/Terminaft/skill-hulkestrator.git ~/Projects/Skills/hulkestrator
ln -s ~/Projects/Skills/hulkestrator/skills/hulkestrator ~/.agents/skills/hulkestrator
```

`~/.agents/skills` is Orca's shared skills folder, and Codex reads it too. Call: `$hulkestrator <name>: <task>, complexity 7`, or simply name it in the message: "<task>, do it through hulk". The complexity is optional.

### Claude Code

```text
/plugin marketplace add Terminaft/skill-hulkestrator
/plugin install hulkestrator@hulkestrator
```

Call: `/hulkestrator:hulkestrator <name>: <task>, complexity 7`, or simply name it in the message: "<task>, do it through hulk".

## Updating

- Codex and Orca: `git -C ~/Projects/Skills/hulkestrator pull`. The symlink points at the new version at once.
- Claude Code: `/plugin marketplace update hulkestrator`, then `/plugin update hulkestrator@hulkestrator`. Claude Code caches a plugin by version, so raise `version` in `.claude-plugin/plugin.json` with every change to the skill.
- Sessions that are already running do not see the new version: start a new one.
- Models are resolved automatically. The ids in `SKILL.md` are fallbacks for when the model catalog cannot be read.

## Layout

```text
skills/hulkestrator/
  SKILL.md                    roles, models, efforts, stages, chat rules
  references/availability.md  checking vendors and limits
  references/lineups.md       line-ups, estimates, the emulator question, Cursor in reserve
  references/run.md           checkpoint, silence timer, progress, economy, usage report
  references/specs.md         templates for worker specs and fix messages
  scripts/hulk.py             limits, latest models, tokens, burn rate, history
  agents/openai.yaml          the skill card for Codex
.claude-plugin/               plugin and marketplace manifests for Claude Code
```

## License

[MIT](LICENSE)
