from ai import ask_ai


MAX_CODE_LENGTH = 8000
MAX_QUESTION_LENGTH = 1000


class AnalysisInputError(ValueError):
    """Raised when code analysis input is invalid."""


def analyze_code(code: str, question: str = "") -> dict[str, str]:
    """Validate analysis input and return an AI-generated answer."""
    if not isinstance(code, str):
        raise AnalysisInputError("Code must be text.")
    if not code.strip():
        raise AnalysisInputError("Enter some code before requesting an analysis.")
    if len(code) > MAX_CODE_LENGTH:
        raise AnalysisInputError(
            f"Code must be {MAX_CODE_LENGTH} characters or fewer."
        )
    if not isinstance(question, str):
        raise AnalysisInputError("Question must be text.")
    if len(question) > MAX_QUESTION_LENGTH:
        raise AnalysisInputError(
            f"Question must be {MAX_QUESTION_LENGTH} characters or fewer."
        )

    answer = ask_ai(code, question.strip())
    return {"answer": answer}
