import asyncio

from src.core.logging import configure_logging, get_logger
from src.db.session import init_database
from src.evaluation.runner import EvaluationRunner

logger = get_logger(__name__)


async def main() -> None:
    configure_logging()
    await init_database()
    logger.info("worker_started", extra={"event_type": "worker"})
    runner = EvaluationRunner()
    while True:
        await runner.run_once(reason="scheduled_worker")
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())

