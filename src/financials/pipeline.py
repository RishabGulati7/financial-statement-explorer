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


def _save(
        result: dict,
        output_path: Path
) -> None:

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def run_financial_extractor(
        markdown_path: Path
) -> dict:

    markdown_text = markdown_path.read_text(encoding="utf-8")

    logger.info("Extracting Financial Report from markdown file")
    financial_report = extract_financials(markdown_text)
    logger.info("Financial Report extracted")

    output_path = OUTPUT_DIR / markdown_path.stem / financial_report.fiscal_year / "_financial_analysis.json"

    result: dict = {
        "source_file": markdown_path.name,
        "status": "extracted",
        "financial_report": financial_report.model_dump(
            mode="json"
        ),
    }

    logger.info("Validating extracted Financial Report")
    errors, warnings = validate_financials(financial_report)
    result["validation_errors"] = errors
    result["validation_warnings"] = warnings
    logger.info("Financial Report Validation complete")

    if errors:
        result["status"] = "validation_failed"
        _save(result, output_path)
        logger.error("Validation failed; extraction saved to %s", output_path)
        raise FinancialValidationError(errors)

    logger.info("Calculating derived metrics")
    metrics = calculate_metrics(financial_report)
    result["calculated_metrics"] = metrics
    logger.info("Metrics derived")

    logger.info("Generating financial summary")
    try:
        summary = summarize_financials(financial_report, metrics)
    except Exception as error:
        result["status"] = "summary_failed"
        result["summary_error"] = f"{type(error).__name__}: {error}"
        _save(result, output_path)
        logger.error("Summarization failed; extraction and metrics saved to %s", output_path)
        raise
    logger.info("Financial summary generated")

    result["summary"] = summary.model_dump(
        mode="json"
    )
    result["status"] = "complete"
    _save(result, output_path)

    return result

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    markdown_path = PROJECT_ROOT / "data"/ "markdown"/ "2024_Apple.md"

    result = run_financial_extractor(markdown_path)

    print(json.dumps(result,indent=2))

