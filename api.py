import logging
import sqlite3

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from ai import AIConfigurationError, AIServiceError
from backend import MAX_CODE_LENGTH, MAX_QUESTION_LENGTH, AnalysisInputError, analyze_code


logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    status: str
    service: str


class AnalyzeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    session_id: str = Field(strict=True, min_length=1, max_length=128)
    code: str = Field(strict=True, min_length=1, max_length=MAX_CODE_LENGTH)
    question: str = Field(default="", strict=True, max_length=MAX_QUESTION_LENGTH)

    @field_validator("session_id", "code")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Value must not be blank.")
        return value


class AnalyzeResponse(BaseModel):
    success: bool
    summary: str
    explanation: str
    time_complexity: str
    space_complexity: str
    suggestions: list[str]
    references: list[str]


app = FastAPI(title="CodeSensei API")


@app.middleware("http")
async def handle_unexpected_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except sqlite3.Error as error:
        logger.error("API storage failure (%s).", type(error).__name__)
        return JSONResponse(
            status_code=503,
            content={"detail": "Storage is temporarily unavailable."},
        )
    except Exception as error:
        logger.error("API request failed (%s).", type(error).__name__)
        return JSONResponse(
            status_code=500,
            content={"detail": "The request could not be completed."},
        )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request,
    error: RequestValidationError,
) -> JSONResponse:
    invalid_fields = sorted(
        {
            str(issue["loc"][-1])
            for issue in error.errors()
            if issue.get("loc")
        }
    )
    detail = f"Invalid {request.method} request."
    if invalid_fields:
        detail += f" Check fields: {', '.join(invalid_fields)}."

    return JSONResponse(
        status_code=422,
        content={"detail": detail},
    )


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="CodeSensei API")


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        result = analyze_code(
            request.code,
            request.question,
            request.session_id,
            structured_output=True,
            allow_save_tool=False,
        )
    except AnalysisInputError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except (AIConfigurationError, AIServiceError) as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return AnalyzeResponse(
        success=True,
        summary=result["summary"],
        explanation=result["explanation"],
        time_complexity=result["time_complexity"],
        space_complexity=result["space_complexity"],
        suggestions=result["suggestions"],
        references=result["references"],
    )
