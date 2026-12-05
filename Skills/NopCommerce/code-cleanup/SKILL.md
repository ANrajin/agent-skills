---
name: "code-cleanup"
description: "Clean up commented-out code, noise comments and useless XML docs in custom nopCommerce plugin code, during feature work or code review; escalate unclear cases."
---

# Code Cleanup

Legacy and new projects often contain commented-out (dead) code, comments that restate the logic, and XML documentation that adds nothing. We build finished products, not libraries for outside consumers, so this noise only hurts readability. This skill decides what to remove, what to keep, and what to escalate to the user.

Apply it in two situations:
- **Feature work**: whenever you modify an existing feature or file.
- **Code review**: whenever you review a change (diff, MR/PR, or files the user points to).

## Hard boundaries

1. **Never touch nopCommerce source code.** That means `Libraries/` (Nop.Core, Nop.Data, Nop.Services), `Presentation/` (Nop.Web, Nop.Web.Framework, Admin area), `Tests/`, and the plugins that ship with nopCommerce (e.g. `Nop.Plugin.Payments.*`, `Nop.Plugin.Shipping.*`). This applies even if the core was customized.
2. **Only custom plugins our team owns** are in scope. If a plugin may come from a third-party vendor (purchased plugin, vendor namespace, licence header), don't touch it. List it as escalated.
3. **Only comments and commented-out code.** Never change executable code, rename things, reorder members, remove `using` directives or refactor as part of cleanup. The cleanup must not change behaviour.
4. **Scope = the area you are working in.** During feature work, clean only the action/method, view, or view section you are changing. Do not clean the rest of the file. Instead, if you see cleanup elsewhere in the file that is worth doing, list it under "Suggested file-level cleanup" in the report and wait for the user to approve it.

## What to look for

- C#: `//` and `/* */` comments, `///` XML docs, commented-out statements/blocks, `#if false` / `#if NEVER` blocks
- Razor views (`.cshtml`): `@* *@`, `<!-- -->`, commented-out markup, commented-out `<script>` / JS inside views
- JS/CSS files belonging to the plugin: `//` and `/* */`

## Decision rules

Go through every comment in scope and classify it as REMOVE, KEEP or ESCALATE. When in doubt, ESCALATE. Never guess.

### REMOVE
- Commented-out code with no explanation of why it was kept (git history preserves it)
- Comments that restate what the code plainly does (`// get the customer`, `// loop through items`, `// save changes`)
- XML docs that only restate the member's name/signature (`/// <summary>Gets the order</summary>` on `GetOrderAsync`; `<param name="orderId">Order identifier</param>`; `<returns>The task result</returns>` boilerplate)
- Author/date/changelog comments (`// Added by X on 12/03/2019`, `// modified for v2`)
- Comments that are clearly wrong or outdated compared to the current code, **only if** the code is clearly correct and the comment is just stale
- Empty or placeholder comments (`//`, `// TODO` with no text, `/// <summary></summary>`)

### KEEP
- **Why** comments: a business rule, client requirement, non-obvious constraint, or reason behind an unusual approach (`// Client requires VAT rounding per line, not per order`)
- Workaround explanations (`// nopCommerce 4.40 bug: event fires twice, so guard here`)
- Warnings (`// Do not await here — causes deadlock in scheduled task`)
- Licence/copyright headers
- Tooling directives: `#pragma`, `// ReSharper disable ...`, analyzer suppressions, `#region` markers
- Comments referencing a ticket **and** explaining the reason

### ESCALATE (do not change; report)
- Commented-out code with any sign it was kept on purpose: words like "temporarily", "disabled", "client asked", "until", "do not remove", "rollback", a ticket number, a date, or a person's name
- `TODO`, `FIXME`, `HACK`, `NOTE` comments with real content (they may be open work)
- XML docs that carry real information beyond the signature (side effects, business meaning, thrown exceptions, cache behaviour, units/format of a parameter). Ask whether to keep as XML doc, turn it into a plain comment, or remove it
- Comments that contradict the code where you can't tell which one is right (this may be a bug, so flag it as one)
- Large commented-out blocks that look like an alternative implementation or a feature switch
- Anything you cannot classify with confidence

## Feature-work workflow

1. Do the requested feature work first. Note the comments in your working area as you go, but finish the task before cleaning.
2. Apply REMOVE decisions within your working area only.
3. Build the solution (or at least the plugin project) to confirm nothing broke.
4. **Separate commit.** Commit the cleanup on its own, separate from the feature change, e.g. `chore(cleanup): remove dead code and noise comments in <area>`. Never mix cleanup and feature changes in one commit. If you're not allowed to commit, keep the changes clearly separable and tell the user exactly which hunks are cleanup so they can commit them separately.
5. Produce the Cleanup Report (below). Escalations are collected and listed at the end. Do not stop mid-task to ask.

## Code-review workflow

When reviewing, do not edit the code. Check the changed lines for the same problems (new commented-out code, noise comments, useless XML docs, all in custom plugins only) and report them as review findings using the same REMOVE / ESCALATE classification, with file and line. Developers keep adding this noise even in new projects, so flag it in new code too.

## Cleanup Report

At the end, always output:

```
## Cleanup Report

### Removed (<count>)
| File:Line | What was removed | Reason |
|---|---|---|

### Needs your decision (<count>)
| # | File:Line | Comment (short excerpt) | Why unsure | Suggested action |
|---|---|---|---|---|

### Suggested file-level cleanup (outside my working area, not done)
| File | What could be cleaned | Approx. size |
|---|---|---|
```

Omit empty sections. Keep excerpts short (one line). For "Needs your decision", let the user answer by number (e.g. "1 remove, 2 keep, 3 convert to comment"), then apply the answers as a follow-up cleanup commit.