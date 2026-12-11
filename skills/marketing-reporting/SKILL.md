---
name: marketing-reporting
description: Produce or review client, internal and Google Ads acquisition reports from GA4, Google Ads, Search Console and customer feedback. Use for monthly results, campaign phase comparisons, conversion audits and matching report PDFs.
---

# Marketing reporting

Use the customer's reporting directory, language, currency and established format.
Write in French when no reporting language is specified.
Read the site's instructions, `docs/customer-notes.md` and previous reports when available.
Use the [context worksheet](references/context-worksheet.md) if the engagement lacks
reporting inputs. Record new feedback once, in the customer's own dated records.

## Establish what the figures cover

1. Identify the business question, inclusive dates, reporting timezone, extraction date
   and any changes to tracking or campaign delivery. If the engagement spans several phases,
   compare disjoint periods. Separate work performed after the cutoff from period results.
2. Use authorized CSVs or existing read-only API snapshots. Collect available GA4 acquisition,
   pages, devices, locations and events, Ads costs, goals, search terms, networks, geography
   and assets, plus Search Console queries and pages where available. Record missing sources
   and proceed with the questions the available evidence can answer.
3. Build one reconciliation table or use the site's existing data record. For each reported
   metric keep its source, period, filters, unit, denominator and relevant conversion definition.
   Parse localized decimals and delimiters. Separate total rows from details. Recompute ratios
   from totals before rounding. Use GA4's reported session key-event rate when available.
   Note gaps such as suppressed terms, consent, sampling or mismatched attribution windows.

## Interpret the evidence

- Label page visits, contact-link clicks, completed calls, qualified enquiries and signed jobs
  separately. Check what the campaign actually counts and optimizes. Customer feedback can
  confirm a job while leaving its acquisition source unknown. Report cost per acquired customer
  only with attributable customers for the same spend and period. Profitability also needs
  reliable financial inputs.
- Use comparable periods and measurement definitions. A GA4 city locates a visitor. Use job
  records for service addresses. Combine postal-code and city rows only when the source shows
  their populations are disjoint. Distinguish paid delivery, organic search and Maps.
- Show material alternative explanations, small counts and missing evidence beside the affected
  finding. Revisit earlier hypotheses and retain their dated evidence. A tracking change,
  approval, test call or campaign launch each needs its own date and source.

## Deliver the views

Follow the requested scope. A full acquisition review produces three editable Markdown files
from the same reconciled data. Use the site's names when established.

| File | Reader and decision |
| --- | --- |
| `01-client.md` | Give the client a one-page summary of the objective, spend, observed contacts, confirmed outcomes, uncertainty and next action. Use plain language and one metric per row. |
| `02-interne.md` | Explain acquisition, site behaviour and changes over time. Track hypotheses, supporting and conflicting evidence, missing checks and priorities. Link the dated source data. |
| `03-google-ads.md` | Report delivery, spend, actual conversion actions, search terms and location or asset findings where available. Carry open tasks forward with stable IDs, owner, status and evidence needed to close them. Label proposed changes and observed settings. |

Follow each substantial table with one sentence explaining what it means for this reader.
The [French examples](references/report-examples.md) illustrate the three views. Keep the
site's dated implementation journal when one already exists. Reporting covers analysis and
recommendations. Changes to ad accounts, budgets and external delivery require separate scope.

Before delivery, reconcile every figure across the views and underlying sources.
Verify dates, attribution, recommendations and previous action statuses. Save editable
files in the customer's repository. For requested PDFs, follow the
[local rendering and verification guide](references/pdf.md).
