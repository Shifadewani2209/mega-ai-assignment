from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import ExecutionTrace


class TraceRecorder:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def record(self, job_id: str, event_type: str, payload: dict[str, Any], agent_id: str | None = None) -> None:
        self.session.add(ExecutionTrace(job_id=job_id, event_type=event_type, agent_id=agent_id, payload=payload))
        await self.session.flush()

    async def list_events(self, job_id: str) -> list[ExecutionTrace]:
        result = await self.session.execute(select(ExecutionTrace).where(ExecutionTrace.job_id == job_id).order_by(ExecutionTrace.created_at))
        return list(result.scalars())

