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

Each limit window has `usedPercent` and `resetDescription`. Count every limit by what is left: remaining is 100 minus `usedPercent`. `session` is the 5-hour window, `weekly` the 7-day one. A window that is `null` does not apply to the plan.

## Decide

A vendor is **unavailable** when any of these holds:

- it is not signed in;
- its `rateLimits` entry has `status` other than `ok` or a non-null `error`;
- its CLI is not on `PATH` (`claude`, `codex`);
- a window that applies to the model has less than 10% left.

A vendor is **low** when its 5-hour or weekly window has less than 30% left. One low window is enough.

- **Claude is low**: code always goes to Codex. Offer no line-up with code on Opus, even as a non-recommended option. Plan stays on Claude while Claude is available.
- **Codex is low and Claude is not**: recommend Opus for code and say in the option that Codex is low.
- **Both are low**: code goes to Codex. Say that both are low and when each resets.

Fable has its own weekly window: Fable can be unavailable while Opus is fine.

Codex may show `extraUsage.enabled` with a balance. That is paid credit beyond the plan. Do not count on it: treat the limit as reached, and mention that paid credits exist.

## When the command does not answer

Field names can change between Orca versions: read what the output actually has. If the command fails or gives no limits, fall back to sign-in checks and say that limits are unknown:

```text
codex login status
claude auth status
```

## What to tell the user

Put one line with the numbers into the line-up question, for example: `Осталось. Claude: 5 часов 93%, неделя 88%, Fable 77%. Codex: неделя 69%.` Name every vendor you excluded and why, with its reset time.

## When a required vendor is missing

- **No Claude**: plan goes to astra. Code goes to sol.
- **No Codex**: tests and acceptance have no model under these rules. Say so and ask whether to run them on Claude or wait for the reset; do not decide alone.
- **Neither**: start nothing. Report both reset times.

Do not reach for a reserve vendor to fill a gap. Mention that Cursor is in reserve and let the user decide.
