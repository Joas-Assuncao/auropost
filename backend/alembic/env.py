import asyncio
import os
import sys
from logging.config import fileConfig

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy.pool import NullPool

import src.infra.database.models.legacy  # noqa: F401 — efeito colateral: registra todos os models no Base.metadata
from alembic import context
from src.infra.database.models.legacy.base import Base

# Windows: ProactorEventLoop não é compatível com psycopg async.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

load_dotenv()

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

# DATABASE_URL sobrescreve a URL do alembic.ini em todos os ambientes.
# Neon fornece "postgresql://" — convertemos para "postgresql+psycopg://" (psycopg v3 async).
_database_url = os.environ.get("DATABASE_URL")
if _database_url:
    if _database_url.startswith("postgresql://"):
        _database_url = "postgresql+psycopg://" + _database_url[len("postgresql://"):]
    elif _database_url.startswith("postgres://"):
        _database_url = "postgresql+psycopg://" + _database_url[len("postgres://"):]
    config.set_main_option("sqlalchemy.url", _database_url)


def run_migrations_offline() -> None:
    """Gera SQL sem abrir conexão (útil para review de migrations)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Executa migrations via conexão async."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
