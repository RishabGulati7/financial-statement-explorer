import json
import logging
from typing import get_args

from src.financials.validator import validate_financials
from src.models.llm import generate_structured_output
from src.prompts.financial_summarization import FINANCIAL_SUMMARIZATION_PROMPT
from src.schemas.financials import FinancialReport
from src.schemas.summaries import FinancialAnalysis, FinancialSummary, Insight, MetricName

logger = logging.getLogger(__name__)

def _render_key_factors(financial_report: FinancialReport) -> str:
    return "\n".join(
        f"{factor_id} [{factor.category}] {factor.statement} "
        f"(source: {factor.source_section})"
        for factor_id, factor in financial_report.key_factors_by_id().items()
    )


def _backed_insights(
        insights: list[Insight],
        factor_ids: set[str],
        metrics: dict[str, float | None]
) -> list[Insight]:
    """Keep only insights that cite real key factors and non-null metrics."""

    kept: list[Insight] = []
    
    for insight in insights:
        
        problems: list[str] = []

        if not insight.evidence:
            problems.append("cites no key factors")
        
        unknown_factors = [f for f in insight.evidence if f not in factor_ids]
        if unknown_factors:
            problems.append(f"cites unknown key factors {unknown_factors}")

        if not insight.metrics:
            problems.append("cites no metrics")
        
        null_metrics = [m for m in insight.metrics if metrics.get(m) is None]
        if null_metrics:
            problems.append(f"cites metrics with no value {null_metrics}")

        if problems:
            logger.warning(
                "Dropping unbacked insight %r: %s",
                insight.statement, "; ".join(problems)
            )
            continue
        kept.append(insight)

    return kept


def summarize_financials(
        financial_report: FinancialReport,
        metrics: dict[str, float | None]
) -> FinancialSummary:
        
    expected_metrics = set(get_args(MetricName))
    if set(metrics) != expected_metrics:
        raise ValueError(
            "calculate_metrics() keys and MetricName are out of sync: "
            f"missing from MetricName {sorted(set(metrics) - expected_metrics)}, "
            f"missing from metrics {sorted(expected_metrics - set(metrics))}"
        )

    user_prompt = f"""
    <key_factors>
    {_render_key_factors(financial_report)}
    </key_factors>

    <financial_statement>
    {financial_report.model_dump_json(indent=2, exclude={"key_factors"})}
    </financial_statement>

    <calculated_metrics>
    {json.dumps(metrics, indent=2)}
    </calculated_metrics>

    Monetary values in <financial_statement>, and free_cash_flow and net_debt
    in <calculated_metrics>, are in {financial_report.currency}
    {financial_report.reporting_unit}. All other metrics are decimal ratios.

    Generate a financial analysis of {financial_report.company}'s fiscal
    {financial_report.fiscal_year} annual report.
    """

    analysis = generate_structured_output(
        system_prompt=FINANCIAL_SUMMARIZATION_PROMPT,
        user_prompt=user_prompt,
        output_schema=FinancialAnalysis,
        max_tokens=16000
    )

    analysis.insights = _backed_insights(
        analysis.insights,
        set(financial_report.key_factors_by_id()),
        metrics,
    )

    # Identity fields come from the extraction step, not the LLM.
    return FinancialSummary(
        company=financial_report.company,
        ticker=financial_report.ticker,
        fiscal_year=financial_report.fiscal_year,
        **analysis.model_dump()
    )
