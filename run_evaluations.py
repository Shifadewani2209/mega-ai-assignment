"""Script to run the evaluation harness."""

import asyncio
from src.core.orchestration import AgentOrchestrator
from src.evaluation.harness import EvaluationHarness
from src.db.database import init_db, AsyncSessionLocal
from src.logging import configure_logging, get_logger

logger = get_logger(__name__)


async def main():
    """Run evaluations."""
    configure_logging()
    await init_db()

    orchestrator = AgentOrchestrator()
    harness = EvaluationHarness(orchestrator)

    async with AsyncSessionLocal() as db:
        run_id = await harness.run_evaluation(db)
        logger.info(f"Evaluation run completed: {run_id}")


if __name__ == "__main__":
    asyncio.run(main())
