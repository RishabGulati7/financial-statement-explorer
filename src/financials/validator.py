import math
import re
from datetime import date

from src.schemas.financials import FinancialReport, IncomeStatement, BalanceSheet, CashFlowStatement

def _check_assets(
        balance_sheet: BalanceSheet,
        errors: list[str],
) -> None:

    cash = balance_sheet.cash_and_equivalents
    current_assets = balance_sheet.current_assets
    total_assets = balance_sheet.total_assets

    if cash is None or current_assets is None or total_assets is None:
        return

    if not (cash <= current_assets <= total_assets):
        errors.append("Incorrect values for cash, current assets, total assets")


def _check_liabilities(
        balance_sheet: BalanceSheet,
        errors: list[str],
) -> None:

    total_debt = balance_sheet.total_debt
    total_liabilities = balance_sheet.total_liabilities

    if total_debt is None or total_liabilities is None:
        return

    if total_debt > total_liabilities:
        errors.append("Total debt is more than total liabilities")


def _check_profit(
        income_statement: IncomeStatement,
        errors: list[str],
) -> None:

    revenue = income_statement.revenue
    cost_of_revenue = income_statement.cost_of_revenue
    gross_profit = income_statement.gross_profit

    if revenue is None or cost_of_revenue is None or gross_profit is None:
        return

    if revenue < gross_profit:
        errors.append("Revenue is less than profit")

    if revenue < cost_of_revenue and gross_profit > 0:
        errors.append("Cost of revenue is more than the revenue but gross profit reported")


def _ordering_checks(
        balance_sheet: BalanceSheet,
        income_statement: IncomeStatement,
        errors: list[str],
) -> None:

    _check_assets(balance_sheet, errors)
    _check_liabilities(balance_sheet, errors)
    _check_profit(income_statement, errors)


def _sign_checks(
        balance_sheet: BalanceSheet,
        income_statement: IncomeStatement,
        cash_flow_statement: CashFlowStatement,
        errors: list[str],
        warnings: list[str]
) -> None:

    non_negative_fields: dict[str, float | None] = {
        "revenue": income_statement.revenue,
        "cost_of_revenue": income_statement.cost_of_revenue,
        "operating_expenses": income_statement.operating_expenses,
        "total_assets": balance_sheet.total_assets,
        "current_assets": balance_sheet.current_assets,
        "cash_and_equivalents": balance_sheet.cash_and_equivalents,
        "total_liabilities": balance_sheet.total_liabilities,
        "total_debt": balance_sheet.total_debt,
    }

    for name, value in non_negative_fields.items():
        if value is not None and value < 0:
            errors.append(f"{name} is negative ({value}); expected >= 0")

    capex = cash_flow_statement.capital_expenditure
    if capex is not None:
        if capex < 0:
            errors.append(
                f"capital_expenditure is negative ({capex}); "
                "it should be reported as a positive spending amount"
            )
        elif capex == 0:
            warnings.append("capital_expenditure is zero")

    net_income = income_statement.net_income
    eps = income_statement.earnings_per_share
    if (
        net_income is not None
        and eps is not None
        and net_income != 0
        and eps != 0
        and (net_income > 0) != (eps > 0)
    ):
        errors.append(
            f"net_income ({net_income}) and earnings_per_share ({eps}) "
            "have opposite signs"
        )

def _metadata_checks(
        report: FinancialReport,
        errors: list[str],
) -> None:

    if not report.company.strip():
        errors.append("company is empty")

    if not report.key_factors:
        errors.append(
            "no key factors extracted; a summary would have no evidence "
            "to back its insights"
        )

    if not re.fullmatch(r"[A-Z]{3}", report.currency):
        errors.append(
            f"currency ({report.currency!r}) is not a 3-letter ISO 4217 code"
        )

    fiscal_year: int | None = None
    if re.fullmatch(r"\d{4}", report.fiscal_year):
        fiscal_year = int(report.fiscal_year)
        if not 1900 <= fiscal_year <= date.today().year:
            errors.append(f"fiscal_year ({fiscal_year}) is out of range")
    else:
        errors.append(
            f"fiscal_year ({report.fiscal_year!r}) is not a four-digit year"
        )

    if report.period_end_date is not None:
        try:
            period_end = date.fromisoformat(report.period_end_date)
        except ValueError:
            errors.append(
                f"period_end_date ({report.period_end_date!r}) is not a "
                "valid YYYY-MM-DD date"
            )
        else:
            if fiscal_year is not None and period_end.year != fiscal_year:
                errors.append(
                    f"fiscal_year ({fiscal_year}) does not match the year of "
                    f"period_end_date ({report.period_end_date})"
                )

def _assets_total_check(
    balance_sheet: BalanceSheet,
    errors: list[str],
    rel_tol: float,
    absolute_tolerance: float
) -> None:

    total_assets = balance_sheet.total_assets
    total_liabilities = balance_sheet.total_liabilities
    total_equity = balance_sheet.total_equity

    if total_assets is None or total_liabilities is None or total_equity is None:
        return

    if not math.isclose(
        total_assets,
        total_liabilities + total_equity,
        rel_tol=rel_tol,
        abs_tol=absolute_tolerance
    ):
        errors.append(
            "Assets do not equal liabilities plus equity"
        )

def _gross_profit_check(
    income_statement: IncomeStatement,
    errors: list[str],
    rel_tol: float,
    absolute_tolerance: float
) -> None:

    revenue = income_statement.revenue
    cost_of_revenue = income_statement.cost_of_revenue
    gross_profit = income_statement.gross_profit

    if revenue is None or cost_of_revenue is None or gross_profit is None:
        return

    if not math.isclose(
        gross_profit,
        revenue - cost_of_revenue,
        rel_tol=rel_tol,
        abs_tol=absolute_tolerance
    ):
        errors.append(
            "Gross profit does not add up"
        )

def validate_financials(
        report: FinancialReport,
        rel_tol: float = 1e-4,
        absolute_tolerance: float = 1.0
) -> tuple[list[str],list[str]]:

    errors: list[str] = []
    warnings: list[str] = []

    income_statement = report.income_statement
    balance_sheet = report.balance_sheet
    cash_flow_statement = report.cash_flow_statement

    _sign_checks(balance_sheet,income_statement,cash_flow_statement,errors, warnings)
    _ordering_checks(balance_sheet,income_statement,errors)
    _metadata_checks(report, errors)
    _assets_total_check(balance_sheet,errors, rel_tol, absolute_tolerance)
    _gross_profit_check(income_statement,errors, rel_tol, absolute_tolerance)
    
    return (errors, warnings)


if __name__ == "__main__":

    from pathlib import Path
    from src.financials.extractor import extract_financials
    
    print("Extracting Report")
    markdown_text = Path("data/markdown/2024_Apple.md").read_text(encoding="utf-8")
    financial_report = extract_financials(markdown_text)
    print("Report Extracted")

    errors, warnings = validate_financials(financial_report)
    print(errors)
    print(warnings)