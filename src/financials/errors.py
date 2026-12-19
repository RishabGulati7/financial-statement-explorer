
class FinancialValidationError(ValueError):
    """Raised when an extracted report fails validation and must not be summarized."""

    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__(
            "Extracted financials failed validation; not summarizing:\n- "
            + "\n- ".join(errors)
        )

