import json
import logging
from pathlib import Path

from src.financials.extractor import extract_financials
from src.financials.metrics import calculate_metrics
from src.financials.validator import validate_financials
from src.financials.summarizer import summarize_financials
from src.financials.errors import FinancialValidationError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "financials"

logger = logging.getLogger(__name__)

def run_financial_extractor(
        markdown_path: Path
) -> dict:

    markdown_text = markdown_path.read_text(encoding="utf-8")
    
    logger.info("Extracting Financial Report from markdown file")
    financial_report = extract_financials(markdown_text)
    logger.info("Financial Report extracted")

    logger.info("Validating extracted Financial Report")
    errors, _ = validate_financials(financial_report)
    logger.info("Financial Report Validation complete")
    if errors:
        raise FinancialValidationError(errors)

    logger.info("Calculating derived metrics")
    metrics = calculate_metrics(financial_report)
    logger.info("Metrics derived")

    logger.info("Generating financial summary")
    summary = summarize_financials(financial_report, metrics)
    logger.info("Financial summary generated ")

    result = {
        "financial_report": financial_report.model_dump(
            mode="json"
        ),
        "calculated_metrics": metrics,
        "summary": summary.model_dump(
            mode="json"
        ),
        "source_file": markdown_path.name
    }

    output_path = OUTPUT_DIR / markdown_path.stem / str(financial_report.fiscal_year) / "_financial_analysis.json"
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    return result

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    markdown_path = PROJECT_ROOT / "data"/ "markdown"/ "2024_Apple.md"

    result = run_financial_extractor(markdown_path)

    print(json.dumps(result,indent=2))

