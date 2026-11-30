# Data Contract

The core workspace, plan, user, session, subscription, plan period and invoice
contracts are approved for the synthetic v1 case. The implemented event and
FX schemas remain draft business contracts. The [dataset guide](../data/README.md)
records the seed-42 populations.

The [importer](../scripts/import_to_postgres.py) expects non-empty CSV files
with the exact headers and column order below. Types describe the intended
values after typing. Staging retains the documented exceptions as flags.

## Workspaces

Grain: one current organisation. Primary key: `workspace_id` (e.g. `WS_0001`).

| Column | Type | Meaning |
| --- | --- | --- |
| `workspace_id` | text | Customer organisation ID |
| `workspace_name` | text | Synthetic organisation name |
| `created_at` | date | Workspace creation |
| `country_code` | text | Country of company registration |
| `customer_segment` | text | `smb`, `mid_market` or `enterprise` |
| `billing_currency` | text | Fixed billing currency: EUR, GBP or USD |
| `is_active` | boolean | Current workspace status |

Every workspace has an owner record. An active workspace has exactly one
active owner. A workspace may exist without a subscription.

## Plans

Grain: one product tier. Primary key: `plan_id`.

| Column | Type | Meaning |
| --- | --- | --- |
| `plan_id` | integer | Plan ID |
| `plan_name` | text | Free, Starter, Pro or Enterprise |
| `tier_rank` | integer | Rank for plan changes, 0 to 3 |
| `monthly_price` | decimal | Monthly net price |
| `annual_price` | decimal | Annual net price |
| `is_active` | boolean | Available for new sales |

Net price pairs (monthly / annual) are Free 0 / 0, Starter 29 / 290,
Pro 79 / 790 and Enterprise 249 / 2,490. The workspace billing currency
determines how to interpret the amount.

## Users

Grain: one current user. Primary key: `user_id`.

| Column | Type | Meaning |
| --- | --- | --- |
| `user_id` | integer | Global user ID |
| `workspace_id` | text | Owning workspace |
| `created_at` | timestamp | Account creation, with controlled invalid raw values |
| `country_code` | nullable text | User country |
| `user_role` | text | `owner`, `admin`, `member` or `analyst` |
| `signup_type` | text | `self_service` or `invited` |
| `has_gdpr_consent` | boolean | Synthetic consent attribute |
| `is_active` | boolean | Current user status |
| `deleted_at` | nullable timestamp | Soft deletion timestamp |

Owners are created with the workspace as self-service users. For geography,
`dim_users.user_country_name` comes from the user's code.
`dim_workspaces.workspace_country_name` comes from the organisation's code.
Both join to `dim_countries` using one code per country. Missing user codes
remain missing.

## Sessions

Grain: one session for a user. Primary key: `session_id`.

| Column | Type | Meaning |
| --- | --- | --- |
| `session_id` | text | Global session ID |
| `user_id` | integer | User who started the session |
| `started_at` | timestamp | Session start |
| `utm_source` | nullable text | First-touch source |
| `utm_medium` | nullable text | First-touch medium |
| `is_first_session` | boolean | Earliest session flag |

A user may have no sessions. For users with sessions, the earliest session
carries the first-session flag and may carry attribution. Workspace attribution
comes from the owner.

## Subscriptions

Grain: one subscription lifecycle. Primary key: `subscription_id`.

| Column | Type | Meaning |
| --- | --- | --- |
| `subscription_id` | integer | ID that persists through plan changes |
| `workspace_id` | text | Customer organisation |
| `started_at` | date | Lifecycle start |
| `ended_at` | nullable date | Closure date |
| `status` | text | `trial`, `active`, `past_due` or `cancelled` |

## Subscription plan history

Grain: one plan period per subscription. Primary key:
`subscription_plan_period_id`.

| Column | Type | Meaning |
| --- | --- | --- |
| `subscription_plan_period_id` | integer | Plan period ID |
| `subscription_id` | integer | Parent subscription |
| `plan_id` | integer | Product tier for this period |
| `billing_frequency` | text | `monthly` or `annual` |
| `valid_from` | date | Inclusive start |
| `valid_to` | nullable date | Inclusive end, empty for an open period |
| `change_type` | text | `initial`, `upgrade` or `downgrade` |

Periods cannot overlap for one subscription. For consecutive periods, the
previous end date is one day before the next start.

## Invoices

Grain: one invoice for a subscription billing period. Primary key: `invoice_id`.

| Column | Type | Meaning |
| --- | --- | --- |
| `invoice_id` | integer | Global invoice ID |
| `subscription_id` | integer | Billed subscription |
| `workspace_id` | text | Workspace snapshot and consistency check |
| `plan_id` | integer | Plan snapshot |
| `billing_frequency` | text | Billing frequency snapshot |
| `issued_at` | date | Issue date |
| `due_at` | date | Payment due date |
| `period_start` | date | First service day |
| `period_end` | date | Last service day |
| `currency` | nullable text | Source invoice currency |
| `net_amount` | decimal | Amount excluding tax |
| `tax_amount` | decimal | Tax charged |
| `gross_amount` | decimal | Total invoice amount |
| `payment_status` | text | `pending`, `paid` or `failed` |
| `paid_at` | nullable date | Successful payment date |

An invoice retains its plan, currency and amounts after changes to the
subscription. A workspace may have multiple invoice rows and multiple users.
Joining invoices to users by workspace repeats invoice amounts across users.

## Events (draft)

Grain: one event occurrence inside a workspace.

| Column | Type | Meaning |
| --- | --- | --- |
| `workspace_id` | text | Workspace where the event occurred |
| `event_date` | date | Calendar date of the event |
| `event_name` | text | `dashboard_viewed`, `export_limit_reached` or `login` |
| `properties` | nullable JSON text | Additional event properties |

The source supplies no event ID. Staging derives an occurrence key from the
payload and an occurrence number and flags repeated payloads. Use the
resulting counts as usage signals. Equal payloads can describe distinct
occurrences.

## FX rates (draft)

Grain and key: one `rate_date`, `base_currency` and `quote_currency` combination.

| Column | Type | Meaning |
| --- | --- | --- |
| `rate_date` | date | Loaded effective date |
| `base_currency` | text | Source currency |
| `quote_currency` | text | Target currency, USD in the current mart |
| `rate` | positive decimal | Multiplier from base to quote currency |

The business policy for dates and revisions is open.

## Relationships and traceability

```text
workspaces 1 ── * users 1 ── * sessions
           ├──── * subscriptions 1 ── * subscription_plan_history * ── 1 plans
           │                     └──── * invoices * ─────────────────── 1 plans
           └──── * events
```

Invoices also carry a direct workspace key. The raw load adds
`_source_file`, `_source_row_number`, `_load_batch_id` and `_loaded_at_utc`.
Row numbers count CSV data rows from 1, excluding the header. Every load
replaces the previous raw snapshot. Use staging and raw for source-level
tracing.

The [business rules](business_rules.md#invoices-and-eligibility) define
eligibility and controlled defects. Check the [data-quality inventory](../data/README.md#data-quality-scenarios)
for simulated missing values, invalid timestamps, invoice discrepancies and
failed payments.
