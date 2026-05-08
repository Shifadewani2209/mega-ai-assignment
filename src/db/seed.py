from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import EvaluationRun, ExecutionTrace, Job


async def seed_database(session: AsyncSession) -> None:
    existing = (await session.execute(select(Job).where(Job.id == "00000000-0000-0000-0000-000000000001"))).scalar_one_or_none()
    if existing:
        return
    job = Job(
        id="00000000-0000-0000-0000-000000000001",
        prompt="Seed trace: explain multi-agent orchestration",
        status="completed",
        final_answer="Seeded sample answer with routing, retrieval, critique, and synthesis.",
        context={"seed": True, "provenance_data": [{"sentence": "Seeded sample answer.", "source_agent": "synthesis"}]},
    )
    session.add(job)
    session.add(
        ExecutionTrace(
            job_id=job.id,
            event_type="routing_decision",
            agent_id="orchestrator",
            payload={"agents": ["decomposition", "retrieval", "critique", "synthesis"], "reasoning": "Seed data for local exploration."},
        )
    )
    session.add(EvaluationRun(reason="seed", summary={"case_count": 0, "failed_count": 0, "seed": True}))
    await session.commit()

