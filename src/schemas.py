from typing import Any, Literal

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)
    context_budget: int = Field(default=4096, ge=512, le=32768)


class TraceResponse(BaseModel):
    job_id: str
    status: str
    final_answer: str | None
    context: dict[str, Any]
    events: list[dict[str, Any]]


class EvalLatestResponse(BaseModel):
    run_id: str | None
    summary: dict[str, Any]
    cases: list[dict[str, Any]]


class PromptReviewRequest(BaseModel):
    evaluation_run_id: str | None = None


class PromptReviewResponse(BaseModel):
    review_id: str
    diffs: dict[str, Any]


class RerunFailedResponse(BaseModel):
    run_id: str
    rerun_case_count: int
    summary: dict[str, Any]


class StructuredError(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class ToolStatus(BaseModel):
    status: Literal["accepted", "rejected", "timeout", "malformed_input", "empty_result", "execution_error"]
    detail: str | None = None

