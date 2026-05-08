"""Initialize the application and database."""

import asyncio
from src.db.database import init_db, close_db
from src.logging import configure_logging, get_logger

logger = get_logger(__name__)


async def main():
    """Initialize the application."""
    configure_logging()

    logger.info("Initializing database schema...")
    await init_db()
    logger.info("Database schema initialized successfully")

    logger.info("Creating indexes...")
    # Indexes are created with the schema
    logger.info("Indexes created")

    logger.info("Application initialization complete")
    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
