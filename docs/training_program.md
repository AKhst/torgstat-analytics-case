# Analytics Engineering and BI Training Programme

Use the warehouse and report as a practice environment for a role that
combines SQL, data modelling and Power BI. Work one ticket at a time. First
write your expected result and attempt the query or change yourself. Then use
review to compare your reasoning with the repository's implementation.

## Working agreements

- Read the [business case](business_case.md), [data contract](data_contract.md)
  and [current handoff](../summary.md) before starting.
- Use one feature branch per ticket. State the requester, business question,
  decision, grain, time period, affected layers and acceptance criteria in a
  [work item](templates/work_item.md).
- Seek a business decision for changes to population, date, currency or KPI
  meaning. Draft rules stay outside release acceptance.
- Finish with the query or diff, the test or reconciliation result, and what
  you learned. Record which parts you can reproduce and explain independently.

| Ticket prefix | Work |
| --- | --- |
| `BA`, `BR`, `MET`, `FIN` | Business analysis, rules and definitions |
| `DATA`, `AE`, `DQ` | Data intake, dbt models and quality controls |
| `BI`, `ANL` | Power BI and analytical investigations |
| `QA`, `UAT`, `BUG`, `INC` | Reconciliation, acceptance, fixes and incidents |
| `OPS`, `SEC`, `CLOUD`, `ADR` | Pipeline, configuration, deployment and decisions |
| `DOC`, `REL`, `DEMO` | Documentation, releases and portfolio walkthroughs |

## Eight-week practice plan

| Week | Tickets | What you should be able to demonstrate |
| --- | --- | --- |
| 1. Trust and billing | `BA-101` decision map, `MET-102` headline metric, `QA-103` invoice trace, `INC-104` connectivity | Explain grain and business ownership. Reconcile a measure and trace an excluded invoice to a CSV row. Diagnose the Mac/Windows database connection. |
| 2. Data reliability | `DQ-201` freshness and lineage, `DQ-202` mismatch, `BI-203` detail filters, `QA-204` key parity | Explain why valid counts can coexist with known defects. Report row and key parity and reproduce a quality flag. |
| 3. Revenue and plans | `BUG-301` cancelled status verification, `MET-302` financial timelines, `MET-303` paid workspace definition, `BI-304` Revenue and Plans page, `QA-305` control slices | Separate invoicing, collection and service dates. Compare SQL and DAX by month, plan, currency and workspace. Resolve metric definitions before building dependent visuals. |
| 4. Acquisition and usage | `MET-401` first touch, `BI-402` Acquisition and Usage page, `BI-403` date relationships, `ANL-404` usage and conversion comparison | Walk from owner sessions to workspace-level attribution. Compare date-aware measures and describe the limits of observed associations. |
| 5. Workspace 360 | `BI-501` drill-through, `ANL-502` customer journey, `QA-503` filter isolation, `UAT-504` Customer Success review | Drill into one workspace, explain current state versus plan history and ensure no unrelated workspaces appear in detail. |
| 6. Data quality operations | `AE-601` issue mart, `DQ-602` severity and ownership, `BI-603` monitoring page, `INC-604` remediation rehearsal | Specify one row per detected issue/record/batch and show how an owner can find, correct and verify a source record. |
| 7. Release engineering | `OPS-701` CI gate, `SEC-702` configuration review, `OPS-703` dbt validation strategy, `ADR-705` deployment decision, optional `CLOUD-704` hosted warehouse | Propose repeatable checks and prove that a known failure stops the relevant check. Record the setup and recovery procedure. |
| 8. Acceptance and demo | `UAT-801` role-based tests, `REL-802` release, `DOC-803` portfolio assets, `DEMO-804` walkthrough | Present one business decision, one technical check and one data-quality investigation with measured evidence. |

`BUG-301` already has the DAX literal correction in Git. Verify the result in
Desktop. `QA-103` has historical SQL evidence and still needs Desktop
acceptance. `MET-302`, `MET-303`, `FIN-610` (currency fallback) and `FIN-611`
(FX date) require decisions. `FIN-612` (recognised revenue) and `FIN-613`
(MRR/ARR) have approved definitions and are pending implementation.

## First exercise: explain an excluded invoice

1. In your own words define what one row in `raw.invoices` and
   `marts.fct_invoices_converted` represents. Identify the key in each layer.
2. Query the raw gross, net and tax fields for invoices `10001` and `10062`.
   Calculate the difference manually and predict the eligibility flag and
   converted amount for each row.
3. Compare your prediction with staging and the converted fact. Explain why
   invoice `10062` stays in the fact but makes no contribution to `Net Revenue USD`.
4. On Windows, use QA Revenue Trace to find both invoice IDs. Then check
   mismatch-only detail and record which record IDs remain.
5. Compare your result with [QA-103](evidence/QA-103_core_metrics_certification.md).
   Save the SQL and a short explanation of any difference.

A second exercise is to find a user whose country differs from their
workspace's registration country. Join the two dimensions by workspace key
and display both codes and names. Explain which field belongs on a billing
chart and why joining invoices directly to users would multiply the totals.

## Simulate incidents and acceptance

Use a local fixture, read-only comparison or disposable environment. Good
practice cases are missing FX coverage, a join that drops or multiplies rows,
a stale raw load, a date filter that misses a measure, and a visual that cannot
drill down to a flagged row. Record symptoms, impact, cause, correction and
verification using the [incident template](templates/incident_report.md).

For acceptance, have Finance match amounts and FX coverage by month, Billing
trace exceptions to source, Growth check owner attribution, and Customer
Success trace one workspace without mixing current and historical facts.

## Evidence for a portfolio review

Keep the business question, SQL, expected and actual result, commit, load
batch, any Desktop screenshots, and an honest statement of pending work.
Use the [release checklist](templates/release_checklist.md). For the demo,
walk through a metric, one decision about the data and one change that is
easy to reproduce.
