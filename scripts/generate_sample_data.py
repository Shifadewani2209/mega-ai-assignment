import asyncio

from src.db.database import AsyncSessionLocal, init_db
from src.db.seed import seed_database
from src.logging import configure_logging, get_logger

logger = get_logger(__name__)


async def main() -> None:
    configure_logging()
    await init_db()
    async with AsyncSessionLocal() as session:
        await seed_database(session)
    logger.info("sample_data_ready", extra={"event_type": "seed"})


if __name__ == "__main__":
    asyncio.run(main())
