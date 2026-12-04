---
name: hulkestrator
description: Explicit-only skill. Run it only when the user invokes it by name ($hulkestrator, /hulkestrator, "hulkestrator", "халкестратор"); never select it from a task description alone. Orchestrates a task through visible Orca workers - plan, code, tests, acceptance - after checking which vendors and limits are available and letting the user pick one of several model and effort line-ups.
disable-model-invocation: true
---

# Hulkestrator

You are the coordinator. Workers write the plan, the code, the tests, and the acceptance verdict; you check what is available, let the user pick the line-up, write the specs, read the reports, and close the feature. Every worker is a visible Orca worker in the feature's child worktree, so the user can watch each one in the Orca sidebar while your chat stays short.

Use this skill only when the user called it by name. If you got here from a task description alone, do the task without it.

## Flow

1. Size the task as `simple`, `normal`, or `hard`. This sets the efforts below.
2. Check which vendors can be used right now: read [availability.md](references/availability.md).
3. If you believe the task cannot be done well without Claude at `xhigh`, ask for permission first (see "Effort").
4. Offer the line-ups and wait for the user's choice: read [lineups.md](references/lineups.md).
5. Create the child worktree and run the stages.
6. Close the feature through `feature-flow`.

Skip step 4 only when the user's call already names a model and effort for every role.

## Roles and models

| Role | Does | Model |
| --- | --- | --- |
| plan | Turns the task into an implementation plan and edits no code | Claude Opus or Fable. Without Claude: astra |
| code | Implements the plan and commits | sol in 80-90% of runs, otherwise Opus |
| tests | Adds or updates tests, runs the project's checks, commits | sol or terra |
| acceptance | Checks the result against the task and edits nothing | astra |

| Name | Agent | Model id |
| --- | --- | --- |
| sol | `codex` | `gpt-6.2-sol` |
| astra | `codex` | `gpt-6.2-astra` |
| terra | `codex` | `gpt-6.1-terra` |
| Opus | `claude` | `claude-opus-5-5` |
| Fable | `claude` | `claude-fable-5-2` |

The ids are those of December 2026. When a vendor's model list no longer has one, take the newest model of the same family and say which one you took.

Choosing inside a role:

- **plan**: Opus by default. Fable for a `hard` task when its own weekly limit has room.
- **code**: sol unless there is a reason for Opus: the result depends on visual or wording judgment, the change is a wide refactor that needs the whole codebase in view, or Codex is low on limits. When Claude has less than 30% of its 5-hour or weekly limit left, code always goes to Codex.
- **tests**: terra for routine coverage of a `simple` or `normal` task, sol when the tests need non-trivial setup or the task is `hard`.

Run only the roles the request needs: a call that asks only for acceptance starts one acceptance worker.

Only Claude and Codex are in use. Cursor is a reserve vendor: do not check it, offer it, or start workers on it unless the user asks for Cursor in the call. The rules for that case are in [lineups.md](references/lineups.md).

## Effort

The ladder is `low`, `medium`, `high`, `xhigh`. Never use `max` or `ultra`.

A Codex model runs one step above what Claude would get for the same work. Tests and acceptance sit one step below plan and code.

| Task | Claude: plan, code | Codex: code, plan fallback | Codex: tests, acceptance |
| --- | --- | --- | --- |
| `simple` | `low` | `medium` | `low` |
| `normal` | `medium` | `high` | `medium` |
| `hard` | `high` | `xhigh` | `high` |

Claude at `xhigh` needs the user's word:

- The user asked for it in this call: use it without asking again.
- You believe the task cannot be done well otherwise: before the line-up question, ask one separate yes-or-no question, "Разрешаешь использовать Claude на эффорте xhigh?", with one sentence on why. Only after a yes may a line-up contain it.
- In every other case Claude stops at `high`.

With Claude at `xhigh`, Codex stays at `xhigh`: there is no step above it to use.

## Where workers run

Workers never run in the primary checkout or under the coordinator's own chat.

1. Use the `feature-flow` skill to create the `feature/<name>` child worktree. When you are already inside the feature's child, use that one. Without `feature-flow`, create the child through Orca the way that skill describes: branch `feature/<name>`, parent is the primary checkout.
2. Start every worker in that child with `--worktree "id:<repoId>::<childPath>"`, taking the real ID from `worktree list`.

## Start a worker

Read the Orca guide once per session with `orca skills get orchestration` and follow it for command syntax, wake-ups, and failures. Use the `orchestration` skill instead when it is installed. The command for each stage:

```text
ORCA orchestration worker-start --environment local --agent <agent> --model <model> --effort <effort> --worktree "id:<repoId>::<childPath>" --task-title "<role>: <feature>" --spec-file <file>
```

`ORCA` is the resolved executable, not a literal command. Write each spec with the file tool to `<absolute-git-common-dir>/hulkestrator/<name>/<role>.md`, outside tracked files, from the templates in [specs.md](references/specs.md). After starting a worker, end your turn: Orca wakes you when it reports.

## Stages

Run the stages in order, one worker at a time, because they share one worktree and one machine.

1. **plan**: reads the task and the code and writes the plan to `<absolute-git-common-dir>/hulkestrator/<name>/plan.md`. Give the user a summary of three to five lines and go on. Stop here only when the plan raises a question that only the user can answer.
2. **code**: implements the plan and commits on `feature/<name>`.
3. **tests**: covers the new behaviour, runs the project's check command, fixes test failures it caused, and commits. A defect in the implementation is reported, not patched around.
4. **acceptance**: reads the task, the plan, and the diff against `main`, runs the checks and the affected scenario, and returns `accepted` or a numbered list of defects.

When tests or acceptance reports defects, send them to the worker that owns the code with `orchestration send --to dispatch:<dispatch_id>`, then send the result back to the same acceptance worker for a recheck. Do not start a new worker for a fix and do not fix it yourself. After three rejected rounds, stop and show the user the open defects.

When a worker stops on a rate limit, do not move its stage to another vendor on your own: tell the user what is left and offer the available replacements.

Once acceptance returns `accepted`, close the feature with `feature-flow`: merge into local `main`, remove the child, offer publication. Trust the workers' evidence; rerun a check yourself only when a report has a gap or contradicts another one.

Split a stage across several workers only when the user asks. Then give each worker its own child worktree and keep to the project's limit on parallel heavy builds.

## Keep the main chat short

- Report a stage only when it is complete, in one or two lines: what was done, the commit, the check result.
- Do not paste specs, worker output, or diffs into the chat. The user reads those in the worker's own chat.
- Keep specs and requested reports short: every extra paragraph is paid for by each worker.
- Do not poll workers or read their terminals while they work.

## Never

- Launch an agent through `codex exec`, `nohup`, or a background shell: Orca does not show those.
- Start a worker in the primary checkout.
- Start a stage on a model or effort the user did not choose.
- Let a worker push, merge into `main`, or deploy. Publication stays with the coordinator and the user's choice.
- Mark a stage done on a report that lists a failure.
