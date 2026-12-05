# Offer the line-ups

A line-up names a model and an effort for every role. Offer three or four of them in one question, each with an estimate of time and limits, and start nothing before the user answers.

## Build the options

1. **Recommended** comes first. Build it from the role rules and the effort table in `SKILL.md` for the task's complexity, using only available vendors. Its label ends with the badge `(recommended)`.
2. Fill the remaining places with line-ups that differ in a way the user can weigh:
   - the other code model: Opus when sol is recommended, sol when Opus is. Leave it out when Claude is low: then code is always on Codex;
   - a lighter one: terra on tests and every effort one step lower, with the plan never below `medium`;
   - a stronger one: Fable on plan and every effort one step higher where the caps allow.

Do not offer two line-ups that differ only by one effort step in one role. Do not offer a line-up that needs an unavailable vendor, and do not put Claude at `xhigh` into any of them without the permission described in `SKILL.md`.

## Estimate time and limits

Give every option an approximate duration and an approximate limit cost.

**Source.** Ask the history first:

```text
python3 <skill-dir>/scripts/hulk.py history --file <absolute-git-common-dir>/hulkestrator/history.jsonl --complexity <1-10>
```

It returns the median minutes, tokens, and percent of each limit window spent per role, model, and effort in this repository, taken from runs in the same complexity band (1-3, 4-6, 7-8, 9-10). Use a median that rests on at least three runs. For a stage without one, use the starting values below for time and say that the limit cost is not measured yet instead of inventing a number.

Starting values, minutes per stage:

| Complexity | plan | code | tests | acceptance | fix rounds |
| --- | --- | --- | --- | --- | --- |
| 1-3 | 5 | 10 | 10 | 10 | 0 |
| 4-6 | 10 | 30 | 20 | 15 | 1 |
| 7-8 | 20 | 75 | 35 | 25 | 2 |
| 9-10 | 30 | 120 | 50 | 35 | 2 |

Inside a band, lean toward the lower or the upper neighbour: a 4 takes less than a 6.

**How to count time.**

- Agents work around the clock without breaks. The estimate is elapsed time from start to finish, given as a duration and a clock time: "≈2 h 10 min, done by ≈03:40". Never convert it into working days, shifts, or person-hours.
- Stages in one worktree run one after another: add them up. Workers that run in parallel count as the longest of them, not the sum.
- Add the fix rounds from the table. A round is half of the code time plus half of the acceptance time.
- Add the emulator run to acceptance when the user is likely to ask for it.

**How to count limits.** Add the history medians per window and compare with what is left. When the sum would take a window below 30% left, say so in that option; when it would take it below 10%, do not recommend that option.

## Ask

Use the client's question dialog. In Claude Code that is `AskUserQuestion`. In Codex it is `request_user_input`, which exists only in Plan mode; in other modes, and in any client without a dialog, print the options as a numbered list and end your turn.

- **Question**: what is being chosen, the complexity and whether the user gave it or you estimated it, and the percent left from `availability.md`.
- **Label**: two or three words for what sets the line-up apart, then the badge.
- **Description**: the whole line-up on one line, the estimate on the next, then one short reason to pick it.

Write the question, the labels, the badges, and the reasons in the user's language; the example is in English only to show the shape. Example for complexity 8:

```text
Question: Which line-up for "parcel tracking screen"? Complexity 8 of 10 (my estimate).
          Left. Claude: 5 hours 78%, week 86%, Fable 73%. Codex: week 68%.

1. Code on sol (recommended)
   plan Opus high · code sol xhigh · tests sol high · acceptance astra high
   ≈3 h 20 min, done by ≈05:10 · Claude: 5 h −4% · Codex: week −6%
   The usual line-up for a task this complex.
2. Code on Opus
   plan Opus high · code Opus high · tests sol high · acceptance astra high
   ≈3 h, done by ≈04:50 · Claude: 5 h −35%, less than 30% would be left · Codex: week −3%
   When the polish of the interface and wording matters most.
3. Plan on Fable
   plan Fable high · code sol xhigh · tests sol high · acceptance astra high
   ≈3 h 30 min, done by ≈05:20 · Fable: week −3% · Codex: week −6%
   A stronger plan; spends Fable's separate limit.
4. Lighter
   plan Opus medium · code sol high · tests terra medium · acceptance astra medium
   ≈1 h 50 min, done by ≈03:40 · Claude: 5 h −2% · Codex: week −3%
   Faster and cheaper if the task turns out simpler.
```

The user may answer with their own mix or another complexity. For a new complexity, rebuild the line-ups and ask once more. Apply a mix as given, except for Claude at `xhigh` without permission and for `max` or `ultra`: say why those are not used and ask again.

## The emulator question

When the project is an app and checking the result means seeing it run on a device, ask in the same dialog, as a second question: "Run acceptance on the emulator?" with the answers "Yes" and "No, checks and diff review only". Add the cost to the option: an emulator run is slow and heavy on the machine. Do not ask for a library, a backend, or a change with nothing to see on screen. Put the answer into the acceptance spec.

## After the answer

Repeat the complexity, the chosen line-up, its estimate, and the emulator answer in one line, save them to the checkpoint, and start the first stage. Keep the choice for the whole run: ask again only when a vendor becomes unavailable or the user changes their mind.

## Cursor in reserve

Cursor is not part of the line-ups. Use this section only when the user asks for Cursor in the call.

- Check it yourself: signed in when `result.rateLimits.cursorAuthConfigured` is true in `orca account list --json`, limits in `result.rateLimits.cursor` (`monthly` and `buckets`), CLI `cursor-agent`.
- Cursor takes the code role only, on agent `cursor` with Opus. A Cursor model id carries its effort (`claude-opus-5-5-high`): pick the id for the chosen effort from `cursor-agent models` and leave `--effort` out. The rule about Claude at `xhigh` applies here too.
- When the recommended line-up has code on Opus, the Cursor line-up goes right after it: the same line-up with code moved to Cursor. Its label ends with the badge `(alternative)`.
