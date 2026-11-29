# Change Workflow

Agree on the business question and expected result before changing a source,
metric or report. Start with a [work item](templates/work_item.md). When a
decision changes metric meaning, document the grain, population, date, unit
and exclusions in a [metric specification](templates/metric_spec.md).

## Source or contract changes

1. Record the decision and update the [business rule](business_rules.md) and
   [data contract](data_contract.md).
2. Update the generator, validate the CSV and align the importer's
   `FILE_SCHEMAS` with the raw source declaration.
3. Update affected staging SQL and YAML contracts, marts and tests.
4. Run a focused dbt build and then the full validation chain. Review lineage
   and model descriptions when they are part of the change.
5. Update the Power BI field bindings or visuals if the contract changes what
   people see.

## Metric or report changes

1. Reproduce the current result and write an independent SQL expectation.
2. Update the affected mart, measure or report fields. A display-only change
   can start in Power BI when the existing data contract already supports it.
3. Compare SQL, DAX and the rendered visual under the same filters. Confirm
   the selected date relationship and inspect a representative business ID.
4. Record the results and limitations, review the staged diff and commit the
   files together.

If the change needs a decision on grain, currency, population or timing,
record it as `Decision needed`. Keep the current verified definition available
until the decision and its acceptance examples are agreed.
