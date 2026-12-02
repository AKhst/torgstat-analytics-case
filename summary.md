# Project Status and Handoff

## Current scope

This is an English-language portfolio case and practice repository for a
synthetic B2B SaaS warehouse and Power BI report. The portfolio review started
from `3d65f059` on `fix/pbi-core-metrics`. The earlier
[QA-103 checkpoint](docs/evidence/QA-103_core_metrics_certification.md) records
August trace and reconciliation examples.

## Verified on 2026-11-29

- Installed the requirements in a clean Python 3.12 environment. The rebuild
  used PostgreSQL 15.18, dbt Core 1.10.9 and dbt-postgres 1.10.0.
- Ran `./scripts/run_local_pipeline.sh --skip-fx` against an isolated PostgreSQL
  instance. The health check, generator, raw import, all nine source
  freshness checks, dbt build (`PASS=440 WARN=0 ERROR=0 SKIP=0`),
  independent SQL audit and structural PBIP validator passed.
- The reused FX file held 1,467 rates. Its SHA-256 was
  `cf2028415e98d0a03aa3594ad8c2fdadebb34733d51ecc0886052b83f6f78aed`.
  Source freshness here measures when the raw batch was loaded. Provider
  download and FX publication freshness were outside this run.
- All nine Python tests passed. A local test of the agent's read-only
  PostgreSQL tool matched SQL for Pro in March 2024 (21 invoices and
  1,809.64 USD). A live Gemini request remains unverified.
- The Power BI files contain three pages, a cancelled-subscriptions card on
  Executive Overview and an invoice ID slicer on QA Revenue Trace. The
  mismatch line chart had a visual-level flag filter. At this checkpoint the
  invoice detail table did not have its own mismatch-only filter.

The isolated pipeline used raw batch `255774ee-5a1b-4d3c-a1ea-24a95549f547`,
loaded at `2026-11-29 07:47:31 UTC`. This batch documents the rebuild.
Recalculate these controls against the batch Power BI actually imports.

| SQL control | Result |
| --- | ---: |
| Invoices | 935 |
| Eligible invoices with a USD amount | 835 |
| Eligible paid invoice net USD | 136,280.411590 |
| Cancelled subscriptions | 36 |
| Eligible invoice `10001`, net USD | 97.716680 |
| Mismatch invoice `10062`, gross minus net and tax, USD | 5.00 |

## Report redesign on 2026-12-02

The [report blueprint](report/power_bi/report_blueprint.md) describes the
updated PBIR pages. The billing overview now includes ranked breakdowns and a
separate subscription snapshot. The quality monitor has a mismatch-only
detail table and a month-to-detail interaction. The trace separates original
amounts from eligibility and conversion. The data pipeline, semantic model
and KPI formulas are unchanged.

## Next Step

1. Start with the [invoice trace exercise](docs/training_program.md#first-exercise-explain-an-excluded-invoice).
   Write your own SQL for `10001` and `10062` and compare your predictions
   with the converted mart.
2. On Windows, close Power BI before pulling the chosen revision. Follow the
   [daily runbook](docs/daily_runbook.md#open-the-report-on-windows) to connect
   to the warehouse using the read-only role and refresh.
3. Compare DAX and visuals with independent SQL for that batch. Check the
   no-filter total and the invoice month, plan and workspace slices. Confirm
   the subscription snapshot, mismatch detail interaction and both invoice
   trace examples. Record results and portfolio screenshots using the
   [validation runbook](docs/validation_runbook.md#sql-to-power-bi-comparison).
   Windows Desktop acceptance is pending.

## Open decisions

The current `Net Revenue USD` measure uses eligible paid invoices and issue
date. Billed, open, collected and recognised amounts need distinct
definitions and implementation. The current `Active Paid Workspaces` measure
uses active subscription status without a paid-plan or historical as-of
condition. Invoice-currency fallback and the authoritative FX date require
approval. See the [business rules](docs/business_rules.md#open-decisions).
