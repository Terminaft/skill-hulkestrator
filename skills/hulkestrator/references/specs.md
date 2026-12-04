# Worker specs

A worker starts with no memory of the coordinator's chat. Its spec is everything it knows, so each one is self-contained and short. Fill the placeholders, drop lines that do not apply, and add nothing the worker can read in the repository.

## Common block

Every spec starts with this block.

```text
Role: <plan | code | tests | acceptance> for feature <name>.
Worktree: <childPath>, branch feature/<name>. Work only here.
Read first: <AGENTS.md or CLAUDE.md>, <files or docs that define the task>.
Limits: <the project's resource limits, quoted: Gradle workers, emulator rules, disk space threshold>.
Do not push, merge into main, deploy, or touch other worktrees.
Commits: <type>: <description>, English, past tense, no co-author line. Never commit the .hulkestrator folder.
Questions: ask the coordinator with `orca orchestration ask`, then end your turn. Never wait for the user in this chat.
A message with the subject "status" gets a one-line answer; then carry on.
```

Copy the limits from the project's instructions verbatim. A worker that never read the coordinator's chat will otherwise start a full-core build or fill the disk.

## plan

```text
Task: write an implementation plan for the request below. Edit no project files and run no builds.
Request: <the user's task and acceptance criteria, verbatim where possible>.
Agreed with the user: .hulkestrator/agreed.md. Treat every decision there as fixed. If one cannot be implemented, say so as an open question instead of replacing it. (Drop this line when nothing was agreed beforehand.)
Plan contents: files to create or change per module, the order of steps, contracts and data shapes, test cases including failure paths, risks, and questions only the user can answer.
Save the plan to <childPath>/.hulkestrator/plan.md.
Report (8 lines at most): where the plan is, a summary, open questions.
```

## code

```text
Task: implement the plan at .hulkestrator/plan.md. The request behind it: <one or two sentences>. Decisions agreed with the user: .hulkestrator/agreed.md, when it exists.
Scope: <modules or paths you may edit>. Out of scope: <what to leave alone>.
If the plan is wrong or incomplete, say so in the report instead of improvising a different design.
Done when: <observable behaviour>, and <build or compile command> passes.
Report (10 lines at most): commit SHAs, what changed per module, commands run with results, deviations from the plan.
```

## tests

```text
Task: cover the behaviour added in <commit range> with tests. Test cases are listed in the plan at .hulkestrator/plan.md.
Run: <the project's check command>.
A test that fails because the implementation is wrong is a finding: report it and leave the implementation as it is.
Report (10 lines at most): commit SHAs, tests added, check result, defects found in the implementation.
```

## acceptance

```text
Task: decide whether feature <name> meets the request below. Edit nothing.
Request: <the user's task and acceptance criteria, verbatim where possible>.
Check: the decisions agreed with the user in .hulkestrator/agreed.md when it exists, the plan at .hulkestrator/plan.md, the diff of feature/<name> against main, <the project's check command>, the project's conventions in <AGENTS.md or CLAUDE.md>.
Emulator: <run this scenario on the emulator: ... | do not start an emulator or simulator>.
Verdict: the first line of the report is `accepted` or `rejected`.
Report (15 lines at most): verdict, commands run with results, numbered defects with file and line. List defects only, not style preferences.
```

## Fix round

Send a fix to the existing worker instead of starting a new one. The message carries only what changed.

```text
Acceptance rejected the result. Fix these defects and commit:
1. <defect, file:line>
2. <defect, file:line>
Report: commit SHAs and the check result.
```

Then ask the same acceptance worker to recheck:

```text
Defects 1-2 were fixed in <commit SHAs>. Recheck them and rerun <check command>. Same verdict format.
```
