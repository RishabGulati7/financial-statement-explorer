from src.schemas.financials import FinancialReport

def safe_divide(
        numerator: float | None,
        denominator: float | None
) -> float | None:
    """Divide, returning None when the ratio is not meaningful.

    Returns None if either value is missing or the denominator is zero or
    negative. Every ratio here divides by revenue, assets, equity or net
    income, and a negative value of any of these makes the ratio's sign and
    size meaningless (e.g. a loss with negative equity gives a positive ROE).
    """

    if numerator is None or denominator is None or denominator <= 0:
        return None
    return numerator / denominator

def calculate_metrics(
        report: FinancialReport
) -> dict[str, float | None]:

    income_statement = report.income_statement
    balance_sheet = report.balance_sheet
    cash_flow_statement = report.cash_flow_statement

    free_cash_flow = None

    if (
        cash_flow_statement.operating_cash_flow is not None
        and cash_flow_statement.capital_expenditure is not None
    ):
        free_cash_flow = cash_flow_statement.operating_cash_flow - cash_flow_statement.capital_expenditure

    net_debt = None

    if (
        balance_sheet.total_debt is not None
        and balance_sheet.cash_and_equivalents is not None
    ):
        net_debt = balance_sheet.total_debt - balance_sheet.cash_and_equivalents

    gross_profit_margin:float|None = safe_divide(income_statement.gross_profit, income_statement.revenue)
    operating_margin:float|None = safe_divide(income_statement.operating_income, income_statement.revenue)
    net_profit_margin:float|None = safe_divide(income_statement.net_income, income_statement.revenue)
    debt_to_equity:float|None = safe_divide(balance_sheet.total_debt, balance_sheet.total_equity)
    free_cash_flow_margin:float|None = safe_divide(free_cash_flow,income_statement.revenue)
    cash_conversion_ratio:float|None = safe_divide(cash_flow_statement.operating_cash_flow, income_statement.net_income)
    return_on_equity:float|None = safe_divide(income_statement.net_income, balance_sheet.total_equity)
    return_on_assets:float|None = safe_divide(income_statement.net_income,balance_sheet.total_assets)
    liabilities_to_assets:float|None = safe_divide(balance_sheet.total_liabilities, balance_sheet.total_assets)
    capex_intensity:float|None = safe_divide(cash_flow_statement.capital_expenditure,income_statement.revenue)
    operating_expense_ratio:float|None = safe_divide(income_statement.operating_expenses,income_statement.revenue)
    fcf_conversion:float|None = safe_divide(free_cash_flow,income_statement.net_income)

    metrics: dict[str, float | None] = {
        "gross_profit_margin": gross_profit_margin,
        "operating_margin": operating_margin,
        "net_profit_margin": net_profit_margin,
        "debt_to_equity": debt_to_equity,
        "free_cash_flow": free_cash_flow,
        "free_cash_flow_margin": free_cash_flow_margin,
        "cash_conversion_ratio": cash_conversion_ratio,
        "return_on_equity": return_on_equity,
        "return_on_assets": return_on_assets,
        "liabilities_to_assets": liabilities_to_assets,
        "net_debt": net_debt,
        "capex_intensity": capex_intensity,
        "operating_expense_ratio": operating_expense_ratio,
        "fcf_conversion": fcf_conversion
    }

    return metrics

if __name__ == "__main__":

    from pathlib import Path
    from src.financials.extractor import extract_financials
    from src.financials.validator import validate_financials
    
    print("Extracting Report")
    markdown_text = Path("data/markdown/2024_Apple.md").read_text(encoding="utf-8")
    financial_report = extract_financials(markdown_text)
    print("Report Extracted")

    errors, warnings = validate_financials(financial_report)
    print(errors)
    print(warnings)
    metrics = calculate_metrics(financial_report)
    print(metrics)