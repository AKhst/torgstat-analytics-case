# Validation Runbook

A report change has three separate checks: the warehouse pipeline, the
structure of the Power BI source files, and the refreshed report in Desktop.
Tie each result to the code and data batch it tested.

## Warehouse and source files

Run the full pipeline when the task requires a fresh synthetic load:

```bash
./scripts/run_local_pipeline.sh
```

Use `--skip-fx` when intentionally reusing a known `data/fx_rates.csv`.
`dbt source freshness` reads the raw load timestamp. Reloading a cached FX file
refreshes that timestamp, so record the file's origin and SHA-256 separately.

For an existing raw batch:

```bash
set -a
source .env
set +a

.venv/bin/python -m dbt.cli.main source freshness \
  --project-dir torgstat_dbt --profiles-dir torgstat_dbt
.venv/bin/python -m dbt.cli.main build \
  --project-dir torgstat_dbt --profiles-dir torgstat_dbt

docker compose exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  -v raw_schema="$RAW_SCHEMA" \
  -v staging_schema="$STAGING_SCHEMA" \
  -v marts_schema="$MARTS_SCHEMA" \
  < scripts/validate_end_to_end.sql

.venv/bin/python -m unittest discover -s tests
.venv/bin/python scripts/validate_power_bi_project.py
```

Expected results include a successful dbt build, `FINAL RESULT: PASS - all
automated SQL checks passed.`, and
`Power BI project structure, visual layout and field references are valid.`
The SQL script returns a non-zero exit code when an obligatory check fails.

| Layer | Check |
| --- | --- |
| Generator and raw | [Seed-42 populations](../data/README.md#dataset-summary), one load batch, continuous source row numbers |
| Raw to staging | Row parity, typed fields, visible quality flags |
| Staging to marts | Key and row parity through joins, one converted row per invoice, continuous date dimension |
| Finance | Eligibility, FX coverage and effective date, independent arithmetic and monthly billing grain |
| PBIP source | Project paths, page and visual IDs, canvas bounds, interaction targets, model fields and measure format declarations |

## SQL-to-Power BI comparison

1. Connect and refresh the PBIP on Windows using the [daily runbook](daily_runbook.md#open-the-report-on-windows).
2. Clear report filters and compare the cards and monthly chart with the
   no-filter and monthly SQL tables in the audit output. Record the tested
   commit, raw batch and refresh time.
3. Repeat separately for invoice month March 2024, plan `2` and workspace
   `WS_0001`. Use the [control queries](evidence/QA-103_core_metrics_certification.md#control-slices)
   against the same batch that Power BI reads. Compare exact values in DAX
   Query View before comparing the formatted cards.
4. Confirm the cancelled subscription measure and its Executive card.
   Inspect the country fields in both dimensions and confirm when invoice
   date, plan or workspace filters should affect each measure.
5. On Data Quality Monitor, verify that each detail table contains only its
   flagged records. Select and clear an issue month on the mismatch trend:
   only the mismatch detail table should narrow and reset.
6. On QA Revenue Trace, select `10001` and `10062` in turn. Both tables
   should show the same selected invoice and agree with the controls below.
7. Check all three pages at normal viewing size. Look for clipped KPI
   labels, date inputs, overlapping chart labels, table headers and
   readable contrast. Capture the refreshed pages for the portfolio.

In DAX Query View, a no-filter comparison can start with:

```dax
EVALUATE
ROW (
    "Invoices", [Invoices],
    "Eligible invoices", [Eligible Invoices],
    "Net USD", [Net Revenue USD],
    "Cancelled subscriptions", [Canceled Subscriptions]
)
```

Compare the current implementation to its intended relationship paths.
Invoice issue date is active. Session, event and monthly billing date paths
need appropriate measures to activate them. Paid workspace labels have
unresolved population and historical-date decisions. See the
[semantic model guide](../report/power_bi/semantic_model.md).

## Trace two invoices

From QA Revenue Trace, look up the business ID in the converted fact, the
invoice fact, staging and raw. Use the raw source file and row number to find
the original CSV record. For example:

```sql
select
    invoice_id,
    workspace_id,
    amount_reconciliation_difference,
    is_analytics_eligible,
    fx_rate_to_usd,
    analytics_net_amount_usd
from marts.fct_invoices_converted
where invoice_id in (10001, 10062)
order by invoice_id;
```

Invoice `10001` is eligible. Invoice `10062` has a 5.00 USD difference and an
empty analytics amount. Confirm that a mismatch-only detail shows `10062`
and excludes `10001`. Use the recorded source row to explain the difference
between an invoice missing from a metric and an invoice missing from the fact.

| Data quality check | Trace fields |
| --- | --- |
| Missing invoice currency | Invoice, workspace, issue date, source row |
| Invoice amount mismatch | Invoice, net, tax, gross, difference, source row |
| Invalid user timestamp | User, workspace, raw timestamp, source row |
| Missing user country | User, workspace, role, source row |
| Missing conversion | Invoice, currency, service start, selected rate date |

## Evidence and diagnosis

Record the commit, runtime versions, load batch ID/timestamp, FX file
provenance, command and outcome for each check. For Desktop, include tested
filters, SQL and DAX values, business IDs and the result of each interaction.
Use the [release checklist](templates/release_checklist.md) for handoff.

| Symptom | First place to inspect |
| --- | --- |
| dbt cannot find the project or connect | Project/profile arguments, exported environment and PostgreSQL port |
| A source is stale | Raw batch timestamp and import status |
| A join changes the row count | Grain, foreign keys and filters |
| Eligible amount differs | Payment status, data quality flags and eligibility predicate |
| USD amount differs | Source currency, FX coverage and the selected rate |
| SQL passes but visuals disagree | Refresh, slicers, relationships and DAX filter context |

When FX coverage is incomplete, USD totals omit rows without a converted
amount while `Average Invoice Net USD` still uses the complete eligible
denominator. Report the coverage with the result and investigate differences
before accepting the measure.
