import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any, Literal

from pydantic import BaseModel, Field

from src.core.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)
FailureState = Literal["timeout", "malformed_input", "empty_result", "execution_error"]


class ToolResult(BaseModel):
    status: Literal["success", "timeout", "malformed_input", "empty_result", "execution_error"]
    output: dict[str, Any] = Field(default_factory=dict)
    latency_ms: float
    retries: int = 0
    accepted: bool = False
    error: str | None = None


class Tool(ABC):
    name: str

    @abstractmethod
    async def _run(self, payload: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    async def run(self, payload: dict[str, Any], *, job_id: str, agent_id: str, accepted: bool = True) -> ToolResult:
        settings = get_settings()
        retries = 0
        started = time.perf_counter()
        last_error: str | None = None
        status: ToolResult | None = None
        for attempt in range(settings.tool_retries + 1):
            try:
                output = await asyncio.wait_for(self._run(payload), timeout=settings.tool_timeout_seconds)
                result_status = "empty_result" if not output else "success"
                status = ToolResult(status=result_status, output=output, latency_ms=(time.perf_counter() - started) * 1000, retries=retries, accepted=accepted)
                break
            except TimeoutError:
                last_error = "tool timed out"
                status = ToolResult(status="timeout", latency_ms=(time.perf_counter() - started) * 1000, retries=retries, accepted=accepted, error=last_error)
            except ValueError as exc:
                last_error = str(exc)
                status = ToolResult(status="malformed_input", latency_ms=(time.perf_counter() - started) * 1000, retries=retries, accepted=accepted, error=last_error)
                break
            except Exception as exc:
                last_error = str(exc)
                status = ToolResult(status="execution_error", latency_ms=(time.perf_counter() - started) * 1000, retries=retries, accepted=accepted, error=last_error)
            retries = attempt + 1
        assert status is not None
        logger.info(
            "tool_call_completed",
            extra={"event_type": "tool_call", "job_id": job_id, "agent_id": agent_id, "latency": status.latency_ms, "tool_name": self.name, "retries": status.retries, "status": status.status},
        )
        return status

