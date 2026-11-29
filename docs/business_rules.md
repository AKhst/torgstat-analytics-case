# Business Rules

The rule IDs are stable references for tickets and evidence. Each section
separates the agreed business definition from the current implementation.
The [data contract](data_contract.md) specifies valid fields and keys.

## Workspaces, users and acquisition

| ID | Status | Rule |
| --- | --- | --- |
| `BR-WS-001` | APPROVED | A workspace is the customer organisation and the grain for billing and conversion. Users, subscriptions, invoices and events reference a valid workspace. |
| `BR-WS-002` | APPROVED | A workspace has a fixed billing currency in v1. Allowed values are EUR, GBP and USD. A future changeable currency requires effective-dated history. |
| `BR-WS-003` | APPROVED | A workspace can exist without a subscription. Include these workspaces when measuring conversion. |
| `BR-WS-004`, `BR-USER-002` | APPROVED | Create an owner with each workspace. An active workspace has exactly one active owner. Inactive workspaces retain an owner record and may have no active users. |
| `BR-USER-001` | APPROVED | Each user belongs to exactly one workspace in v1. A workspace can have many users. |
| `BR-USER-003` | APPROVED | Soft deletion records `deleted_at` and deactivates the user while retaining their history. |
| `BR-SESSION-001` | APPROVED | A session starts at or after the user's creation time. An invalid raw creation timestamp is reported separately. |
| `BR-SESSION-002` | APPROVED | For users with sessions, exactly one session is marked first and it is the earliest. |
| `BR-SESSION-003` | APPROVED | UTM values record first-touch attribution on the first session only. An invited user may have no attribution. |
| `BR-SESSION-004` | APPROVED | Attribute a workspace using its owner's first session. Invited users' UTM values describe their own acquisition. |

Workspace country describes company registration. User country describes the
individual. The shared country reference resolves each code separately. The
owner and session SQL tests enforce the structural rules, and staging preserves
missing country and invalid timestamp flags for review.

## Plans and subscriptions

| ID | Status | Rule |
| --- | --- | --- |
| `BR-PLAN-001` | APPROVED | Free, Starter, Pro and Enterprise are product tiers ranked 0 to 3. Monthly and annual are billing frequencies for one plan. |
| `BR-PLAN-002` | APPROVED | Plan prices exclude tax. The annual price covers twelve months and equals ten monthly prices in v1. |
| `BR-PLAN-003` | APPROVED | Interpret the plan's numeric price in the workspace billing currency. The synthetic catalogue uses the same numeric prices across currencies. |
| `BR-PLAN-004` | APPROVED | Moving up in rank is an upgrade and moving down is a downgrade. Billing frequency remains fixed within a v1 subscription. |
| `BR-SUB-001` | APPROVED | A workspace can have sequential subscriptions, including after a cancellation. At most one core subscription is active at a time. |
| `BR-SUB-002` | APPROVED | Keep the same subscription ID when a plan changes. Its plan periods must not overlap. |
| `BR-SUB-003` | APPROVED | A new plan applies from the next assigned billing period. In-cycle proration, supplements and credit notes are outside v1. |
| `BR-SUB-004`, `BR-INV-001` | APPROVED | An invoice preserves its workspace, subscription, plan, currency and amounts as a snapshot for one billing period. |
| `BR-SUB-005` | APPROVED | Monthly and annual plans produce one invoice per corresponding paid service period. Free periods produce no financial invoice. |

The generator produces the subscription and plan history. dbt tests check
non-overlapping subscription and plan periods, invoice consistency and Free
plan exclusions.

## Invoices and eligibility

| ID | Status | Rule |
| --- | --- | --- |
| `BR-INV-002` | APPROVED | `invoice_id` is globally unique. Retain `workspace_id` for ownership and reconciliation. |
| `BR-INV-003` | APPROVED | Status is `pending`, `paid` or `failed`. Only a paid invoice has `paid_at`. The generator uses pending when payment is not yet due at the end of the simulation. |
| `BR-INV-004` | APPROVED | Gross must equal net plus tax within 0.01 in the source currency. Negative amounts and larger differences are flagged. Preserve all three source amounts for investigation. |
| `BR-INV-005` | APPROVED | Retain ineligible invoices in the fact for operational counts and lineage. Populate analytics amounts only for valid paid invoices with a known source currency. |
| `BR-BILL-001` | DRAFT | Consider workspace billing currency as a fallback for missing invoice currency. A proposed design records original currency, resolved currency and the resolution method (`invoice`, `workspace_default` or `unresolved`). |
| `BR-BILL-002` | DRAFT | Keep unresolved invoices visible and report their count and native amounts separately from converted amounts. The current implementation retains missing-currency records and flags them. |
| `BR-BILL-003` | DRAFT | A small controlled set of invoices has no source currency (approximately 2%). This supports testing a future fallback. The current generator already supplies these defects. |

Staging exposes `amount_reconciliation_difference` and the mismatch flag.
Use issue code `INVOICE_AMOUNT_RECONCILIATION_MISMATCH` with invoice ID, workspace,
original amounts and load batch in a handoff to Billing Operations. Structural
eligibility also checks the billing period, due date and payment lifecycle.
FX availability is a separate conversion and coverage check.

## Financial dates and delivery

| ID | Status | Rule |
| --- | --- | --- |
| `BR-FIN-001` | APPROVED | Annual billing is prepaid at the start of a twelve-month period. An annual commitment paid monthly is outside v1. |
| `BR-FIN-002` | APPROVED | Issuance uses `issued_at`, collection uses `paid_at`, revenue recognition uses the month of service, and ageing uses `due_at`. |
| `BR-FIN-003` | APPROVED, pending implementation | In the v1 example, allocate the annual net amount in equal shares across twelve service months. |
| `BR-FIN-004` | APPROVED, pending implementation | MRR uses the monthly net subscription price or annual net price divided by 12. ARR equals MRR times 12. |

Current `Net Revenue USD` totals eligible paid invoice net amount by issue
date. A missing source currency or unavailable FX leaves the USD amount
empty. USD invoices use their native amount. For other supported currencies,
the mart selects the latest loaded rate with `rate_date <= period_start`.
Verify FX coverage before presenting totals.

The extra paid net measure uses the same eligible amounts. The open net
measure is blank for unpaid invoices because those invoices have no analytics
amount upstream. These measures do not implement billed amount or receivables.

## Open decisions

- Confirm which invoice populations support billed amount, open receivables
  and cash collection, including their names and dates.
- Define which plan and subscription states qualify a paid workspace and how
  historical as-of counts can be supported by available data.
- Approve or reject the proposed currency fallback and define the FX provider
  policy, effective date, holiday handling and revision rules.
