# Check vendors and limits

Check before every line-up question, not once per session: limits move while workers run.

## One command

```text
ORCA account list --json
```

It runs against this machine's Orca and returns sign-in state and usage limits for every vendor. Read only Claude and Codex; the other vendors in the output are not in use. Never print the output to the chat: it contains account emails.

| Vendor | Signed in when | Limits in |
| --- | --- | --- |
| Claude | `result.claude.activeAccountId` is set | `result.rateLimits.claude`: `session`, `weekly`, and `fableWeekly` for Fable |
| Codex | `result.codex.activeAccountId` is set or `result.codex.systemDefault.hasAuth` is true | `result.rateLimits.codex`: `session`, `weekly` |

Each limit window has `usedPercent` and `resetDescription`. A window that is `null` does not apply to the plan.

## Decide

A vendor is **unavailable** when any of these holds:

- it is not signed in;
- its `rateLimits` entry has `status` other than `ok` or a non-null `error`;
- its CLI is not on `PATH` (`claude`, `codex`);
- a window that applies to the model is at 90% or more.

A vendor is **tight** when a window is between 70% and 90%. Keep a tight vendor out of the code role in the recommended line-up when another vendor can take it, and say in the option that it is tight.

Fable has its own weekly window: Fable can be unavailable while Opus is fine.

Codex may show `extraUsage.enabled` with a balance. That is paid credit beyond the plan. Do not count on it: treat the limit as reached, and mention that paid credits exist.

## When the command does not answer

Field names can change between Orca versions: read what the output actually has. If the command fails or gives no limits, fall back to sign-in checks and say that limits are unknown:

```text
codex login status
claude auth status
```

## What to tell the user

Put one line with the numbers into the line-up question, for example: `Claude: неделя 12%, Fable 23%. Codex: неделя 31%.` Name every vendor you excluded and why, with its reset time.

## When a required vendor is missing

- **No Claude**: plan goes to astra. Code goes to sol.
- **No Codex**: tests and acceptance have no model under these rules. Say so and ask whether to run them on Claude or wait for the reset; do not decide alone.
- **Neither**: start nothing. Report both reset times.

Do not reach for a reserve vendor to fill a gap. Mention that Cursor is in reserve and let the user decide.
