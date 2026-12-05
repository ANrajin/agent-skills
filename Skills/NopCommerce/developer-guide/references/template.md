<!-- Sections marked OPTIONAL stay only when they say something the code or the Business Rules document doesn't. Delete the rest and renumber. Small feature: 100–150 lines. -->

# <Feature Name> — Developer Guide

<One paragraph: what this guide covers; that the Business Rules document holds the overview and the rules, cited here by `BR-` ID; where paths start (e.g. "Paths are from the root of the `<code repository>` repository; keys match the Business Rules document"). Then: **Last verified:** <YYYY-MM-DD>, `<code repository>` `<short-hash>`.>

| | |
|---|---|
| **What** | <What it does, one clause> |
| **Where** | <UI path or entry point> (`<route or command>`) |
| **Stack** | <Language, framework, version; module, package or plugin> |
| **Permission** | <Access control gate, if any> |
| **Heavy lifting** | <Where the real complexity lives> |

---

## 1. Orientation — things worth knowing before you start

**1. <One-line fact stated plainly.>** <Why it matters, with a `KEY:Anchor` citation.>

<!-- Only with variants:
**N. Variants.** This guide describes the **<baseline>**. **<Variant>** carries a changed copy of this code (§8, variant comparison); a change has to be made in each. -->

---

## 2. Code map

| Key | Concern | File |
|---|---|---|
| `<KEY>` | <Role> | `<path/to/File.ext>` |
| **`<KEY>`** | **<Role of the source of truth>** | `<path/to/File.ext>` |

<!-- Every file cited anywhere in the guide needs a key here, wiring files included.
     Include a callout only for a trap that genuinely exists. -->

> **<Name the trap>: `<thing that looks authoritative>` is not the source of truth.**
> <What is authoritative, and why the other one persists.>

**Tables:** `<table>` (<role>) · `<table>` (<role>)

---

<!-- OPTIONAL: mechanism a rule can't express (order of checks, transformations, two paths that must agree). Never restate a rule. -->
## 3. Business logic

### <Behaviour area>

```
<condition>  →  <outcome>     (KEY:Anchor)
```

<Prose with `KEY:Anchor` citations and (BR-NN) where the Business Rules document covers it.>

<!-- When one input behaves differently by field:

| Field | Blank | `0` | Invalid | <Edge case> |
|---|---|---|---|---|
| <Field> | <outcome> | <outcome> | <outcome> | <outcome> |
-->

---

<!-- OPTIONAL: when the call chain isn't obvious from the entry point. -->
## 4. Workflow

```
<Entry point>
  └─ <Main method>                (KEY:Anchor)
       ├─ <step>
       └─ <step>
```

**<Core unit of work>, step by step:**
1. <step>
2. <step>

**Tuning:** `<constant> = <value>` (`KEY:Anchor`)

<!-- Only with batching, retries, async parts or several components the tree can't show. -->
### Sequence

```mermaid
sequenceDiagram
    autonumber
    actor <Actor>
    participant <A>
    participant <B>

    <Actor>->><A>: <action>
    <A>->><B>: <action>
```

> <The single most important risk in this flow.>

---

<!-- OPTIONAL: when there are real diagnostic questions to answer. -->
## 5. Debugging

```sql
-- <What this returns, and what healthy looks like>
<query using @parameters>
```

<Where else runtime evidence lives: log tables, log files, dashboards.>

---

## 6. Changing it safely

- **<How to edit the source of truth correctly>** — and why the tempting shortcut breaks things.
- **<What to bump or regenerate afterwards, per the project's conventions>**.
- **<Logic that lives in two places and must be edited together>**.
- **Tests:** <current coverage>. <Highest-value cases to add.>
- **<Scale needed to exercise the interesting paths>**.

---

## 7. Known issues

| Issue | Effect | Where | Ticket |
|---|---|---|---|
| <What's wrong> | <What a user or developer sees> | `KEY:Anchor` | <ticket or —> |

<!-- Mark unreproduced findings "(by code inspection)". Write "None known." if empty. -->

---

<!-- OPTIONAL: keep only the subsections a developer would otherwise hunt for. -->
## 8. Reference

<!-- Only when they aren't plain CRUD on one controller. -->
### Endpoints

| Action | Verb | Route | Input | Permission | Returns |
|---|---|---|---|---|---|

### Configuration

| Setting | Default | Read by |
|---|---|---|

### Schema notes

<!-- Only columns whose meaning isn't obvious from the entity or builder. -->
- **`<Table>.<Column>`** — <what it means, special values> (`KEY:Anchor`).

### Migrations

| Date | Migration | Purpose |
|---|---|---|

### Hook points

| Hook | Where |
|---|---|
| <Event consumer / route / menu / permission / scheduled job; never routine DI> | `KEY:Anchor` |

<!-- Only with variants:
### Variant comparison

| Concern | <Baseline> | <Variant> |
|---|---|---|
-->

---

<!-- OPTIONAL: only when tickets or reasons are known. -->
## 9. Milestones

Full history: `git log` on the files in §2.

| Date | What changed | Ticket |
|---|---|---|
| <YYYY-MM-DD> | <Change that explains why the feature looks the way it does> | <ticket or —> |
