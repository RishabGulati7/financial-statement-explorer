from typing import Literal

from pydantic import BaseModel, Field


class IncomeStatement(BaseModel):
    revenue: float | None = Field(
        None,
        description="Total revenue (net sales) for the period.",
    )
    cost_of_revenue: float | None = Field(
        None,
        description="Cost of revenue / cost of sales / cost of goods sold.",
    )
    gross_profit: float | None = Field(
        None,
        description=(
            "Total gross profit as reported, as an amount. Some companies "
            "label this line 'gross margin' (e.g. Apple); use it when it is "
            "a monetary amount, and use the total rather than any "
            "product or service breakdown. Never a percentage. Null if the "
            "statement has no gross profit line."
        ),
    )
    operating_expenses: float | None = Field(
        None,
        description=(
            "Total operating expenses excluding cost of revenue, as reported. "
            "Null if no total operating expenses line is reported."
        ),
    )
    operating_income: float | None = Field(
        None,
        description=(
            "Operating income (operating profit / loss). Negative for an "
            "operating loss."
        ),
    )
    net_income: float | None = Field(
        None,
        description=(
            "Net income attributable to shareholders of the parent company, "
            "excluding non-controlling interests. Negative for a net loss."
        ),
    )
    earnings_per_share: float | None = Field(
        None,
        description=(
            "Diluted earnings per share, in currency units per share (not "
            "scaled by the reporting unit). Negative for a loss per share."
        ),
    )


class BalanceSheet(BaseModel):
    total_assets: float | None = Field(
        None,
        description="Total assets at the end of the fiscal year.",
    )
    total_liabilities: float | None = Field(
        None,
        description=(
            "Total liabilities as reported. Null if the balance sheet has no "
            "total liabilities line; do not compute it."
        ),
    )
    total_equity: float | None = Field(
        None,
        description=(
            "Total equity including non-controlling interests, as reported."
        ),
    )
    total_debt: float | None = Field(
        None,
        description=(
            "Total borrowings: short-term borrowings (including commercial "
            "paper) plus the current portion of long-term debt plus "
            "non-current long-term debt, excluding lease liabilities. "
            "Compute it as the sum of these balance sheet lines; a component "
            "that is not reported counts as zero. Null if the balance sheet "
            "reports no debt lines at all."
        ),
    )
    cash_and_equivalents: float | None = Field(
        None,
        description=(
            "Cash and cash equivalents, excluding short-term investments and "
            "marketable securities."
        ),
    )
    current_assets: float | None = Field(
        None,
        description="Total current assets.",
    )
    retained_earnings: float | None = Field(
        None,
        description=(
            "Retained earnings (accumulated deficit). Negative for an "
            "accumulated deficit."
        ),
    )


class CashFlowStatement(BaseModel):
    operating_cash_flow: float | None = Field(
        None,
        description=(
            "Net cash from operating activities. Negative if cash was used."
        ),
    )
    investing_cash_flow: float | None = Field(
        None,
        description=(
            "Net cash from investing activities. Negative if cash was used "
            "(the usual case)."
        ),
    )
    financing_cash_flow: float | None = Field(
        None,
        description=(
            "Net cash from financing activities. Negative if cash was used."
        ),
    )
    capital_expenditure: float | None = Field(
        None,
        description=(
            "Purchases of property, plant and equipment (and capitalized "
            "software if reported on the same line), as a positive amount."
        ),
    )


KeyFactorCategory = Literal[
    "business",
    "revenue_driver",
    "segment",
    "prior_year_comparison",
    "profitability",
    "liquidity",
    "cash_flow",
    "capital_allocation",
    "notable_item",
    "outlook",
    "risk",
]


class KeyFactor(BaseModel):
    category: KeyFactorCategory = Field(
        description="The aspect of the business or results this fact relates to.",
    )
    statement: str = Field(
        description=(
            "One factual sentence from the report, with amounts, percentages "
            "and units as stated, e.g. 'Subscription revenue rose 12% to "
            "$4.1 billion, driven by higher average pricing.' Facts and "
            "management's stated explanations only; no interpretation."
        ),
    )
    source_section: str = Field(
        description=(
            "Report section the fact comes from, e.g. 'MD&A - Segment "
            "Operating Performance'."
        ),
    )


def key_factor_id(index: int) -> str:
    """Citation ID of the key factor at ``index`` (F1, F2, ...)."""

    return f"F{index + 1}"


class FinancialReport(BaseModel):
    company: str = Field(description="Legal name of the reporting company.")
    ticker: str | None = Field(
        None,
        description=(
            "Stock ticker symbol, only if stated in the document; otherwise "
            "null."
        ),
    )
    fiscal_year: str = Field(
        description=(
            "Four-digit year in which the extracted fiscal year ends, "
            "e.g. '2024'."
        ),
    )
    period_end_date: str | None = Field(
        None,
        description="Fiscal year end date in YYYY-MM-DD format, if stated.",
    )
    currency: str = Field(
        description="ISO 4217 currency code of the statements, e.g. 'USD'.",
    )
    reporting_unit: Literal["units", "thousands", "millions", "billions"] = Field(
        description=(
            "Unit in which the monetary values are presented in the "
            "statements, e.g. 'millions' for '(in millions)'."
        ),
    )

    income_statement: IncomeStatement
    balance_sheet: BalanceSheet
    cash_flow_statement: CashFlowStatement

    key_factors: list[KeyFactor] = Field(
        description=(
            "20-40 factual points from the report's narrative sections that "
            "explain this year's results and financial position. Cover every "
            "category the report supports."
        ),
    )

    def key_factors_by_id(self) -> dict[str, KeyFactor]:
        """Key factors keyed by citation ID (F1, F2, ... in list order).

        Insights cite these IDs as evidence; the dashboard can use this to
        resolve an insight's evidence back to the underlying facts.
        """

        return {key_factor_id(i): factor for i, factor in enumerate(self.key_factors)}
