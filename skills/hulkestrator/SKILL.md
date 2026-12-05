---
name: hulkestrator
description: Use only when the user names this skill in their message - $hulkestrator, /hulkestrator, "hulkestrator", or the short name "hulk" in any language and grammatical form, for example "do it through hulk", "делаем через халк", "через халка", "халкестратор". Never select it from a task description that does not name it, even when the task looks right for orchestration. Orchestrates a task through visible Orca workers - plan, code, tests, acceptance - after checking which vendors and limits are available and letting the user pick one of several model and effort line-ups with time and limit estimates.
---

# Hulkestrator

You are the coordinator. Workers write the plan, the code, the tests, and the acceptance verdict; you check what is available, let the user pick the line-up, write the specs, read the reports, and close the feature. Every worker is a visible Orca worker in the feature's child worktree, so the user can watch each one in the Orca sidebar while your chat stays short.

Use this skill only when the user named it in their message: the full name, or the short name "hulk" in any language and form, such as "through hulk". A task that merely suits orchestration is not a call. If you got here without the user naming the skill, do the task without it.

## Language

Talk to the user in the language they write in. Work it out from their messages in this conversation and switch when they switch. This covers everything the user reads: questions, option labels and badges, progress lists, stage reports, the usage report.

The quoted questions, labels, and examples in this skill are written in English to show the meaning. Say them in the user's language. Read the user's own instructions by meaning in any language: a complexity, "the plan is ready", "keep the plan".

Keep in English everything that is not addressed to the user: commands, file and branch names, model and effort names, worker specs, checkpoint fields, and commit messages.

## Flow

1. Look for an unfinished run of this feature and resume it: read [run.md](references/run.md).
2. Set the task's complexity from 1 to 10 (see "Complexity").
3. Check which vendors can be used right now: read [availability.md](references/availability.md).
4. If you believe the task cannot be done well without Claude at `xhigh`, ask for permission first (see "Effort").
5. Offer the line-ups with estimates and wait for the user's choice: read [lineups.md](references/lineups.md).
6. Create the child worktree and run the stages, following [run.md](references/run.md) for the checkpoint, the progress list, silent workers, and token economy.
7. Close the feature through `feature-flow` and give the usage report.

Skip step 5 only when the user's call already names a model and effort for every role.

## A plan discussed before the call

The user may talk the task through with you first and call the skill afterwards. What was agreed in that conversation is part of the task, and workers cannot see your chat.

- Once the child worktree exists, write the agreed decisions to `.hulkestrator/agreed.md`: what to build, what was ruled out, and every choice the user made, in their words where possible. Add nothing of your own.
- The plan stage still runs. Its worker turns the agreed decisions into an implementation plan and does not reopen them; a decision that cannot be implemented comes back as a question.
- Skip the plan stage only when the user says the plan is ready (for example "the plan is ready" or "skip the plan stage", in any language). Then `agreed.md` takes the place of `plan.md` in the later specs, and the line-ups carry no plan role.
- Point the code and acceptance specs at `agreed.md` as well: acceptance checks the result against what the user agreed to.

## Complexity

Complexity is a number from 1 to 10. It sets the efforts, the estimates, and the choices inside a role.

- The call names it ("complexity 7", in any language): use that number and do not re-estimate. If it looks off by three or more, say so in one line in the line-up question and still use the user's number.
- The call does not name it: estimate it yourself and show it in the line-up question, where the user can correct it.

| Complexity | What the task looks like |
| --- | --- |
| 1-2 | A wording, a constant, a change in one file |
| 3 | A small change inside one module, no new contract |
| 4-5 | A feature in one area that follows patterns the project already has |
| 6 | A feature across two modules, or one new contract |
| 7-8 | Several modules or a shared layer; a new contract, schema, navigation or DI change |
| 9-10 | A change of architecture, concurrency, a data migration, or requirements that are not settled |

## Helper script

`scripts/hulk.py` in this skill's folder reads limits, resolves the latest models, counts tokens, and keeps the run history. Run it as `python3 <skill-dir>/scripts/hulk.py <command>`; each command prints one JSON object. Use it instead of reading raw Orca output, which contains account emails.

## Roles and models

| Role | Does | Model |
| --- | --- | --- |
| plan | Turns the task into an implementation plan and edits no code | Claude Opus or Fable. Without Claude: astra |
| code | Implements the plan and commits | sol in 80-90% of runs, otherwise Opus |
| tests | Adds or updates tests, runs the project's checks, commits | sol or terra |
| acceptance | Checks the result against the task and edits nothing | astra |

Always use the newest model of each family. `hulk.py models` returns the ids to pass as `--model`:

| Name | Agent | How the newest is found | Id in December 2026 |
| --- | --- | --- | --- |
| sol, astra, terra | `codex` | highest version in the Codex model catalog | `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6.1-terra` |
| Opus, Fable | `claude` | the aliases `opus` and `fable`, which Claude Code resolves itself | `claude-opus-5-5`, `claude-fable-5-2` |

If the script cannot read the catalog, or a start fails on an alias, use the id from the last column and say so.

Choosing inside a role:

- **plan**: Opus by default. Fable at complexity 8 and above when Fable is not low.
- **code**: sol unless there is a reason for Opus: the result depends on visual or wording judgment, the change is a wide refactor that needs the whole codebase in view, or Codex is low on limits. When Claude has less than 30% of its 5-hour or weekly limit left, code always goes to Codex.
- **tests**: terra for routine coverage up to complexity 6, sol when the tests need non-trivial setup or complexity is 7 and above.

Run only the roles the request needs: a call that asks only for acceptance starts one acceptance worker. The tests stage runs only when the run changes code; a change to documentation or resources alone goes from code to acceptance.

Only Claude and Codex are in use. Cursor is a reserve vendor: do not check it, offer it, or start workers on it unless the user asks for Cursor in the call. The rules for that case are in [lineups.md](references/lineups.md). Do not switch accounts with `orca account select` when a limit runs out.

## Effort

The ladder is `low`, `medium`, `high`, `xhigh`. Never use `max` or `ultra`.

A Codex model runs one step above what Claude would get for the same work. Tests and acceptance sit one step below code. The plan never runs at `low`: a weak plan costs more in the later stages than it saves.

| Complexity | Plan: Claude | Plan fallback: astra | Code: Claude | Code: Codex | Tests, acceptance: Codex |
| --- | --- | --- | --- | --- | --- |
| 1-3 | `medium` | `high` | `low` | `medium` | `low` |
| 4-6 | `high` | `xhigh` | `medium` | `high` | `medium` |
| 7-10 | `high` | `xhigh` | `high` | `xhigh` | `high` |

Claude at `xhigh` needs the user's word:

- The user asked for it in this call: use it without asking again.
- You believe the task cannot be done well otherwise, which is worth considering only at complexity 9-10: before the line-up question, ask one separate yes-or-no question, "May I use Claude at xhigh effort?", with one sentence on why. Only after a yes may a line-up contain it.
- In every other case Claude stops at `high`.

With Claude at `xhigh`, Codex stays at `xhigh`: there is no step above it to use.

## Where workers run

Workers never run in the primary checkout or under the coordinator's own chat.

1. Use the `feature-flow` skill to create the `feature/<name>` child worktree. When you are already inside the feature's child, use that one. Without `feature-flow`, create the child through Orca the way that skill describes: branch `feature/<name>`, parent is the primary checkout.
2. Start every worker in that child with `--worktree "id:<repoId>::<childPath>"`, taking the real ID from `worktree list`.

## Working files

| Path | Holds | Lifetime |
| --- | --- | --- |
| `<childPath>/.hulkestrator/` | `plan.md`, `agreed.md`, and `specs/<role>.md` | Delete the folder when acceptance passes, before the feature is closed. Keep it while a run is unfinished |
| `<absolute-git-common-dir>/hulkestrator/<name>.json` | The checkpoint of this run | Delete after the feature is closed |
| `<absolute-git-common-dir>/hulkestrator/history.jsonl` | One record per finished stage, used for estimates | Keep |

Before the first worker, add the line `.hulkestrator/` to `<absolute-git-common-dir>/info/exclude` when it is not there, so the folder never reaches a commit. Do not edit the project's `.gitignore` for it. If the user asks to keep the plan, copy `plan.md` to the place they name before deleting the folder.

## Start a worker

Read the Orca guide once per session with `orca skills get orchestration` and follow it for command syntax, wake-ups, and failures. Use the `orchestration` skill instead when it is installed. The command for each stage:

```text
ORCA orchestration worker-start --environment local --agent <agent> --model <model> --effort <effort> --worktree "id:<repoId>::<childPath>" --task-title "<role>: <feature>" --spec-file <childPath>/.hulkestrator/specs/<role>.md
```

`ORCA` is the resolved executable, not a literal command. Write each spec with the file tool from the templates in [specs.md](references/specs.md). After starting a worker, set the silence timer from [run.md](references/run.md) and end your turn: Orca wakes you when the worker reports.

## Stages

Run the stages in order, one worker at a time, because they share one worktree and one machine.

1. **plan**: reads the task and the code and writes `.hulkestrator/plan.md`. Give the user a summary of three to five lines and go on. Stop here only when the plan raises a question that only the user can answer.
2. **code**: implements the plan and commits on `feature/<name>`.
3. **tests**: covers the new behaviour, runs the project's check command, fixes test failures it caused, and commits. A defect in the implementation is reported, not patched around.
4. **acceptance**: reads the task, the plan, and the diff against `main`, runs the checks and the affected scenario, and returns `accepted` or a numbered list of defects. It runs the app on an emulator or simulator only when the user said yes to that question.

When tests or acceptance reports defects, send them to the worker that owns the code with `orchestration send --to dispatch:<dispatch_id>`, then send the result back to the same acceptance worker for a recheck. Do not start a new worker for a fix and do not fix it yourself. After three rejected rounds, stop and show the user the open defects.

When a worker stops on a rate limit, do not move its stage to another vendor on your own: tell the user what is left and offer the available replacements.

Once acceptance returns `accepted`, close the feature with `feature-flow`: merge into local `main`, remove the child, offer publication. Trust the workers' evidence; rerun a check yourself only when a report has a gap or contradicts another one.

Split a stage across several workers only when the user asks. Then give each worker its own child worktree and keep to the project's limit on parallel heavy builds.

## Questions go through the parent chat

Every question to the user is asked in your chat, and the answer is given there.

- A worker never waits for the user in its own chat. It asks you with `orchestration ask`. Answer with `orchestration reply` when the answer follows from the task or the project's instructions; otherwise ask the user in your chat first, then reply.
- Use the client's question dialog for anything with a fixed set of answers.
- Write each question and its answer into the checkpoint, so a resumed run does not ask again.

## Keep the main chat short

- Post the progress list from [run.md](references/run.md) when a stage ends and on each timer wake: one item per stage, then the time left and the finish time.
- Report a finished stage in one or two lines: what was done, the commit, the check result.
- Do not paste specs, worker output, or diffs into the chat. The user reads those in the worker's own chat.
- Keep specs and requested reports short: every extra paragraph is paid for by each worker.

## Never

- Launch an agent through `codex exec`, `nohup`, or a background shell: Orca does not show those.
- Start a worker in the primary checkout.
- Start a stage on a model or effort the user did not choose.
- Let a worker push, merge into `main`, or deploy. Publication stays with the coordinator and the user's choice.
- Mark a stage done on a report that lists a failure.
- Poll workers with `orchestration check --wait` or a watch script. The silence timer is the only clock.
