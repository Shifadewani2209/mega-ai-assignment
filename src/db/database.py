from src.db.session import SessionLocal as AsyncSessionLocal
from src.db.session import engine
from src.db.session import get_session as get_db
from src.db.session import init_database as init_db


async def drop_db() -> None:
    raise RuntimeError("drop_db is intentionally disabled for the production scaffold")


async def close_db() -> None:
    await engine.dispose()


__all__ = ["AsyncSessionLocal", "get_db", "init_db", "drop_db", "close_db"]
