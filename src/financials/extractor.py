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


if __name__ == "__main__":

    from pathlib import Path

    print("Extracting Report")
    markdown_text = Path("data/markdown/2024_Apple.md").read_text(encoding="utf-8")
    financial_report = extract_financials(markdown_text)

    print("Report Extracted")
    print(financial_report.model_dump_json())
