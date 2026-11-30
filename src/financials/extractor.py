from src.models.llm import generate_structured_output
from src.prompts.financial_extraction import FINANCIAL_EXTRACTION_PROMPT
from src.schemas.financials import FinancialReport


def extract_financials(
        markdown_text: str
) -> FinancialReport:

    user_prompt = f"""
    <annual_report>
    {markdown_text}
    </annual_report>
    Extract financial information from the given markdown document above.
    """

    financial_report = generate_structured_output(
        system_prompt=FINANCIAL_EXTRACTION_PROMPT,
        user_prompt=user_prompt,
        output_schema=FinancialReport,
        max_tokens=4096        
    )

    return financial_report
    