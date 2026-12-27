# HarvestIQ – Design Document

**Dry Chilli Trading Analytics for Sri Lakshmi Chilli Traders, Guntur**

**Version:** 0.2 – Revised draft for client re-review  
**Prepared date:** 27 December 2026  
**Status:** Revised; pending client approval

## HarvestIQ – Design Document

# Dry Chilli Trading Analytics for Sri Lakshmi Chilli Traders, Guntur

| Document field | Details |
| --- | --- |
| Project code | HarvestIQ |
| Release | 1.0 |
| Client | Sri Lakshmi Chilli Traders, Guntur |
| Prepared by | Project team, Data Science & Analytics |
| Document version | 0.2 – Revised draft for client re-review |
| Prepared date | 27 December 2026 |
| Status | Revised; pending client approval |

Purpose: This document describes the proposed technical approach for delivering the requirements in the Business Requirements Document (BRD), version 1.0. It is a design proposal, not a record of completed implementation. Any unresolved business rule must be confirmed with the client before it is finalised.

# 1. Purpose and objectives

HarvestIQ will create a reliable, reproducible analytics pipeline and a Streamlit dashboard for the client's dry chilli trading business.

The design aims to:

1. Consolidate and validate the twelve monthly ledger exports from December 2025 to November 2026.
1. Compare each purchase with the relevant Guntur APMC market price for the same date, variety and grade.
1. calculate sales gross margin and payment/receipt durations where the required dates are available.
1. Calculate cold-storage holding costs and results for each lot.
1. Compare the result of holding stock with the specified immediate-sale alternative.
1. Present the results through a mobile-friendly dashboard and a findings report.
1. Protect farmer and buyer personal information and make the pipeline reproducible.
Release 1.0 is historical analysis. Price and arrivals forecasting is outside this release.

# 2. Scope

## 2.1 Included

- Loading and checking all twelve monthly ledger files.
- Obtaining daily Guntur dry chilli prices and arrivals from Agmarknet / the Open Government Data platform.
- Recording public-data source details, download date and missing dates.
- Cleaning, standardising and validating data.
- Creating documented analytical tables.
- Calculating the measures specified in the BRD.
- Cold-storage lot analysis.
- Streamlit dashboard, findings report and data quality note.
- Automated checks and a reproducible build process.
## 2.2 Excluded

- Export documentation.
- Actual cold-storage rent invoices; the BRD's standard rent rule will be used.
- Price or arrivals forecasting, which is planned for Release 2.0.
# 3. Proposed technology

| Technology | Proposed use |
| --- | --- |
| Python 3.11 or later | Pipeline, transformations and calculations |
| Polars or pandas | Reading, cleaning and transforming tabular data |
| DuckDB | SQL querying and analytical data processing |
| Parquet | Storage of cleaned and intermediate datasets |
| Pandera or Great Expectations | Data validation |
| Streamlit | Interactive dashboard |
| Docker | Consistent runtime environment |
| GitHub and GitHub Actions | Version control, reviewed changes and automated tests |

The team will use one repository. Raw client files and personal data will not be committed to version control.

# 4. Data flow

1. Input files: Twelve monthly client ledger exports (December 2025–November 2026) and daily Guntur dry chilli market price/arrivals data from Agmarknet.
1. Cleaning steps: Preserve raw inputs; standardise dates, transaction types, variety, grade, units, rates and stalk labels; identify duplicates/test rows; validate records and document every correction or exclusion.
1. Output tables: Clean purchase, sales, cold-storage lot, farmer-code, buyer-code, variety, calendar and daily public-market-price tables, stored in Parquet and queried through DuckDB.
## 4.1 Pipeline stages

| Stage | Activity | Output / evidence |
| --- | --- | --- |
| 1. Ingestion | Read the twelve monthly exports without editing the originals | Raw-file inventory and source row counts |
| 2. Profiling | Inspect columns, data types, nulls, date formats, categories and unusual values | Data profiling and issue log |
| 3. Standardisation | Apply approved mappings and unit/rate conversions in code | Standardised transaction records |
| 4. Validation | Run schema, range, consistency and reconciliation checks | Validation results and rejected/quarantined-row log |
| 5. Public data | Download market prices and arrivals; record source, download date and gaps | Public-market-price dataset and source log |
| 6. Modelling | Create analytical tables and relationships | Parquet tables queried through DuckDB |
| 7. Measures | Calculate purchase comparisons, margins, payment durations and storage results | Reusable SQL/Python measures |
| 8. Presentation | Build dashboard and prepare findings/data-quality reports | Streamlit dashboard and reports |

Raw files will remain unchanged. Corrections will be implemented as documented code rules, not manual edits to source files.

# 5. Data sources and preparation

## 5.1 Client ledger files

The BRD identifies twelve monthly files containing 4,350 rows in total. The observed fields include:

TXN_NO, TXN_DATE, TYPE, PARTY_NAME, MOBILE, VARIETY, GRADE, QTY, UNIT, RATE, COLD_STORAGE and STALK.

The team will confirm the actual file schemas before implementation because the BRD's initial field list may not show every available field.

## 5.2 Public market data

Daily Guntur APMC dry chilli modal price and arrivals will be obtained from Agmarknet or the Open Government Data platform for the relevant period.

For each download, record:

- Source portal and dataset/report name.
- Market, commodity and variety filters used.
- Date range and download date.
- Original unit and fields received.
- Missing dates and any unavailable market/variety records.
Public data will not be manually edited. Missing market dates will be reported, not silently filled.

## 5.3 Standardisation rules

| Field | Proposed treatment |
| --- | --- |
| Transaction date | Parse supported source formats into one date type; quarantine unparseable dates |
| Transaction type | Map approved purchase synonyms (for example, Purchase, Kharidu, PUR) to Purchase; map approved sale synonyms (for example, Sale, Ammakam) to Sale |
| Variety | Apply the approved variety mapping and retain the raw label. For variety code 341, use Guntur Byadgi market data when Guntur publishes a Byadgi quote; when no Guntur Byadgi quote is published for the relevant date, classify it under Other. Record the selected mapping and source-date coverage. |
| Grade | Preserve the raw grade. Override the source grade and classify any record identified as 'white patch' chilli as Tallu. For market comparison, Tallu always uses the Guntur minimum price. Other source-grade mappings to Best/Medium/Tallu remain subject to client confirmation. |
| Quantity | Convert all quantities to quintals; 1 quintal = 100 kg; 1 bag = 40 kg |
| Rate | If rate is below ₹1,000, treat it as per kg; otherwise treat it as per quintal, as specified in BRD Rule 2 |
| Stalk | Standardise approved labels to With stalk or Stemless; retain unknown values for review |
| Cold storage | Preserve storage name and lot code separately where available; do not invent a lot code |
| Party details | Replace farmer/buyer identities in analytical outputs with codes; keep names and mobile numbers out of dashboard, reports, logs and repository |

Rate conversion: a rate recorded per kg is multiplied by 100 to obtain a rate per quintal. A rate already per quintal is unchanged.

Quantity conversion:

- Bag quantity × 40 kg = kilograms.
- Kilograms ÷ 100 = quintals.
- Kilograms ÷ 100 = quintals.
- Quintal quantity remains unchanged.
Every source row will receive a traceable processing status: loaded, loaded with a documented correction, or set aside with a reason. The monthly counts must reconcile to the source files.

# 6. Proposed analytical data model

The following tables are proposed to meet BRD requirement R9. Exact column names and data types will be confirmed after inspecting the source files.

| Table | Main contents | Purpose |
| --- | --- | --- |
| fact_purchases | Transaction ID, date key, farmer code, variety key, grade, quantity in quintals, rate per quintal, buying value, stalk type, storage/lot reference | Purchase analysis |
| fact_sales | Transaction ID, date key, buyer code, variety key, grade where available, quantity in quintals, sale rate per quintal, sale value, lot reference where available | Sales and gross-margin analysis |
| fact_cold_storage_lots | Lot ID/reference, variety key, purchase reference, quantity, buying value, storage start/end or holding duration where available, sale reference, holding costs and result | Lot-level holding analysis |
| dim_farmers | Farmer code only in analytical outputs | Farmer-level grouping without exposing identity |
| dim_buyers | Buyer code only in analytical outputs | Buyer-level grouping without exposing identity |
| dim_varieties | Standard variety key, approved name and mapping from source labels | Consistent variety analysis |
| dim_calendar | Date key, date, day, week, month, year | Time-based analysis |
| fact_market_prices | Market, date, commodity/variety, minimum, modal and maximum price, arrivals, source reference | Same-day market comparison |

## 6.1 Relationships

- Purchases and sales link to the calendar and variety tables.
- Purchases link to farmer codes; sales link to buyer codes.
- Cold-storage lots link to the relevant purchase and, where identifiable, sale transactions.
- Purchase comparisons link to public market prices by date, market and approved variety mapping.
Farmer names and phone numbers will remain only in the protected raw source area and will not be copied into analytical outputs.

# 7. Business measures and calculation approach

Each measure will be defined once and implemented in one reusable location, as required by R10.

## 7.1 Purchase price against market price (R12)

First convert the transaction rate to rupees per quintal.

Select the market reference according to the BRD:

- Best grade → Guntur maximum price.
- Medium grade → Guntur modal price.
- Tallu grade → Guntur minimum price.
- Stemless chilli → compare against the applicable market price increased by 8%.
Variety code 341: use Guntur Byadgi when a Guntur Byadgi quote is published for the relevant date; if no such quote is published, use the Guntur 'Other' category. Store the selected category and market-data availability as auditable fields.

White-patch override: classify white-patch chilli as Tallu regardless of the grade recorded in the source grade column. Tallu is always compared with the Guntur minimum price.

Proposed calculation:

Price difference = Purchase price per quintal − Applicable adjusted market price

The dashboard/report will show the purchase price, reference market price and difference. A negative difference means the purchase price was below the selected reference price.

The white-patch override and Tallu-to-minimum-price rule above are treated as client-confirmed rules. Mappings for other source grades (A, Super, Fancy, Seconds and Avg) to Best/Medium/Tallu still require confirmation before those records are finalised.

## 7.2 Sales gross margin (R13)

As defined in the BRD:

Gross margin per quintal = Sale price per quintal − Average buying price per quintal for the same variety in that month

The overall gross margin value will be calculated using the corresponding sold quantity, once the aggregation method is agreed and documented. This measure is not net profit and does not automatically include storage, rent, interest or other overheads.

The team will confirm whether “average buying price” means a simple or quantity-weighted average before implementation.

## 7.3 Payment and receipt durations (R14)

- Purchase-to-payment days = payment date − purchase date.
- Sale-to-receipt days = receipt date − sale date.
The team will first verify that payment and receipt dates exist in the supplied files or an approved source. If a required date is unavailable, the measure will be reported as unavailable rather than inferred.

## 7.4 Volume analysis (R15)

Aggregate purchase/sales volume in quintals by:

- Standard variety.
- Week.
- Village, if a reliable village field is available.
This is a Should-have requirement.

## 7.5 Cold-storage lot result (R16)

For each lot, report:

- Buying value.
- Holding duration.
- Rent.
- Weight-loss quantity/value.
- Interest cost.
- Sale value.
- Final holding result.
The BRD's agreed cost rules are:

- Rent: ₹180 per bag per season, up to 9 months.
- Weight loss: 1% per month.
- Interest: 12% per year on buying value.
Proposed result structure:

Holding result = Sale value − Buying value − Rent − Weight-loss cost − Interest cost

Lot-level net holding result = gross sale value before any estimated shrinkage − buying value − rent − weight-loss value − interest cost. The comparison must show all components separately; lots must not be ranked on sale price alone.

Rent: rent cost = eligible bags × ₹180 per bag per season. Apply the BRD's maximum nine-month season basis. Do not multiply ₹180 by each month. If a holding period crosses the nine-month limit or enters another season, flag the case for the client-approved rent treatment rather than silently adding a charge.

Weight loss: estimated lost quantity = original lot quantity × 1% × holding months. Use a simple (non-compounded) monthly loss basis for this design. Weight-loss value = estimated lost quantity × the applicable sale/valuation price per quintal. For partial months, prorate the 1% monthly rate by the fraction of the month held and record the day-count convention used.

Interest: interest cost = buying value × 12% × (holding days ÷ 365), using simple interest for the actual holding period.

Net value for comparing two lots: calculate each lot's net holding result and divide by its original quantity to obtain net result per original quintal. Compare both total net result and net result per original quintal on the same valuation basis. Show rent, weight-loss quantity/value and interest beside each lot so the reason for the difference is visible.

Avoid double-counting shrinkage: where the recorded sale quantity/value already reflects the reduced quantity after weight loss, use that actual sale value and do not deduct the estimated weight-loss value again. Where the source records gross value before shrinkage, deduct the calculated weight-loss value once. For unsold lots, use the latest applicable yard price as the valuation price and label the result as an estimate.

These day-count and partial-month conventions are explicit calculation assumptions for review. Any client clarification will be recorded in the decision log and applied consistently to all lots.

## 7.6 Holding versus immediate sale (R17)

For each eligible lot, compare:

- The result from the actual later sale after the specified holding costs.
- The alternative value/result from selling on the purchase date at the applicable yard price.
Compare the actual holding outcome with the immediate-sale alternative using the same original lot quantity and a common valuation basis. The holding outcome must include rent, weight-loss value and interest; the immediate-sale alternative must show the applicable purchase-date yard price and any costs explicitly applicable to that alternative. Report net value and net value per original quintal, not price alone. Clearly label assumptions and avoid double-counting weight loss.

## 7.7 Unsold stock valuation (R18)

For lots still in storage, show an estimated value using the latest available applicable yard price. Display the valuation date and identify the result as an estimate, not a completed sale. This is a Should-have requirement.

# 8. Data quality checks and reconciliation

Validation will run on every pipeline execution. A failed mandatory check will stop the run with a clear message, as required by R3.

| Check | Validation approach | Handling |
| --- | --- | --- |
| Source inventory | Confirm all 12 expected monthly files are present | Stop if a required file is missing |
| Row reconciliation | Account for every source row by processing status | Investigate any count mismatch |
| Required fields | Check required transaction identifiers, dates, types, quantities and rates | Quarantine or fail according to agreed rule |
| Date validity | Parse dates and check valid values/range | Quarantine unparseable dates |
| Transaction type | Check against approved purchase/sale mapping | Flag unknown values for review |
| Quantity/unit | Check positive quantity and approved units (Bag, Kg, Qtl) | Flag invalid or unknown units |
| Rate | Apply BRD threshold rule and check converted rate | Flag implausible or invalid values for review |
| Variety/grade/stalk | Check approved mappings, variety 341 Byadgi/Other availability rule, white-patch-to-Tallu override and Tallu-to-minimum-price rule | Retain raw values, selected mapping and flag unmapped values |
| Duplicates/test rows | Identify exact duplicates and test rows | Set aside and list with reasons |
| Market data | Check source, date, market and missing days | Record gaps; do not silently fill |
| Join coverage | Measure purchases with and without a same-day applicable market-price match | Report unmatched records |
| Lot matching | Check explicit lot references; otherwise apply FIFO using storage name + variety for records without a lot code; reconcile allocated and remaining quantities | Record the no-lot-code assumption in the decision log; flag ambiguous or insufficient-stock matches |
| Privacy | Scan outputs, logs and repository for farmer names/mobile numbers | Block release if personal data is exposed |
| Measure checks | Test calculations using known/manual examples | Fail tests when results differ |

A data quality note will report each issue, the handling rule and the number of affected rows.

# 9. Cold-storage matching approach

1. If a sale contains a lot reference, match it to that lot.
1. If the sale has no lot reference, allocate it to the oldest available stock of the same variety, following the BRD's FIFO rule.
1. Keep a record of allocated quantities and remaining lot balances.
1. Flag sales that cannot be matched to available stock or where the lot identity is ambiguous.
No-lot-code assumption (client instruction): where a transaction has a storage name but no lot code, match it using the combination of storage name and variety to the oldest available stock first (FIFO). Record this as an explicit assumption in the decision log, including the source row, storage name, variety, selected lot, quantity allocated and remaining balance. If more than one candidate remains ambiguous or stock is insufficient, flag it for review; do not force a match.

# 10. Dashboard and reporting design

The Streamlit dashboard will be designed for ordinary laptop and mobile-screen use. It must meet the BRD expectation of opening in under five seconds on an ordinary laptop; performance will be measured and optimised during testing.

Proposed dashboard sections:

1. Business overview: key purchase, sales and gross-margin measures.
1. Purchase vs market: purchase price and applicable Guntur reference price by date, variety and grade.
1. Cold-storage analysis: lot-level and variety-level costs, sale values and holding results.
1. Monthly margin: gross margin by month.
1. Data quality: row counts, exclusions, unmatched market records and key data issues.
The dashboard will not display farmer names or phone numbers.

## 10.1 Reports

- Findings report: maximum six pages; each finding will reference the table/measure supporting it.
- Data quality note: all identified issues, handling decisions and affected row counts.
- Release note: delivered features, known limitations and execution instructions.
# 11. Reproducibility, security and development practice

- Raw input files will remain unchanged and outside version control.
- Corrections will be implemented as documented code rules.
- A single documented command will rebuild the outputs from the original files and downloaded public data.
- The pipeline will be run twice on a clean environment to check that it produces the same tables and reconciled row counts.
- Changes will be made through reviewed pull requests in the team's repository.
- Each team member will commit using their own account.
- Automated tests will run on pull requests, including tests for validation rules and measures.
- A decision log will record client clarifications and design decisions.
- Farmer names and mobile numbers must not appear in dashboard, report, logs, screenshots or repository.
# 12. Testing and acceptance approach

The team will test the solution against the BRD acceptance conditions:

1. Monthly source row counts reconcile, with a reason for every row set aside.
1. Every rate is converted using the specified threshold rule.
1. At least one cold-storage lot calculation matches an independently prepared manual calculation.
1. Holding results by variety use the agreed Rule 5 costs.
1. Two runs on a clean machine produce the same tables and reconciled row counts.
1. No farmer name or phone number appears outside the raw files.
1. The client's UAT and walkthrough scenarios pass.
The team will also test invalid inputs, missing market dates, unmapped categories, duplicate records, unmatched lots and dashboard behaviour on mobile and laptop screens.

# 13. Dependencies and open decisions

The following points must be resolved with the client before the affected calculations are treated as final.

| Open decision / dependency | Owner named in BRD | Required before |
| --- | --- | --- |
| Whether Tallu sold to masala companies is compared with market prices | Senior partner | Day 7 |
| Mapping of source grades such as A, Super, Fancy, Seconds and Avg to Best/Medium/Tallu | Client confirmation required | Purchase comparison |
| Client confirmation of stated partial-month/day-count assumptions and treatment beyond 9 months | Client confirmation required | Final lot-cost calculation |
| Simple or quantity-weighted average buying price for R13 | Client confirmation required | Gross-margin calculation |
| Availability and meaning of payment/receipt dates | Confirm against supplied files/client | R14 calculation |
| Village field availability and definition | Confirm against supplied files/client | R15 analysis |

Any open decision not resolved by its due date will be included in the team's Friday status note. Client responses will be recorded in the decision log and treated as part of the requirements.

# 14. Delivery milestones

| Milestone | Planned output |
| --- | --- |
| Day 3 | BRD review and consolidated client questions |
| Day 7 | This design document submitted for written client approval |
| Day 10 | First working slice: all twelve files loaded with reconciled counts and one month of public prices joined |
| Day 14 | Clean tables for all twelve months, public data and data quality note |
| Day 20 | Measures and dashboard working on test address |
| Day 24 | User Acceptance Testing |
| Day 27–30 | Client walkthrough |
| Last day of internship month | Release 1.0 and final submission |

Build work beyond the first data slice will remain paused until written client approval of this design is received.

# 15. Approval

| For Sri Lakshmi Chilli Traders | For LogicVeda Technologies |
| --- | --- |
| Name: Sravani Koneru | Name: Rachna Muthukumar |
| Designation: Partner | Designation: Team Lead, Project Team |
| Signature: __________________ | Signature: __________________ |
| Date: __________________ | Date: 26-12-2026 |

Document status: Revised draft for client re-review (version 0.2). This revision incorporates the client's five requested clarifications. Remaining assumptions and open decisions are listed explicitly; no unresolved business rule should be silently assumed.

![Approval image](harvestiq_embedded_image_1.jpg)

---

*Revised from version 0.1 to address the five client review points. Remaining assumptions are identified for review.*