# Power BI Report Blueprint

The report follows a billing review from the headline number to the records
behind it. A common layout, typography and color palette tie the pages together.
Teal identifies the main billing series and USD coverage; amber highlights
known defects.

## Executive Overview

Start here to answer how much eligible paid invoice net amount was issued,
how it changes by issue month, and which billing plans and registration
countries contribute to the total.

- The four cards show eligible paid net in USD, eligible paid invoices, the
  share of all invoices marked paid, and the share of eligible invoices with
  USD coverage. The denominators differ.
- Issue date, plan, registration country and segment filter the billing
  cards, monthly trend and ranked bar charts. Country is the workspace's
  registration country, not user geography.
- The subscription cards show current status, not status as of the selected
  invoice date. Workspace country and segment apply; invoice date and plan
  do not. Total also includes statuses not shown as separate cards.

The model's `Net Revenue USD` is an issue-date billing metric, not cash
collections or recognised revenue.

## Data Quality Monitor

Use the quality counts to choose an investigation. Compare workspaces by
country or segment. An individual record can have more than one defect.

- Select a month on the mismatch trend to narrow the mismatch table. Compare
  net, tax, gross and the difference within each invoice's original currency.
- The three other exception lists isolate missing invoice currencies, invalid
  user timestamps and missing user countries. They do not change with a
  month selection on the mismatch chart.
- Use the invoice or user ID to locate the source record. This page does not
  assign remediation owners or track resolution.

## QA Revenue Trace

Choose an invoice to compare its recorded amounts with its eligibility and
USD conversion. With the reference synthetic batch, compare eligible invoice
`10001` to invoice `10062`, whose USD analytics amount is blank because its
original amounts do not reconcile. Find the SQL controls in the
[validation runbook](../../docs/validation_runbook.md#trace-two-invoices).

## Possible Extensions

Revenue and Plans, Acquisition and Usage, workspace drill-through, and a
dedicated data quality issue mart are not implemented. Review their questions,
grain and metric definitions before building them. See the
[business rules](../../docs/business_rules.md#open-decisions) for decisions
that still need approval.
