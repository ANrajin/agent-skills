<!--
WORKED EXAMPLE — read this before drafting your first Developer Guide.

Fictional feature, fictional codebase; the stack (C#, a SQL Server stored procedure)
is illustrative. It is a COMPLEX feature (a stored procedure, batching, a variant), so it
uses every section; a small feature's guide drops most optional sections and runs
100–150 lines. Its companion is the example in the business-rules skill: the keys
are the same, and every BR- ID cited here exists there.

What to notice:
- The opening paragraph sends readers to the Business Rules document for the
  overview and rules, and states where paths start and when the guide was verified.
- "Heavy lifting" says up front that the logic is in a stored procedure.
- Citations are KEY:Anchor, never line numbers. Wiring files (startup, menu) have
  keys too, so every citation is checkable by the script.
- §2's callout names a real trap: a stale .sql script beside the migration that
  actually defines the procedure.
- Counter-intuitive behaviour is stated in §3 and §4 where it happens; confirmed or
  suspected bugs are in Known issues, not scattered as warnings.
- Reference lists only non-obvious hook points, not every DI registration.
- Milestones has four rows that explain the feature's shape, not a git log copy.
- The sequence diagram earns its place because of batching; a plain request flow
  would stop at the call tree.
- Business logic covers mechanism the rules can't express (where the clamp happens,
  parse vs. procedure); it cites BR- IDs instead of restating them.
-->

# Bulk Price Import — Developer Guide

Read this before touching the CSV price importer. The Business Rules document has the overview (who uses it, the main journey, key terms) and the rules, cited here by `BR-` ID; this guide covers how it's built and what will trip you up. Paths are from the root of the `shop-app` repository, and keys match the Business Rules document. **Last verified:** 2026-11-20, `shop-app` `4e1c9ab`.

| | |
|---|---|
| **What** | Bulk-updates product price, stock and tax rate from an uploaded CSV, matched by SKU |
| **Where** | Admin → Catalog → **Bulk Price Import** (`/Admin/PriceImport/Index`) |
| **Stack** | ASP.NET Core 8 MVC, SQL Server; `src/Services` and `src/Web` |
| **Permission** | Manage Products |
| **Heavy lifting** | The `ApplyPriceImport` stored procedure. The C# only parses the file and hands it over in batches. |

---

## 1. Orientation — things worth knowing before you start

**1. The procedure's source is a C# string.** `ApplyPriceImport` is defined in `PriceImportProcedure.cs` and applied by migrations (`SP:Apply`). Editing it in a database client works until the next deploy silently replaces it.

**2. Variants.** This guide describes the **Main site**. The **Outlet site** carries a changed copy of the service and procedure (§8, variant comparison); a change has to be made in each.

---

## 2. Code map

| Key | Concern | File |
|---|---|---|
| `CTL` | Controller (page, upload, export) | `src/Web/Areas/Admin/Controllers/PriceImportController.cs` |
| `SVC` | CSV reading, parsing, batching | `src/Services/Catalog/PriceImportService.cs` |
| **`SP`** | **Stored procedure (source of truth for the rules)** | `src/Data/Migrations/PriceImportProcedure.cs` |
| `DEF` | Batch size and timeout | `src/Services/Catalog/PriceImportDefaults.cs` |
| `REG` | Service registration | `src/Web/Infrastructure/ServiceRegistration.cs` |
| `MENU` | Admin menu entry | `src/Web/Areas/Admin/Infrastructure/AdminMenu.cs` |
| `OSVC` | Outlet: parsing | `outlet/src/Services/Catalog/PriceImportService.cs` |
| `OSP` | Outlet: stored procedure | `outlet/src/Data/Migrations/PriceImportProcedure.cs` |

> **Stale script: `scripts/sql/ApplyPriceImport.sql` is not the running procedure.**
> It is the first version, kept from before the procedure moved into migrations. Nothing executes it.

**Tables:** `PriceImportStaging` (one batch at a time) · `PriceImportLog` (results log) · `TaxRateMapping` · `Product`

---

## 3. Business logic

### Per-column outcomes

| Column | Blank | `0` | Negative | Invalid text |
|---|---|---|---|---|
| Price | Unchanged: sent as `NULL`, the update skips it | Set to `0` | Set to `0` + warning (BR-09, BR-24) | Rejected, warning, unchanged (BR-07) |
| Stock | Unchanged | Set to `0`, then hidden (BR-16) | Set to `0` + warning, then hidden | Rejected, warning, unchanged |
| Tax Rate | **Treated as `0`**: tax-exempt, category cleared (BR-19) | Tax-exempt, category cleared | Matches no branch: unchanged, **no** warning | Rejected, warning, unchanged |

Parsing is in `SVC:ParseDecimalCell`; the negative warning is added by the service (`SVC:AddNegativeValueWarning`) but the clamp to `0` happens in the procedure (`SP:CASE WHEN s.Price < 0`). **Update Price** unticked forces every Price to `NULL` at parse time (`SVC:updatePrice`; BR-10). Stock has no switch: the controller passes `updateStock: true` (`CTL:updateStock: true`; BR-11).

### Visibility

```
stock = 0 AND NOT ManualVisibility  →  Published = 0     (SP:SET p.Published = 0)
stock > 0 AND NOT ManualVisibility  →  Published = 1     (SP:SET p.Published = 1)
ManualVisibility                    →  untouched; stock is still written
```

The check reads stock **after** the write, so a row whose Stock was blank or rejected still has its visibility re-evaluated (BR-16 to BR-18).

---

## 4. Workflow

```
POST PriceImportController.Import                        (CTL:Import)
  └─ PriceImportService.ImportAsync                      (SVC:ImportAsync)
       ├─ clear the whole PriceImportLog                  (SVC:ClearLogAsync, BR-21)
       ├─ read rows, parse per column, collect warnings
       │    └─ every 500 rows: bulk-insert staging, EXEC ApplyPriceImport   ← own transaction
       ├─ flush the last partial batch
       └─ merge parse warnings into log rows by SKU
```

**`ApplyPriceImport`, per batch, in one transaction (`SP:BEGIN TRANSACTION`):** dedupe by SKU keeping the last row (`SP:ROW_NUMBER() OVER`) → match products (`SP:p.Deleted = 0`) → clamp negatives → update Price and Stock → show/hide → tax category (`SP:JOIN TaxRateMapping`) → write log rows → commit.

**Tuning:** `BatchSize = 500` (`DEF:BatchSize`).

### Sequence

```mermaid
sequenceDiagram
    autonumber
    actor Admin
    participant C as PriceImportController
    participant S as PriceImportService
    participant SP as ApplyPriceImport

    Admin->>C: POST Import (file, Update Price)
    C->>S: ImportAsync(stream, updatePrice, updateStock: true)
    S->>S: clear results log
    loop every 500 rows
        S->>SP: EXEC with staged batch
        SP->>SP: BEGIN TRAN, dedupe, update, log, COMMIT
    end
    S-->>C: done
    C-->>Admin: redirect + notification
```

> Each batch is its own transaction: a failure in batch 3 leaves batches 1–2 applied (BR-22), and duplicates are only caught within a batch (BR-15).

---

## 5. Debugging

```sql
-- Every row the last import logged, in file order; StatusId 1 = Success, 2 = Failed, 3 = Warning
SELECT Sku, Price, Stock, StatusId, Message FROM PriceImportLog ORDER BY Id;

-- Rows left in staging; 0 between imports, anything else means a batch died mid-run
SELECT COUNT(*) FROM PriceImportStaging;

-- Configured tax-rate mappings; a rate missing here is why a row warned
SELECT Rate, TaxCategoryId FROM TaxRateMapping ORDER BY Rate;
```

The exception from a failed batch is in the application log; the results log holds 500 × the completed batches.

---

## 6. Changing it safely

- **Change the procedure through a new migration** that calls `PriceImportProcedure.Apply()`. Hand-edits in the database are overwritten on the next deploy, and the stale `.sql` script (§2) is not the thing to edit.
- **Bump the application version**; migrations only run on a version change.
- **Negative handling lives in two places**: the warning in `SVC:AddNegativeValueWarning` and the clamp in `SP:CASE WHEN s.Price < 0`. Change one without the other and you get a warning with no clamp, or the reverse.
- **Tests:** none for the procedure. Highest-value cases: blank vs `0` vs negative per column, a tax rate with no mapping, Manual visibility, a duplicate SKU within and across batches.
- **Test with more than 500 rows**: smaller files never cross a batch boundary.
- **Variants:** the Outlet site holds its own copy of the service and procedure; an edit here doesn't reach it.

---

## 7. Known issues

| Issue | Effect | Where | Ticket |
|---|---|---|---|
| A negative Tax Rate matches neither tax branch | The product's tax settings stay unchanged with no warning, so the admin never learns the value was ignored | `SP:s.TaxRate IS NULL OR s.TaxRate = 0` | PRJ-402 |
| A SKU longer than 400 characters fails the staging insert *(by code inspection)* | The whole import stops; earlier batches stay applied | `SVC:BulkInsertStagingAsync` | — |

---

## 8. Reference

### Endpoints

| Action | Verb | Route | Input | Permission | Returns |
|---|---|---|---|---|---|
| `Index` | GET | `/Admin/PriceImport/Index` | — | Manage Products | View (log grid + upload form) |
| `Import` | POST | `/Admin/PriceImport/Import` | file, `UpdatePrice` | Manage Products | Redirect → `Index` + notification |
| `ExportLog` | POST | `/Admin/PriceImport/ExportLog` | — | Manage Products | `.csv` of the results log |

### Schema notes

`PriceImportLog` is the results log (the business's "Upload Report"):

- **`Id`** — ascending order is file order.
- **`Price`, `Stock`** — the product's values **after** the import, not the values in the file.
- **`StatusId`** — 1 Success, 2 Failed, 3 Warning.

### Migrations

| Date | Migration | Purpose |
|---|---|---|
| 2025-03-02 | `CreatePriceImportTables` | Staging and log tables |
| 2026-06-14 | `AddTaxRateMapping` | Mapping table; procedure recreated with the tax block |
| 2026-11-18 | `PriceImportNegativeValues` | Procedure recreated with the negative clamp |

### Hook points

| Hook | Where |
|---|---|
| `IPriceImportService` registration | `REG:IPriceImportService` |
| Admin menu item under Catalog | `MENU:Bulk Price Import` |

### Variant comparison

| Concern | Main site | Outlet site |
|---|---|---|
| File columns | SKU, Price, Stock, Tax Rate | SKU, Price, Stock — no tax block (`OSVC:ExpectedColumns`, BR-25) |
| Zero stock | Product hidden | Product stays visible (`OSP:SET p.Published = 1`, BR-26) |

---

## 9. Milestones

Full history: `git log` on the files in §2.

| Date | What changed | Ticket |
|---|---|---|
| 2025-03-02 | Feature built: CSV upload, price and stock update, results log | PRJ-112 |
| 2025-04-10 | Show/hide by stock, with the Manual visibility exemption | PRJ-140 |
| 2026-06-14 | Tax Rate column and tax-category mapping | PRJ-301 |
| 2026-11-18 | Negative Price and Stock saved as `0` with a warning (BR-09, BR-24) | PRJ-377 |
