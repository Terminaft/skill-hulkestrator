# Check vendors and limits

Check before every line-up question, not once per session: limits move while workers run.

## One command

```text
python3 <skill-dir>/scripts/hulk.py limits
```

It reads `orca account list --json` on this machine and returns, for `claude`, `fable`, and `codex`, a `state`, the `reason`, and the percent **left** in each window with its reset time. `left_line` is a ready one-line summary. Do not run the Orca command yourself to print it: its output contains account emails.

Every limit is counted by what is left, not by what is used. `5h` is the 5-hour window, `week` the 7-day one. A window that is `null` does not apply to the plan.

## States

| State | Means |
| --- | --- |
| `ok` | Signed in, CLI on `PATH`, 30% or more left in every window |
| `low` | Less than 30% left in the 5-hour or the weekly window. One low window is enough |
| `unavailable` | Not signed in, Orca reports an error, the CLI is missing, or a window has less than 10% left |
| `unknown` | Signed in, but Orca returned no limit data |

What follows from them:

- **Claude is low**: code always goes to Codex. Offer no line-up with code on Opus, even as a non-recommended option. Plan stays on Claude while Claude is available.
- **Codex is low and Claude is not**: recommend Opus for code and say in the option that Codex is low.
- **Both are low**: code goes to Codex. Say that both are low and when each resets.
- **Fable is low or unavailable**: plan goes to Opus. Fable has its own weekly window and can be low while Opus is fine.
- **`unknown`**: treat the vendor as available and say that its limits could not be read.

Codex may report `paid_credits: true`. That is paid credit beyond the plan. Do not count on it: treat the limit as reached, and mention that paid credits exist.

## When the command does not answer

If the script fails, fall back to sign-in checks and say that limits are unknown:

```text
codex login status
claude auth status
```

## What to tell the user

Put the percent left into the line-up question, in the user's language, for example: `Осталось. Claude: 5 часов 78%, неделя 86%, Fable 73%. Codex: неделя 68%.` Name every vendor you excluded and why, with its reset time.

## When a required vendor is missing

- **No Claude**: plan goes to astra. Code goes to sol.
- **No Codex**: tests and acceptance have no model under these rules. Say so and ask whether to run them on Claude or wait for the reset; do not decide alone.
- **Neither**: start nothing. Report both reset times.

Do not reach for a reserve vendor or another account to fill a gap. Mention that Cursor is in reserve and let the user decide.
