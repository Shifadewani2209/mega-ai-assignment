from enum import Enum

from src.schemas import (
    EvalLatestResponse,
    PromptReviewRequest,
    PromptReviewResponse,
    QueryRequest,
    RerunFailedResponse,
    StructuredError,
    ToolStatus,
    TraceResponse,
)


class AgentType(str, Enum):
    ORCHESTRATOR = "orchestrator"
    DECOMPOSITION = "decomposition"
    RETRIEVAL = "retrieval"
    CRITIQUE = "critique"
    SYNTHESIS = "synthesis"
    COMPRESSION = "compression"
    META_PROMPT_IMPROVEMENT = "meta_prompt"


class ToolType(str, Enum):
    WEB_SEARCH = "web_search_stub"
    PYTHON_SANDBOX = "python_code_sandbox"
    NL_SQL = "natural_language_sql"
    SELF_REFLECTION = "self_reflection"


__all__ = [
    "AgentType",
    "ToolType",
    "EvalLatestResponse",
    "PromptReviewRequest",
    "PromptReviewResponse",
    "QueryRequest",
    "RerunFailedResponse",
    "StructuredError",
    "ToolStatus",
    "TraceResponse",
]

