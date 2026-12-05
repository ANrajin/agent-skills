# Business Rules — <Feature Name>

| | |
|---|---|
| **Feature** | <What it does, one clause> |
| **Where** | <UI path, URL or entry point> |
| **Last verified** | <YYYY-MM-DD>, <code repository> `<short-hash>` |
<!-- Only with variants: | **Variants** | Describes the **<baseline>**; **<Variant>** differs only as listed in the last section. | -->

---

## Overview

**Purpose.** <Two or three sentences: what problem the feature solves and for whom.>

**Who uses it**
- **<Role>** — <what they do with it>
- **<Role>** — <what they do with it>

**Main journey**
1. <step>
2. <step>
3. <step>

**Key terms**
- **<Term>** — <meaning, and the code's name for it if different>

**Related features**
- **<Feature>** — <how it connects> (<link to its documents, if they exist>)

---

## Source files

Paths from the root of the `<code repository>` repository.

| Key | File | Role |
|---|---|---|
| `<KEY>` | `<path/to/File.ext>` | <what it's responsible for> |

---

## 1. <Section name — e.g. "Setting up a page">

| ID | Rule | Source |
|---|---|---|
| BR-01 | <One checkable behaviour, in the screen's words.> | `<KEY>:<Anchor>` |
| BR-02 | **<Field label>** is required and can be at most <n> characters. | `<KEY>:<Anchor>` |

## 2. <Section name>

| ID | Rule | Source |
|---|---|---|
| BR-NN | ... | `<KEY>:<Anchor>`, `<KEY>:<Anchor>` |

<!-- Only with variants:
## <N>. Differences on <variant names>

| ID | Rule | Source |
|---|---|---|
| BR-NN | **<Variant>:** <what that variant does differently.> | `<V><KEY>:<Anchor>` |
-->

<!-- Group sections by what happens when, not by source file. Common order:
     setup → optional vs. always-on → matching/scoping → core behaviour areas →
     outputs and notifications → integrations → access control. -->
