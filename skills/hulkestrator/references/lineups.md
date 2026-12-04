# Offer the line-ups

A line-up names a model and an effort for every role. Offer three or four of them in one question and start nothing before the user answers.

## Build the options

1. **Recommended** comes first. Build it from the role rules and the effort table in `SKILL.md` for the task's size, using only available vendors. Its label ends with `(рекомендуется)`.
2. **Cursor alternative** comes second, but only when the recommended line-up puts code on Opus: the same line-up with code moved to Opus in Cursor at the same effort. Its label ends with `(альтернатива)`.
3. Fill the remaining places with line-ups that differ in a way the user can weigh:
   - the other code model: Opus when sol is recommended, sol when Opus is;
   - a lighter one: terra on tests and every effort one step lower;
   - a stronger one: every effort one step higher within the caps, Fable on plan.

Do not offer two line-ups that differ only by one effort step in one role. Do not offer a line-up that needs an unavailable vendor, and do not put Claude at `xhigh` into any of them without the permission described in `SKILL.md`.

## Ask

Use the client's question dialog: `AskUserQuestion` in Claude Code, the user-input tool in Codex. Without a dialog, print the options as a numbered list and end your turn.

- **Question**: what is being chosen, the task size you assumed, and the availability line from `availability.md`.
- **Label**: two or three words for what sets the line-up apart, then the badge.
- **Description**: the whole line-up on one line, then one short reason to pick it.

Write the question and the options in the user's language. Example for a `hard` task where Opus is recommended for code:

```text
Вопрос: Каким составом делать «экран отслеживания посылок»? Задача сложная.
        Claude: неделя 12%, Fable 23%. Codex: неделя 84%, мало. Cursor: месяц 0%.

1. Код на Opus (рекомендуется)
   план Opus high · код Opus high · тесты sol high · приёмка astra high
   У Codex осталось мало лимита, код уходит на Claude.
2. Код в Cursor (альтернатива)
   план Opus high · код Opus в Cursor high · тесты sol high · приёмка astra high
   Тот же Opus, но расходуется лимит Cursor, а не Claude.
3. Код на sol
   план Opus high · код sol xhigh · тесты sol high · приёмка astra high
   Обычный состав, но Codex может упереться в лимит.
4. Облегчённый
   план Opus medium · код sol high · тесты terra medium · приёмка astra medium
   Быстрее и дешевле, если задача окажется проще.
```

The user may answer with their own mix. Apply it as given, except for Claude at `xhigh` without permission and for `max` or `ultra`: say why those are not used and ask again.

## After the answer

Repeat the chosen line-up in one line and start the first stage. Keep the choice for the whole run: ask again only when a vendor becomes unavailable or the user changes their mind.
