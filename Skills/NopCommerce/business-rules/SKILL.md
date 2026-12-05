---
name: business-rules
description: Generate or maintain a Business Rules document — the plain-language "what does this feature do" document that lets someone new to a project understand a feature without reading code. It opens with an overview (purpose, who uses it, the main journey, key terms, related features), then lists the feature's business rules, each linked to the file and method that enforces it. Use when the user asks to document a feature's business rules or business logic, write a feature overview for newcomers, onboarding or knowledge-base documentation for a feature, or turn a feature's code into plain-language rules. Also use to maintain an existing BUSINESS-RULES.md after a code change. Do not use for a quick chat answer to "how does X work"; answer that directly unless the user wants the document.
---

# Business Rules Documentation

Produces `BUSINESS-RULES.md` for one feature: the document someone new to the project reads first to understand what the feature is and how it behaves. Readers are new developers, QA, product people and anyone else joining the team. It pairs with the Developer Guide (the `developer-guide` skill), which explains how the feature is built.

Read `references/example.md` before writing. Copy `references/template.md` as the skeleton. The example is fictional and its stack is illustrative; the method applies to any language or framework.

## Quick workflow

1. **Read the project's conventions first** — `CLAUDE.md`, `AGENTS.md`, `README`, and the docs index (`docs/README.md` or the project's equivalent) — for the documentation location, domain vocabulary and documents that already exist. Project conventions win over this skill.
2. **Scope the feature and find its source**: entry points (controllers, handlers, jobs, commands), services, the place the core logic runs, validators, views and scripts, configuration, permissions, and other features it feeds or reads from.
3. **Read broadly, then closely.** Grep for conditionals, guards, validation, defaults and permission checks — that's where rules live — then read closely enough to state each rule precisely.
4. **Write the Overview**, then the rules, grouped the way someone thinks through the feature: setup → what's optional vs. always-on → matching/scoping → core behaviour areas → outputs and notifications → integrations → access control.
5. **Run the citation check** (see "Verification").
6. **Do the plain-language pass.**
7. **Update the docs index.**
8. **Report discrepancies** you noticed (code that contradicts a stated requirement or common sense, likely bugs) in your reply to the user. The rule states what the code does; the Developer Guide's Known issues section is where a bug is recorded.

## Document structure

1. **Title** — `# Business Rules — <Feature Name>`
2. **Header table** — Feature (one clause on what it does) · Where (UI path, URL or entry point) · Last verified (date and code commit, e.g. `2026-12-02, app 0866956`).
3. **Overview** — the part most readers need:
   - **Purpose** — two or three sentences: what problem it solves and for whom.
   - **Who uses it** — each role and what they do with it (admin, customer, visitor, scheduled job).
   - **Main journey** — the happy path in 3–6 numbered steps.
   - **Key terms** — words a newcomer won't know, or that the code and the business use differently.
   - **Related features** — what this feature feeds or depends on, with a link to their documents when they exist.
4. **Source files** — `Key | File | Role`: a 2–4 letter key per cited file (`CTL` controller, `SVC` service, `VAL` validator), so the Source column stays short.
5. **Numbered rule sections** — each a table `ID | Rule | Source`.
6. **Differences on <variants>** — last section, only when variants exist (see "Variants").

No reviewer instructions, sign-off tables, decision logs, open-questions sections, ⚠️ markers or "Related documents" sections.

## What makes a good rule

**One checkable behaviour per row.** If a sentence joins two behaviours guarded by different code, split it:

- Too broad: *"Numbers are validated and applied, with zero treated as valid and blanks left alone."*
- Right: "a number is written" · "zero counts as a number and is written" · "a blank leaves the existing value unchanged."

**Field validation is the exception: one row per field.** List all of a field's limits in one rule — "**Email Address** is required, must be a valid address, and can be at most 255 characters." Splitting every limit into its own row buries the interesting rules.

**Describe what the system does, not what it should do.** If the code conflicts with a requirement or with common sense, write the rule as the code behaves and state the consequence plainly ("a visitor from another store is sent to the login page, not shown 'page not found'"). Don't mark it as a problem in this document.

**Write for someone who doesn't read code.** Use the labels the screen shows, in bold and exactly as they appear. Class names, permission constants and column names belong only in the Source column. Gloss unavoidable jargon once. Say where things live ("Admin → Configuration → Settings").

**A planned change doesn't rewrite a rule.** The rule describes today's code until the change ships.

## Citations

A rule's Source cell cites `KEY:Anchor` — the file key plus an anchor that appears in that file: the method, property or constant that enforces the rule (`CTL:SubmitForm`, `VAL:BeUniqueSlug`, `DEF:ReservedSlugs`), or for views and scripts an element id, function name or distinctive literal (`VIEW:detectReferrerPlatform`, `FORM:submitButton`). Separate several citations with commas, each in its own backticks.

- **Never cite line numbers.** They break on almost every edit; a method name survives most changes and is as quick to find.
- **Choose the narrowest anchor that proves the rule** — the method or statement that makes the decision, not the class.
- **Prefer anchors that occur once in the file.** The check script lists ambiguous ones; narrow them when the match matters (`Edit(ProductModel` rather than `Edit`).
- **Never cite a path you haven't confirmed exists.**

## Paths and code version

- Paths start at the root of the repository that holds the code. When the code lives in a submodule or another repository, name it in the Source files heading ("paths from the root of the `app` repository").
- **Last verified** names the date and the code commit the rules were checked against. If your checkout is behind the main integration branch, read and cite that branch instead, or say which branch you used.
- Never copy secrets into the document: credentials, API keys, connection strings, tokens, customer data or internal hostnames.

## Where the file goes

Use the project's documentation convention. Otherwise ask; if the user has no preference, use `docs/<feature-slug>/BUSINESS-RULES.md`, beside the feature's Developer Guide.

## Docs index

Keep a `docs/README.md` (or the project's equivalent) with one row per documented feature: `Feature | Business Rules | Developer Guide | Last verified`. Add or update the row whenever you write or verify a document. If the project's `CLAUDE.md` doesn't point at the index, tell the user so they can add a line; don't edit `CLAUDE.md` unasked.

## Variants

Only when the same feature ships in more than one codebase or configuration that has drifted apart (forks, regional sites, editions). One document covers all of them.

1. Describe a **baseline**; the rule sections never carry variant wording.
2. **Compare before finishing**: for every cited anchor, find the same code in each variant. Whitespace and comments aren't differences; a different condition, value, message or missing feature is.
3. Add a **Variants** row to the header table, variant-prefixed keys to the Source files table (`OSVC` for the Outlet variant's `SVC`, described as "Outlet: …"), and a final section **Differences on <variants>** with rules starting **<Variant>:**.
4. Never describe a difference you haven't read; a feature that looks missing may live elsewhere.

## Rule IDs

`BR-01` upward, running across the whole document. Once the document is committed, never renumber or reuse an ID — other documents cite them. A new rule takes the next free number and sits beside the rule it belongs with (`BR-24` under `BR-09` is fine). A rule that no longer applies is deleted and its number stays unused.

## Verification

Run the bundled script and fix every problem it reports:

```
python <this skill's folder>/scripts/check_citations.py <path>/BUSINESS-RULES.md --code-root <code repository root>
```

It prints each citation with the line where its anchor was found, so you can check each still says what the rule claims. It reports undefined or unused keys, missing files, anchors not found, ambiguous anchors, duplicate IDs and references to missing rules. Re-run it whenever you maintain the document.

## Maintaining an existing document

- **Code changed:** re-run the check; update rules whose behaviour changed, add rules for new behaviour, delete rules that no longer apply, and update Last verified and the docs index.
- **A rule changed:** search the Developer Guide for its `BR-` ID and update every mention there too.

## Tone

Write like explaining to a colleague, not filing a compliance report: *"A blank tax cell is treated exactly like `0`. This is the one exception to BR-06."*

## Related resources

- `references/template.md` — blank skeleton.
- `references/example.md` — complete fictional example (Bulk Price Import).
- `scripts/check_citations.py` — citation check (Python 3, standard library only).
