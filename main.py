import sys
import subprocess
from pathlib import Path
import os
from src.core.config import settings
from sqlalchemy.future import select
import asyncio
from src.db.session import get_async_session
import logging

logger = logging.getLogger(__name__)
sys.path.append(str(Path(__file__).resolve().parent))


async def check_database():
    db_up = False
    while db_up is False:
        try:
            async for session in get_async_session():
                await session.execute(select(1))
                logger.info("Database connection is OK")
                db_up = True
                break
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            logger.info("Retrying in 1 seconds...")
            await asyncio.sleep(1)


def runserver():
    subprocess.run(
        [
            "uvicorn",
            "src.app:app",
            "--host",
            "0.0.0.0",
            "--port",
            f"{settings.APP_PORT}",
            "--timeout-keep-alive",
            "3600",
        ],
        check=True,
    )


def devserver():
    subprocess.run(
        [
            "uvicorn",
            "src.app:app",
            "--host",
            "0.0.0.0",
            "--port",
            f"{settings.APP_PORT}",
            "--reload",
            "--timeout-keep-alive",
            "3600",
        ],
        check=True,
    )


def apply_migrations():
    subprocess.run(
        ["alembic", "upgrade", "head"],
        check=True,
        cwd=str(Path(__file__).resolve().parent),
        env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)},
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        logger.error("Usage: python manage.py [runserver|makemigrations|migrate]")
        sys.exit(1)

    if sys.argv[1] == "runserver":
        if len(sys.argv) == 3 and sys.argv[2] == "--dev":
            devserver()
        else:
            runserver()
    if sys.argv[1] == "makemigrations":
        if len(sys.argv) < 3:
            logger.error("Usage: python manage.py makemigrations [message|init]")
            sys.exit(1)
        if sys.argv[2] == "init":
            subprocess.run(
                [
                    "alembic",
                    "init",
                    "migrations",
                ],
                check=True,
                cwd=str(Path(__file__).resolve().parent),
                env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)},
            )
        else:
            apply_migrations()
            subprocess.run(
                ["alembic", "upgrade", "head"],
                check=True,
                cwd=str(Path(__file__).resolve().parent),
                env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)},
            )
            subprocess.run(
                ["alembic", "revision", "--autogenerate", "-m", sys.argv[2]],
                check=True,
                cwd=str(Path(__file__).resolve().parent),
                env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)},
            )
    elif sys.argv[1] == "migrate":
        apply_migrations()
    elif sys.argv[1] == "checkdb":
        asyncio.run(check_database())
    else:
        logger.error("Unknown command")
        sys.exit(1)
