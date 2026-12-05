# Running the stages

How the coordinator keeps a run resumable, visible, and inside the limits. `HULK` below stands for `python3 <skill-dir>/scripts/hulk.py`.

## Checkpoint

Keep one file at `<absolute-git-common-dir>/hulkestrator/<name>.json` and rewrite it after every consequential step: the line-up is chosen, a worker starts, a report or question arrives, a fix round starts, a ping is sent, economy mode changes.

Record:

- the feature name, the task text, the complexity and who set it, the repository and worktree IDs, the child path;
- the chosen line-up, the answers to the Claude `xhigh` and emulator questions, every other question with its answer;
- the estimates given to the user: minutes per stage and the expected finish time;
- per stage: status, dispatch ID, agent, model, effort, start and end time, percent left in each limit window before and after, tokens;
- the fix round count, the time of the last ping, whether economy mode is on;
- the run start time and the Claude 5-hour percent left at that moment.

At the start of every call, look for a checkpoint of the named feature. If one exists and the run is unfinished, tell the user in one line where it stopped and continue from there instead of starting over. The checkpoint is a memory aid: the current state from `worker-show`, Git, and the user's latest words decides what happens next. Do not ask the line-up question again for a resumed run unless a chosen vendor became unavailable.

## Silence timer

A worker that gives no feedback for 15 minutes gets a ping. Feedback is any message from it: a report, a question, an answer to a ping.

1. After starting a worker or sending it a message, set one 15-minute timer. In Claude Code run `sleep 900` as a background shell command; it wakes you when it ends. Keep one timer at a time: when the worker reports before the timer ends, stop that background command. A timer that fires after its worker already reported is stale: end the turn without posting or checking anything. A client with no background wake has no timer: do step 2 whenever you are woken or the user writes, if 15 minutes have passed.
2. When the timer wakes you and that worker sent nothing since the last one, run `ORCA orchestration worker-show --dispatch <dispatch_id> --json`:
   - `observation.agentWait` is set: the worker is parked on a prompt only a human can answer. Bring that prompt to the user in your chat at once.
   - otherwise send a ping and set the timer again:

     ```text
     ORCA orchestration send --to dispatch:<dispatch_id> --subject "status" --body "One line: what are you doing now and how many minutes are left? Then carry on."
     ```

     A busy worker gets the message when its current turn ends, so an answer can take a while.
3. Two timers in a row with no feedback, about 30 to 40 minutes: tell the user the stage, the liveness verdict from `worker-show`, and the last lines from `worker-read --dispatch <dispatch_id> --limit 5`. Do not stop or restart the worker on your own; silence alone proves nothing.

## Progress list

Post the progress list when a stage ends and on each timer wake. Write it as a Markdown list, one stage per item, followed by one line with the time left. The source of the example:

```markdown
- ✅ **Plan** — 9 min
- ⏳ **Code** — 3 min of ≈75
- ⬜ **Tests** — ≈35 min
- ⬜ **Acceptance** — ≈25 min

≈3 h 50 min left, done by ≈19:50
```

- Send it as plain Markdown so the chat renders a list. Do not put it in a code block and do not join the stages into one line.
- Write the stage names and every other word in the user's language, each stage name capitalized and in bold.
- List every stage of the run in order. A finished stage shows the time it took; the running one shows the minutes so far and its estimate; a waiting one shows its estimate.
- Marks: ✅ finished, ⏳ running, ⬜ waiting, 🔁 back in a fix round, with the round number after the name.
- Time left is the sum of the estimates for the unfinished stages, less the time the running stage has already taken, plus the fix rounds still expected. When a stage has outrun its estimate, add half of the estimate again and say that it is running long.
- Agents work around the clock. Give time as a duration and a clock time, never as working days or shifts. Stages in one worktree run one after another, so their times add up; workers that run in parallel count as the longest of them.

## Token economy when the coordinator is Claude

Skip this section when you are not a Claude model.

On every wake, check whether the 5-hour window will last:

```text
HULK pace --start-left <percent left at run start> --start-at <run start, ISO> --minutes-left <estimated minutes to the end>
```

When it returns `"economy": true`, switch economy mode on and tell the user in one line, with the projected percent and the reset time. Leave it on until the run ends or the result has `"window_reset": true`; then take the new percent as the starting point.

In economy mode:

- post the progress list only when a stage ends, and nothing else;
- read only the worker's report: no plan, no diff, no `worker-read`;
- forward defect lists to the code worker word for word instead of rewriting them;
- write specs from the template with no additions;
- set the silence timer to 20 minutes;
- run no checks yourself.

If the next check still says the window will not last, the saving is not enough. Ask the user in your chat: move the remaining Claude stages to Codex, lower their effort by one step, or pause until the reset. Do not change a model or an effort on your own.

## Usage report

When the run ends, successfully or not, report what it cost. Do this before the worktree is removed.

```text
HULK usage --worktree <childPath> --since <run start, ISO>
```

The command lists every agent session that ran in the worktree with its model and token totals. Match sessions to stages by model and time. Take the limit cost of a stage from the checkpoint: percent left before it minus percent left after. Other chats on the same account spend the same limit, so call these numbers approximate. Write the table in the user's language.

```text
| Stage      | Model      | Time       | Tokens | Limit                         |
| plan       | Opus high  | 9 min      | 0.4 M  | Claude: 5 h −3%, week −1%     |
| code       | sol xhigh  | 48 min     | 9.1 M  | Codex: week −3%               |
| tests      | sol high   | 21 min     | 3.2 M  | Codex: week −1%               |
| acceptance | astra high | 14 min     | 2.0 M  | Codex: week −1%               |
| Total      |            | 1 h 32 min | 14.7 M | Claude: 5 h −3%. Codex: week −5% |
```

Add the number of fix rounds and the percent left now. Then write one history record per stage:

```text
HULK record --file <absolute-git-common-dir>/hulkestrator/history.jsonl --json '{"feature":"<name>","complexity":8,"role":"code","model":"gpt-6.2-sol","effort":"xhigh","minutes":48,"tokens":9100000,"codex_week":3}'
```

The limit fields are `claude_5h`, `claude_week`, and `codex_week`, in percent of the window spent. Leave out a field you could not measure.
