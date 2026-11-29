"""Interactive Gemini chat-to-data prototype for invoice analytics.

Example:
    export GEMINI_API_KEY="..."
    python scripts/gemini_data_agent.py "What was the eligible net invoice amount for Pro in 2024-03?"

The default source is the converted PostgreSQL mart, read through the BI role.
CSV mode returns source-currency subtotals for debugging.
"""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path
from typing import Any

import httpx
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text

DEFAULT_MODEL_NAME = "gemini-3.8-flash"
MAX_TOOL_ROUNDS = 5
SYSTEM_INSTRUCTION = """
You are a data analyst for the synthetic Torgstat billing case.

1. Call get_sales_metrics for questions about invoice data. Use "all" for all plans.
2. Base numerical claims on tool results. State the issue-date period, plan,
   measure and currency. Ask for clarification when the request is ambiguous.
3. total_net_amount_usd means eligible paid invoice net amount converted by
   the mart. Cash collection and recognised revenue use different measures.
4. In CSV mode, describe only the raw subtotals for each source currency.
   They have no FX conversion or mart eligibility checks.
5. Give a concise answer with its relevant limitations.
""".strip()

_sales_data: pd.DataFrame | None = None
_data_source = "unknown source"


def load_sales_data(data_dir: Path) -> pd.DataFrame:
    """Join raw CSV invoices to plan names for debugging."""
    invoices_path = data_dir / "invoices.csv"
    plans_path = data_dir / "plans.csv"
    invoices = pd.read_csv(invoices_path, parse_dates=["issued_at"])
    plans = pd.read_csv(plans_path)

    sales = invoices.merge(
        plans[["plan_id", "plan_name"]],
        on="plan_id",
        how="left",
        validate="many_to_one",
    )
    sales["plan_name"] = sales["plan_name"].fillna("Unknown")
    return sales


def build_mart_database_url() -> URL:
    """Build the connection URL with read-only credentials."""
    required_environment = (
        "READONLY_USER",
        "READONLY_PASSWORD",
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
    )
    missing = [name for name in required_environment if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            "PostgreSQL settings are missing for the mart source: "
            + ", ".join(missing)
        )

    return URL.create(
        "postgresql+psycopg2",
        username=os.environ["READONLY_USER"],
        password=os.environ["READONLY_PASSWORD"],
        host=os.environ["POSTGRES_HOST"],
        port=int(os.environ["POSTGRES_PORT"]),
        database=os.environ["POSTGRES_DB"],
    )


def load_mart_data() -> pd.DataFrame:
    """Load eligible invoice rows that have a USD amount."""
    schema = os.getenv("MARTS_SCHEMA", "marts")
    if not schema.replace("_", "").isalnum():
        raise ValueError("MARTS_SCHEMA contains an invalid schema name")

    query = text(f"""
        select
            invoices.issued_at,
            invoices.source_currency_code as currency,
            invoices.payment_status,
            invoices.analytics_net_amount_usd,
            plans.plan_name
        from {schema}.fct_invoices_converted as invoices
        inner join {schema}.dim_plans as plans
            on plans.plan_key = invoices.plan_key
        where invoices.is_analytics_eligible
          and invoices.analytics_net_amount_usd is not null
    """)
    engine = create_engine(build_mart_database_url())
    try:
        with engine.connect() as connection:
            return pd.read_sql(query, connection, parse_dates=["issued_at"])
    finally:
        engine.dispose()


def configure_data(data: pd.DataFrame, source_description: str) -> None:
    """Set the tool's data source."""
    global _data_source, _sales_data
    _sales_data = data
    _data_source = source_description


def _period_bounds(period: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Convert YYYY, YYYY-MM or YYYY-MM-DD into date bounds."""
    normalized_period = period.strip()
    if not re.fullmatch(r"\d{4}(?:-\d{2})?(?:-\d{2})?", normalized_period):
        raise ValueError("period must use the YYYY, YYYY-MM or YYYY-MM-DD format")

    if re.fullmatch(r"\d{4}", normalized_period):
        parsed_period = pd.Period(normalized_period, freq="Y")
    elif re.fullmatch(r"\d{4}-\d{2}", normalized_period):
        parsed_period = pd.Period(normalized_period, freq="M")
    else:
        parsed_period = pd.Period(normalized_period, freq="D")
    return parsed_period.start_time, parsed_period.end_time


def get_sales_metrics(category: str, period: str) -> dict[str, Any]:
    """Return invoice aggregates for a plan and issue-date period.

    Category is a plan name or "all". Period uses YYYY, YYYY-MM or YYYY-MM-DD.
    """
    if _sales_data is None:
        raise RuntimeError("The data source has not been configured")

    start_date, end_date = _period_bounds(period)
    filtered = _sales_data.loc[
        _sales_data["issued_at"].between(start_date, end_date)
    ].copy()

    normalized_category = category.strip().casefold()
    if normalized_category not in {"", "all", "\u0432\u0441\u0435"}:
        filtered = filtered.loc[
            filtered["plan_name"].astype(str).str.casefold() == normalized_category
        ]

    has_usd_conversion = "analytics_net_amount_usd" in filtered.columns
    amount_column = "analytics_net_amount_usd" if has_usd_conversion else "net_amount"
    currency_totals = {
        str(currency): float(amount)
        for currency, amount in filtered.groupby("currency")[amount_column]
        .sum()
        .round(2)
        .items()
    }
    result = {
        "category": category,
        "period": period,
        "period_field": "issued_at",
        "invoice_count": int(len(filtered)),
        "paid_invoice_count": int((filtered["payment_status"] == "paid").sum()),
        "data_source": _data_source,
    }
    if has_usd_conversion:
        result["net_amount_usd_by_source_currency"] = currency_totals
        result["total_net_amount_usd"] = float(filtered[amount_column].sum().round(2))
    else:
        result["net_amount_by_source_currency"] = currency_totals
    return result


def create_client() -> Any:
    """Create the Gemini client with a local API key."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Set GEMINI_API_KEY in the local environment before running the agent."
        )
    from google import genai

    return genai.Client(api_key=api_key)


def answer_question(client: Any, question: str) -> str:
    """Ask Gemini, execute the declared tool and return the final answer."""
    from google.genai import types

    contents: list[Any] = [question]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=[get_sales_metrics],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.1,
    )

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", DEFAULT_MODEL_NAME),
            contents=contents,
            config=config,
        )
        function_calls = response.function_calls or []
        if not function_calls:
            return response.text or "The model returned no text answer."

        contents.append(response.candidates[0].content)
        for function_call in function_calls:
            if function_call.name != "get_sales_metrics":
                raise RuntimeError(f"Unknown tool: {function_call.name}")

            arguments = dict(function_call.args or {})
            try:
                tool_result = get_sales_metrics(**arguments)
            except (TypeError, ValueError, RuntimeError) as error:
                tool_result = {"error": str(error)}

            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            name=function_call.name,
                            response={"result": tool_result},
                        )
                    ],
                )
            )

    raise RuntimeError("Maximum number of tool-call rounds exceeded")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="?", help="Question in natural language")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data",
        help="Directory containing invoices.csv and plans.csv",
    )
    parser.add_argument(
        "--source",
        choices=("mart", "csv"),
        default="mart",
        help="Converted PostgreSQL mart or raw CSVs for debugging",
    )
    return parser.parse_args()


def main() -> None:
    """Run a one-off question or an interactive session."""
    load_dotenv()
    from google.genai import errors

    args = parse_args()
    if args.source == "csv":
        configure_data(
            load_sales_data(args.data_dir),
            "debug CSV invoices.csv joined with plans.csv; no FX conversion",
        )
    else:
        configure_data(
            load_mart_data(),
            "PostgreSQL marts.fct_invoices_converted joined with marts.dim_plans",
        )
    client = create_client()

    if args.question:
        try:
            print(answer_question(client, args.question))
        except httpx.ProxyError as error:
            raise RuntimeError(
                "The Gemini API request failed through the configured proxy. "
                f"Details: {error}"
            ) from error
        except errors.ClientError as error:
            if error.code == 429:
                raise RuntimeError(
                    "Gemini API returned 429. Check the project's rate limits and quota."
                ) from error
            raise
        return

    print("Ask a billing question. Enter exit or quit to finish.")
    while True:
        question = input("> ").strip()
        if question.casefold() in {"exit", "quit", "\u0432\u044b\u0445\u043e\u0434"}:
            break
        if question:
            try:
                print(answer_question(client, question))
            except httpx.ProxyError as error:
                print(
                    "The Gemini API request failed through the configured proxy. "
                    f"Details: {error}"
                )
            except errors.ClientError as error:
                if error.code == 429:
                    print(
                        "Gemini API returned 429. Check the project's rate limits and quota."
                    )
                else:
                    raise


if __name__ == "__main__":
    main()
