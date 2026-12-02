# Torgstat SaaS Analytics Case

Torgstat is a portfolio project for a fictional B2B SaaS company. It gives a
billing team a way to compare paid invoice amounts across plans and customer
segments, see which records were excluded, and trace a discrepancy back to the
source extract. All customer and billing records are synthetic.

```text
Generated CSVs → PostgreSQL raw → dbt staging and marts → Power BI
                      ↓                    ↓                  ↓
                 Batch lineage      SQL reconciliation   Report source in Git
```

- **PostgreSQL and Python:** validate CSV headers, load a complete batch and
  record the source file and row number.
- **dbt:** type fields, test keys and relationships, and build dimensions,
  invoice facts, a billing mart and a shared country-code lookup.
- **Power BI:** billing KPIs, monthly trends and plan and country rankings,
  a monitor for data defects, and a trace that explains why an invoice
  contributes to the total or is excluded. See the
  [report blueprint](report/power_bi/report_blueprint.md). PBIP, TMDL and PBIR
  are tracked in Git.

![Billing overview design preview with KPIs, a monthly trend, and rankings by plan and registration country](report/power_bi/preview/billing_overview.png)

*Static layout preview using the reference synthetic batch. This is not a
Power BI Desktop screenshot.*

## A three-minute walkthrough

1. Start with the [business case](docs/business_case.md) and the main metric,
   `Net Revenue USD`. It totals eligible paid invoice net amounts converted to
   USD and groups them by invoice issue date.
2. Follow invoice `10062` in the [QA-103 evidence](docs/evidence/QA-103_core_metrics_certification.md#amount-mismatch-invoice-10062).
   Its gross total exceeds net plus tax by 5.00 USD. The pipeline retains the
   invoice, flags the discrepancy and leaves its analytics amount empty.
3. Open the PBIP in Power BI Desktop with the warehouse running. Filter the
   billing overview by plan or country, then use Data Quality Monitor to find
   a mismatch and QA Revenue Trace to compare `10062` with `10001`. Use the
   [validation runbook](docs/validation_runbook.md) to compare the report with SQL.

The deterministic source covers 200 workspaces, 2,500 users, 180 subscriptions
and 935 invoices. The [dataset guide](data/README.md) defines the grain (what a row
represents) and the controlled defects. Historical FX rates are loaded separately.

## Run locally

Use Python 3.12, Docker with Compose, Bash and `nc` on the warehouse host.
A full first run also needs network access for the historical FX download.
Power BI Desktop runs on Windows.

From the repository root:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Set local PostgreSQL passwords in `.env` before the first launch. Keep
`MARTS_SCHEMA=marts` for the supplied Power BI model and keep credentials out of
Git. Then run:

```bash
./scripts/run_local_pipeline.sh
.venv/bin/python -m unittest discover -s tests
```

The pipeline starts PostgreSQL, generates the extracts, fetches FX rates, replaces
the local raw tables, builds and tests dbt, runs an independent SQL audit and
checks the PBIP structure. Use `./scripts/run_local_pipeline.sh --skip-fx` when
you have a known `data/fx_rates.csv` from a previous run. The raw layer represents
the current batch. See the [daily runbook](docs/daily_runbook.md) for connection
issues and rebuilding only dbt.

For the report, open [TorgstatAnalytics.pbip](report/power_bi/TorgstatAnalytics.pbip)
in Windows, set `Server` and `Database` for your PostgreSQL instance, use the
read-only credentials and refresh. The [Power BI guide](report/power_bi/README.md)
covers the Mac/Windows split and the model's date relationships.

## What to review

| If you want to see | Start here |
| --- | --- |
| Business rules and metric choices | [Business rules](docs/business_rules.md) and [data contract](docs/data_contract.md) |
| SQL models and data quality checks | [dbt models](torgstat_dbt/models/) and [SQL reconciliation](scripts/validate_end_to_end.sql) |
| Report code and filter behaviour | [Power BI semantic model](report/power_bi/semantic_model.md) |
| Latest checks and remaining acceptance work | [Current handoff](summary.md) |
| Exercises to repeat independently | [Training programme](docs/training_program.md) |

The model uses invoice issue date for its primary measure. Cash collection and
recognised revenue require different date and population rules. The existing
`Active Paid Workspaces` measure uses active subscription status. Its paid
population and historical as-of definition are still open decisions, as are
invoice currency fallback and the authoritative FX date. See the
[decision log](docs/business_rules.md#open-decisions).

## Optional chat-to-data prototype

Install `requirements-agent.txt` in the same virtual environment, set a local
`GEMINI_API_KEY` and choose a `GEMINI_MODEL` available to your API project.
After building the warehouse, try:

```bash
.venv/bin/python scripts/gemini_data_agent.py \
  "What was the eligible net invoice amount for Pro in March 2024?"
```

The Python process reads the marts using `READONLY_USER` and exposes a fixed
plan-and-period tool. It sends the question and tool results to Gemini, while
the invoice rows and database credentials stay in the local process. Use
synthetic inputs when calling the external API. The prototype is optional for
reviewing or running the warehouse and report.

The optional CSV debugging mode returns subtotals per source currency and
skips the mart's eligibility and FX steps.
