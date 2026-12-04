# Offer the line-ups

A line-up names a model and an effort for every role. Offer three or four of them in one question and start nothing before the user answers.

## Build the options

1. **Recommended** comes first. Build it from the role rules and the effort table in `SKILL.md` for the task's size, using only available vendors. Its label ends with `(рекомендуется)`.
2. Fill the remaining places with line-ups that differ in a way the user can weigh:
   - the other code model: Opus when sol is recommended, sol when Opus is. Leave it out when Claude is low: then code is always on Codex;
   - a lighter one: terra on tests and every effort one step lower;
   - a stronger one: Fable on plan and every effort one step higher where the caps allow.

Do not offer two line-ups that differ only by one effort step in one role. Do not offer a line-up that needs an unavailable vendor, and do not put Claude at `xhigh` into any of them without the permission described in `SKILL.md`.

## Ask

Use the client's question dialog: `AskUserQuestion` in Claude Code, the user-input tool in Codex. Without a dialog, print the options as a numbered list and end your turn.

- **Question**: what is being chosen, the task size you assumed, and the availability line from `availability.md`.
- **Label**: two or three words for what sets the line-up apart, then the badge.
- **Description**: the whole line-up on one line, then one short reason to pick it.

Write the question and the options in the user's language. Example for a `hard` task:

```text
Вопрос: Каким составом делать «экран отслеживания посылок»? Задача сложная.
        Осталось. Claude: 5 часов 93%, неделя 88%, Fable 77%. Codex: неделя 69%.

1. Код на sol (рекомендуется)
   план Opus high · код sol xhigh · тесты sol high · приёмка astra high
   Обычный состав для сложной задачи.
2. Код на Opus
   план Opus high · код Opus high · тесты sol high · приёмка astra high
   Если важнее аккуратность интерфейса и текстов.
3. План на Fable
   план Fable high · код sol xhigh · тесты sol high · приёмка astra high
   Сильнее план, расходуется отдельный лимит Fable.
4. Облегчённый
   план Opus medium · код sol high · тесты terra medium · приёмка astra medium
   Быстрее и дешевле, если задача окажется проще.
```

The user may answer with their own mix. Apply it as given, except for Claude at `xhigh` without permission and for `max` or `ultra`: say why those are not used and ask again.

## After the answer

Repeat the chosen line-up in one line and start the first stage. Keep the choice for the whole run: ask again only when a vendor becomes unavailable or the user changes their mind.

## Cursor in reserve

Cursor is not part of the line-ups. Use this section only when the user asks for Cursor in the call.

- Check it the same way as the other vendors: signed in when `result.rateLimits.cursorAuthConfigured` is true, limits in `result.rateLimits.cursor` (`monthly` and `buckets`), CLI `cursor-agent`.
- Cursor takes the code role only, on agent `cursor` with Opus. A Cursor model id carries its effort (`claude-opus-5-5-high`): pick the id for the chosen effort from `cursor-agent models` and leave `--effort` out. The rule about Claude at `xhigh` applies here too.
- When the recommended line-up has code on Opus, the Cursor line-up goes right after it: the same line-up with code moved to Cursor. Its label ends with `(альтернатива)`.
