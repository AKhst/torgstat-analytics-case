# Business Case

Torgstat is a fictional subscription analytics product for small and midsize
companies. A customer organisation is a workspace. Its users generate sessions
and product events. A workspace can subscribe to Free, Starter, Pro or
Enterprise, change plans over time, and receive monthly or annual invoices in
EUR, GBP or USD.

The reporting problem is to explain changes in paid invoice amounts while
keeping source quality visible. A missing currency or inconsistent invoice
total can change a headline figure. Billing needs the invoice ID and source
row to investigate, while management needs a comparable definition across
periods and plans.

## Decision map

| Audience | Question | Evidence |
| --- | --- | --- |
| Management | How did eligible paid invoice net amount change by issue month? | Executive Overview and independent SQL totals |
| Revenue Operations | Which plans, currencies and workspace segments explain the change? | Invoice facts linked to plan and workspace dimensions |
| Billing Operations | Which invoices need a source correction? | Quality flags, invoice ID, reconciliation difference and load batch |
| Growth | Which acquisition sources lead to workspace participation or conversion? | Owner first-touch attribution and workspace-level outcomes |
| Customer Success | What changed for one workspace across users, plans and invoices? | Workspace keys, plan periods and invoice history |

The first three audiences are the focus of the current report. Dedicated
growth and workspace drill-through pages are planned. See the
[report blueprint](../report/power_bi/report_blueprint.md).

## KPI framework

| Metric | Population and date | Use and caveats |
| --- | --- | --- |
| Eligible Paid Invoice Net USD | Analytics-eligible paid invoices with USD amounts, by `issued_at` | Current `Net Revenue USD` measure for billing comparisons |
| Payment Success Rate | Paid invoice count divided by all invoices in the issue-date slice | Invoice-level status, including pending invoices in the denominator |
| Active Paid Workspaces | Distinct workspaces with an `active` subscription in the current snapshot | Current proxy. The paid-plan and historical as-of definitions are open |
| FX Coverage Rate | Eligible invoices with a usable USD conversion divided by eligible invoices | Check before comparing USD totals |
| Invoice Amount Mismatch Count | Invoices whose absolute gross-minus-net-minus-tax difference exceeds 0.01 | Route examples to Billing for investigation |

Billed amount, payment receipts, service-period revenue and recurring value
follow separate date and population rules. The [business rules](business_rules.md)
record their delivery status. These synthetic records support comparisons and
controlled defects. Real business targets require an empirical baseline and an
owner.

## Review and remediation

In a weekly billing review, check recent load freshness, FX coverage and
exception counts before comparing totals. In a monthly review, segment by
plan, workspace country and customer segment, and check which records explain
a material difference.

For an invoice issue, record the business ID, source file and row, batch, raw
amounts and calculated difference. For example, invoice `10062` stays visible in
the facts with a 5.00 USD discrepancy and an empty analytics amount. Use the
[QA-103 trace](evidence/QA-103_core_metrics_certification.md#amount-mismatch-invoice-10062)
to reproduce it. A planned issue mart would track the issue code, owner, status
and ticket through source correction and the next load.

## Delivery scope

The project implements synthetic data generation, a local warehouse, dbt
models and tests, three Power BI pages and SQL reconciliation. Windows report
acceptance, automated release gates, a durable remediation queue and managed
warehouse deployment remain future work. Service-period revenue, MRR and ARR
have business rules and still need models and measures.

A portfolio demo can start with a billing chart, trace the excluded invoice to
its CSV row, then show the SQL test and report source diff that make the change
reviewable. Use [summary.md](../summary.md) to distinguish verified checks from
work still pending.
