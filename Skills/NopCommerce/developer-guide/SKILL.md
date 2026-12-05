---
name: developer-guide
description: Generate or maintain a Developer Guide — the "how is it built" document for one feature, so a developer new to the project gets productive on it fast without breaking something. Always covers orientation, a code map, how to change it safely and known issues; adds business logic, workflow, debugging queries, reference and milestones only where they say something non-obvious, so the guide's length scales with the feature. Use when the user asks for a developer guide, a feature onboarding doc for developers, a code map or architecture notes for a module, or a technical writeup of how a feature is implemented. Also use to maintain an existing DEVELOPER-GUIDE.md after a code change, or when the companion Business Rules document changes.
---

# Developer Guide Documentation

Produces `DEVELOPER-GUIDE.md` for one feature: what a developer reads before touching code they didn't write. It compresses an afternoon of reading source and asking around into fifteen minutes. It pairs with the Business Rules document (the `business-rules` skill): that one gives the overview and *what the feature does*, rule by rule; this one explains *how it's built and what will trip you up*. They cross-reference by `BR-` ID instead of repeating each other.

Read `references/example.md` before writing; it shows a complex feature, so most guides will be shorter. Copy `references/template.md` as the skeleton and delete the optional sections that have nothing to say. The example is fictional and its stack is illustrative; the method applies to any language or framework.

## Quick workflow

1. **Read the project's conventions first** — `CLAUDE.md`, `AGENTS.md`, `README`, contribution guides and the docs index. They supply the raw material for "Changing it safely": versioning and release rules, migration rules, locale files, files that must be edited together. Project conventions win over this skill.
2. **Scope the feature and find its source**: entry points, services, where the core logic runs, views and scripts, configuration and constants, entities and schema, hook points (routing, events, menus, permissions, scheduled jobs), and other modules that read its data.
3. **Read broadly, then closely.** Find where complexity concentrates — it's rarely even — then read those parts closely enough to cite them precisely. Decide the feature's size (see "Size the guide to the feature").
4. **If the Business Rules document exists, reuse its keys** for the same files and cite its rules by `BR-` ID. If it doesn't, the guide stands alone; suggest writing it.
5. **Write the sections in order**; they build on each other.
6. **Cut** what the Business Rules document, a single file or the project conventions already say (see "Size the guide to the feature").
7. **Run the citation check** (see "Verification").
8. **Update the docs index** and report anything you found that looks like a bug.

## Size the guide to the feature

The guide holds only what a developer couldn't get quickly by opening the code or reading the Business Rules document. Every extra line is one more thing to keep true, so a short guide that is all signal beats a complete one.

| Feature | Typical shape | Length |
|---|---|---|
| **Small**: CRUD screens plus one or two actions, logic in a controller or one service | Core sections; Business logic and Reference only for what's non-obvious | 100–150 lines |
| **Medium**: several services, an integration, a background job | Core sections plus Business logic, Workflow, Reference | 150–250 lines |
| **Complex**: stored procedures, batching, async flows, several integrations or variants | All sections that have content | up to ~400 lines |

Before finishing, cut:

- **Anything the Business Rules document already says.** If a paragraph would only restate a rule, drop it, or reduce it to the `BR-` ID where the mechanism is discussed. Business logic is for what a rule can't express: the order of checks, where a value is transformed, two code paths that must agree.
- **Anything one file shows at a glance**: standard CRUD endpoints, a schema that the entity or builder states plainly, routine dependency registration.
- **Project-wide conventions** already in `CLAUDE.md`, `AGENTS.md` or the like. Refer to them; don't copy them. Keep only how they bite this feature.
- **A diagram that repeats the call tree.**
- **History with no reasons.** Milestones without tickets or explanations add nothing `git log` doesn't.

## Document structure

**Core — always present:**

1. **Title** — `# <Feature Name> — Developer Guide`
2. **Opening paragraph** — what this covers, that the Business Rules document holds the overview and rules (cited by `BR-` ID), where paths start, and the **Last verified** date and commit.
3. **Quick facts** — What · Where (UI path, route, command) · Stack (language, framework, version, module) · Permission · **Heavy lifting**: where the real complexity lives ("the controller action, there is no service", "a stored procedure, not the C#"). That row alone saves a newcomer twenty minutes in the wrong layer.
4. **Orientation** — a short numbered list (one item is fine) of facts that would send a newcomer the wrong way: routing that isn't where you'd look, data split across tables, a misleading name, dead code that looks alive, variant copies.
5. **Code map** — `Key | Concern | File` for the files a developer will open for this feature, usually under 15. A wiring file (startup, routes, menu) gets a key only when the guide cites it. Bold the source of truth when several files could be mistaken for it. Follow with a plain blockquote callout for each file or setting that *looks* authoritative but isn't (see below). End with a one-line list of tables touched.
6. **Changing it safely** — feature-specific only: how to edit the source of truth (and why the tempting shortcut breaks things); logic that lives in two places; where the project's conventions bite this feature in a non-obvious way; test coverage and the highest-value cases to add; scale needed to exercise interesting paths; with variants, that an edit here doesn't reach them.
7. **Known issues** — `Issue | Effect | Where | Ticket`: confirmed or strongly suspected bugs and limitations, one row each. Mark anything found by reading code but not reproduced: *(by code inspection)*. If the project uses an issue tracker, suggest filing each one and put the ticket in the row. Remove a row when the fix ships. Leave the section with "None known." rather than deleting it.

**Include only when it has something non-obvious to say** (number sections in the order they appear):

- **Business logic** — the mechanism, precise enough to change correctly: small decision tables and arrow pseudocode (`condition → outcome`), each with a citation. A per-input table (rows = inputs, columns = blank / zero / invalid / edge case) works well when one input behaves differently by field. State counter-intuitive behaviour here, where it happens. Goes after the Code map.
- **Workflow** — the runtime call chain as an annotated tree, the core unit of work step by step, and tuning constants. Add a mermaid `sequenceDiagram` only when the flow has batching, retries, async parts or several components the tree can't show clearly. End with one callout naming the most important risk in the flow.
- **Debugging** — copy-pasteable queries or commands answering real diagnostic questions. The comment above each must say what it returns and what healthy looks like. Goes before Changing it safely.
- **Reference** — after Known issues; only the subsections a developer would otherwise have to hunt for: configuration/settings (key, default, read by), migrations in order, **hook points** (event consumers, routing hooks, menu entries, permission registration, scheduled jobs; never routine dependency injection), schema notes for columns whose meaning isn't obvious, and endpoints only when they aren't plain CRUD on one controller. Add the variant comparison last if variants exist.
- **Milestones** — last: 3–6 rows `Date | What changed | Ticket`, only when tickets or reasons are known and explain why the feature looks the way it does. Point readers to `git log` for full history.

Never add a "Gotchas" / "Traps" section or "see Gotcha N" markers — put each fact where it belongs (Orientation, a Code map callout, Business logic, Workflow or Known issues). Never use ⚠️ markers.

## Citations

Cite code as `KEY:Anchor`: a key from the Code map plus an anchor that appears in that file — the method, property, constant or statement that does the work (`CTL:SubmitForm`, `SVC:RemoveByPrefixAsync`), or for views and scripts an element id, function name or distinctive literal. Every file you cite needs a key in the Code map, including wiring files such as startup and route registration.

- **In code blocks** (pseudocode, call trees), put the citation last on the line in parentheses, `(KEY:Anchor)`, optionally followed by `, BR-NN`. The script checks those too; a citation in the middle of a line or after other text in the parentheses is not checked.
- **Never cite line numbers.** They break on almost every edit; an anchor survives most changes and is as quick to find.
- **Choose the narrowest anchor that proves the point**, and prefer one that occurs once in the file.
- **Reuse the Business Rules document's keys** for the same files; the check script flags a key that maps to different files in the two documents.
- **Never cite a path you haven't confirmed exists.**

## Paths, code version and secrets

- Paths start at the root of the repository that holds the code. When the code lives in a submodule or another repository, say so in the opening paragraph.
- **Last verified** names the date and the code commit you read. If your checkout is behind the main integration branch, read and cite that branch instead, or say which branch you used.
- Never copy secrets into the guide: credentials, API keys, connection strings, tokens, customer data or internal hostnames. Debugging queries use parameters (`@id`), never real customer values.

## Where the file goes

Use the project's documentation convention. Otherwise ask; if the user has no preference, use `docs/<feature-slug>/DEVELOPER-GUIDE.md`, beside the Business Rules document. Add or update the feature's row in the docs index (`docs/README.md` or the project's equivalent): `Feature | Business Rules | Developer Guide | Last verified`.

## Source of truth vs. looks authoritative

Codebases accumulate stale copies, unused code and settings whose names promise more than they do: a `.sql` script beside the migration that really creates the object, a locale file nothing imports, a checkbox the save logic overwrites, a constant only read by dead code. Hunt for these; they cost a newcomer real time and nobody thinks to mention them. Say which one is authoritative and why the other persists. Don't invent one when none exists.

## Variants

Only when the feature ships in more than one codebase or configuration that has drifted apart. One guide covers all of them, describing a baseline.

1. **Orientation item:** this guide describes the baseline; the variants carry changed copies (point to the variant comparison); a change has to be made in each.
2. **Variant comparison** as the last Reference subsection: `Concern | <Baseline> | <Variant>`, citing the variant keys of the Business Rules document.
3. **One bullet in "Changing it safely"** naming which variants hold their own copy.
4. **Compare first, write second**; never describe a difference you haven't read.

## Citing the Business Rules document

Cite, don't duplicate: when a logic section touches a behaviour the Business Rules document covers, add `(BR-NN)`. When a rule changes, search this guide for its `BR-` ID and update every mention. Section numbers collide across documents, so cite `BR-` IDs across them, never "see §N"; within this guide, "§3" is fine.

## Verification

Run the bundled script and fix every problem it reports:

```
python <this skill's folder>/scripts/check_citations.py <path>/DEVELOPER-GUIDE.md --code-root <code repository root> --rules <path>/BUSINESS-RULES.md
```

Leave out `--rules` when there is no Business Rules document. The script prints each citation with the line where its anchor was found, so you can check each still says what the guide claims. It reports undefined or unused keys, missing files, anchors not found, ambiguous anchors, `BR-` IDs that don't exist in the Business Rules document, and keys that map to different files in the two documents. Also re-read every statement next to a `BR-` citation against that rule; the script can't tell whether they agree.

## Maintaining an existing guide

- **Code changed:** re-run the check, update the sections it touches, add a migration row, update Known issues, and update Last verified and the docs index. Add an optional section only if the change gives it something non-obvious to say; add a Milestones row only for a change that reshapes the feature.
- **A rule in the Business Rules document changed:** grep for its `BR-` ID and update every mention.
- **A file joins the feature:** give it a key in the Code map and check whether it creates a new "looks authoritative" trap.

## Related resources

- `references/template.md` — blank skeleton.
- `references/example.md` — complete fictional example (Bulk Price Import), the companion of the business-rules skill's example.
- `scripts/check_citations.py` — citation and alignment check (Python 3, standard library only).
