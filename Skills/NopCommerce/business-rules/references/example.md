<!--
WORKED EXAMPLE — read this before drafting your first Business Rules document.

Fictional feature, fictional codebase; the stack (C#, a SQL Server stored procedure)
is illustrative. Its companion is the example in the developer-guide skill, and the
two use the same keys and anchors.

What to notice:
- The Overview gives a newcomer the whole picture before any rule: purpose, roles,
  the happy path, vocabulary, and which other features it touches.
- Every rule is one checkable behaviour (BR-04, BR-05, BR-06 each cover one narrow
  case). Field validation, when a feature has a form, is the exception: one row
  per field listing all its limits.
- Citations are KEY:Anchor — a method, constant or statement that exists in the
  file — never a line number, so they survive ordinary edits.
- BR-24 sits beside BR-09 because it was added after the document was committed:
  it took the next free number. IDs are never renumbered.
- One variant (the Outlet site) differs: a Variants row in the header,
  O-prefixed keys, and a final Differences section. Baseline rules carry no
  variant wording.
- On-screen labels are in bold, exactly as shown; code names appear only in the
  Source column.
-->

# Business Rules — Bulk Price Import

| | |
|---|---|
| **Feature** | Updates product price, stock and tax rate in bulk from an uploaded CSV file |
| **Where** | Admin → Catalog → Bulk Price Import |
| **Last verified** | 2026-11-20, `shop-app` `4e1c9ab` |
| **Variants** | Describes the **Main site**; the **Outlet site** differs only as listed in the last section. |

---

## Overview

**Purpose.** Buyers receive new prices and stock counts from suppliers as spreadsheets. This feature lets them update thousands of products in one upload instead of editing each product by hand.

**Who uses it**
- **Catalog admins** — upload the file and read the results log.
- **Store managers** — check the results log when a product's price or visibility looks wrong.

**Main journey**
1. The admin exports the supplier's spreadsheet as a CSV with SKU, Price, Stock and Tax Rate columns.
2. On **Bulk Price Import** they choose the file, tick **Update Price** if prices should change, and upload.
3. Each row updates the product with that SKU; products whose stock reaches zero are hidden from the storefront.
4. The results log lists every row with what happened to it.

**Key terms**
- **Results log** — the table of per-row outcomes under the upload form; the business calls it the *Upload Report*.
- **Manual visibility** — a product setting that stops imports from showing or hiding the product.

**Related features**
- **Tax categories** — tax rates map to tax categories configured under Configuration → Tax.
- **Storefront search** — re-indexes the products an import changed.

---

## Source files

Paths from the root of the `shop-app` repository.

| Key | File | Role |
|---|---|---|
| `CTL` | `src/Web/Areas/Admin/Controllers/PriceImportController.cs` | Upload page and actions |
| `SVC` | `src/Services/Catalog/PriceImportService.cs` | File reading, value parsing, batching |
| `SP` | `src/Data/Migrations/PriceImportProcedure.cs` | The stored procedure that applies each batch |
| `DEF` | `src/Services/Catalog/PriceImportDefaults.cs` | Batch size |
| `OSVC` | `outlet/src/Services/Catalog/PriceImportService.cs` | Outlet: file reading and parsing |
| `OSP` | `outlet/src/Data/Migrations/PriceImportProcedure.cs` | Outlet: the stored procedure |

---

## 1. File format and values

| ID | Rule | Source |
|---|---|---|
| BR-01 | The file must have exactly four columns in this order: SKU, Price, Stock, Tax Rate. | `SVC:ExpectedColumns` |
| BR-02 | The first row is a header and is never imported. | `SVC:SkipHeaderRow` |
| BR-03 | A row with no SKU is skipped silently: it changes nothing and doesn't appear in the results log. | `SVC:IsBlankSku` |
| BR-04 | A number in a cell is written to the product. *(Negative numbers are the exception — see BR-09.)* | `SVC:ParseDecimalCell` |
| BR-05 | `0` is a valid number and **is** written: it sets the field to zero. | `SVC:ParseDecimalCell` |
| BR-06 | A blank cell leaves the product's existing value unchanged. *(Holds for Price and Stock, **not** for Tax Rate — see BR-19.)* | `SVC:ParseDecimalCell`, `SP:WHERE s.Price IS NOT NULL` |
| BR-07 | Text that isn't a number is rejected: the product's value is left unchanged and a warning is added to the row in the results log. | `SVC:AddInvalidValueWarning` |
| BR-08 | Numbers are rounded to two decimal places, halves away from zero. | `SVC:MidpointRounding.AwayFromZero` |
| BR-09 | A negative Price or Stock is saved as `0`. | `SP:CASE WHEN s.Price < 0` |
| BR-24 | A negative Price or Stock adds a warning to the row saying a negative value was saved as `0`. | `SVC:AddNegativeValueWarning` |

## 2. Which columns are applied

| ID | Rule | Source |
|---|---|---|
| BR-10 | If **Update Price** isn't ticked, the Price column is ignored entirely. | `SVC:updatePrice` |
| BR-11 | Stock is **always** updated; there is no option to turn it off. | `CTL:updateStock: true` |

## 3. Matching products

| ID | Rule | Source |
|---|---|---|
| BR-12 | A row is matched to a product by exact SKU. Deleted products are never matched. | `SP:p.Deleted = 0` |
| BR-13 | A SKU that matches no product is logged as **"Product not found"**. No product is ever created. | `SP:Product not found` |
| BR-14 | If a SKU appears more than once, the **last** row is applied and the earlier ones are logged as skipped duplicates. | `SP:ROW_NUMBER() OVER` |
| BR-15 | Duplicates are only caught within the same batch of 500 rows, so repeats far apart in a large file are both applied, in file order. | `SP:ROW_NUMBER() OVER`, `DEF:BatchSize` |

## 4. Stock and storefront visibility

| ID | Rule | Source |
|---|---|---|
| BR-16 | A product whose stock is zero after the import is hidden from the storefront. | `SP:SET p.Published = 0` |
| BR-17 | A product whose stock is above zero after the import is shown on the storefront. | `SP:SET p.Published = 1` |
| BR-18 | Products with **Manual visibility** ticked are never shown or hidden by an import; their stock is still updated. | `SP:ManualVisibility = 0` |

## 5. Tax rate

| ID | Rule | Source |
|---|---|---|
| BR-19 | A **blank** Tax Rate is treated exactly like `0`: the product becomes tax-exempt and loses its tax category. This is the one exception to BR-06. | `SP:s.TaxRate IS NULL OR s.TaxRate = 0` |
| BR-20 | A Tax Rate above zero that matches a configured tax-rate mapping assigns that tax category and removes tax exemption. | `SP:JOIN TaxRateMapping` |

## 6. Results log and processing

| ID | Rule | Source |
|---|---|---|
| BR-21 | Starting an import clears the whole results log first. Export the log before uploading again to keep it. | `SVC:ClearLogAsync` |
| BR-22 | Each batch of 500 rows is saved on its own. If a later batch fails, earlier batches stay applied, so a partly completed import is possible. | `SP:BEGIN TRANSACTION`, `SP:ROLLBACK` |

## 7. Access control

| ID | Rule | Source |
|---|---|---|
| BR-23 | Opening the page and running an import both require the Manage Products permission. | `CTL:CheckPermission(StandardPermission.Catalog.PRODUCTS_CREATE_EDIT_DELETE)` |

## 8. Differences on the Outlet site

| ID | Rule | Source |
|---|---|---|
| BR-25 | **Outlet:** the file has three columns (SKU, Price, Stock); there is no Tax Rate column, so an import never changes tax settings. | `OSVC:ExpectedColumns` |
| BR-26 | **Outlet:** an import never hides a product; a product whose stock reaches zero stays on the storefront. | `OSP:SET p.Published = 1` |
