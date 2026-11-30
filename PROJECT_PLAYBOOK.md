# Torgstat Project Playbook

Use the [README](README.md) for the portfolio walkthrough and the
[current handoff](summary.md) for the active task, evidence and open decisions.

| Where | Work |
| --- | --- |
| Warehouse host (Mac in this setup) | Python, PostgreSQL, dbt, SQL reconciliation and source checks |
| Windows VM | Power BI Desktop refresh, DAX queries, visual interactions and acceptance testing |
| Git | Versioned code, report definitions, requirements and evidence |

## Pick the smallest run for the change

| Situation | Action |
| --- | --- |
| Open an existing report | Check connectivity and refresh in Windows |
| Changed a dbt model or country lookup | Run dbt build against the existing raw batch, then refresh |
| Changed the generator, source contract or importer | Regenerate and load the synthetic warehouse, then validate |
| Need new FX data | Run the pipeline with the FX downloader |
| Changed PBIP files | Run the structural checks and verify the impact in Desktop |

Commands and failure diagnosis are in the [daily runbook](docs/daily_runbook.md).
Use the [validation runbook](docs/validation_runbook.md) for SQL-to-DAX
reconciliation and report acceptance.

## Work across machines

1. Check the branch and working tree. Keep one active ticket for each change.
2. Record findings and the next reproducible step in [summary.md](summary.md).
3. Review the diff and commit the relevant files on the feature branch. Pull
   that branch on the other machine with Power BI Desktop closed.
4. Keep database state, credentials, machine-specific settings and imported
   caches on the machine that uses them.

For the Mac, start a new session with the branch, the active ticket and the
last verified check. For Windows, use the same commit and the same warehouse
batch when comparing SQL and Power BI.

## Decision and release workflow

1. Define the business question, grain, inputs, expected result and acceptance checks.
2. Confirm changes to metric meaning or source contracts using the
   [change workflow](docs/change_workflow.md) and the
   [business rules](docs/business_rules.md).
3. Validate each affected layer. Keep the verified code version, data batch,
   tool versions and results with the [evidence](docs/evidence/).
4. Review the staged diff and complete the
   [release checklist](docs/templates/release_checklist.md).

The [training programme](docs/training_program.md) maps real work in this
repository to practical exercises in SQL, dbt, Git and Power BI.
