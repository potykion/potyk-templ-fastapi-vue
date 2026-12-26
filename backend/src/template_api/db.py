from collections.abc import Iterator
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from template_api.config import settings

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ALEMBIC_INI = _BACKEND_DIR / "alembic.ini"


class Base(DeclarativeBase):
    pass


_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def _sqlite_path_from_url(url: str) -> Path | None:
    prefix = "sqlite:///"
    if not url.startswith(prefix):
        return None
    raw = url.removeprefix(prefix)
    if raw == ":memory:" or raw.startswith(":memory:"):
        return None
    return Path(raw)


def _create_engine(url: str) -> Engine:
    connect_args: dict[str, object] = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
        db_path = _sqlite_path_from_url(url)
        if db_path is not None:
            db_path.parent.mkdir(parents=True, exist_ok=True)

    engine = create_engine(url, connect_args=connect_args, future=True)

    if url.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def _set_sqlite_pragma(dbapi_connection: object, _connection_record: object) -> None:
            cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def get_engine() -> Engine:
    global _engine, _session_factory
    if _engine is None:
        url = settings.database_url
        if not url:
            raise RuntimeError("TEMPLATE_DATABASE_URL / database path is not configured")
        _engine = _create_engine(url)
        _session_factory = sessionmaker(bind=_engine, autoflush=False, autocommit=False)
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    get_engine()
    if _session_factory is None:
        raise RuntimeError("SQLAlchemy session factory is not initialized")
    return _session_factory


def reset_engine(database_url: str | None = None) -> None:
    """Dispose engine so the next call picks up a (possibly new) database URL."""
    global _engine, _session_factory
    if database_url is not None:
        settings.database_url = database_url
        if database_url.startswith("sqlite:///"):
            raw = database_url.removeprefix("sqlite:///")
            settings.database_path = None if raw.startswith(":memory:") else Path(raw)
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _session_factory = None


def _alembic_config(database_url: str) -> Config:
    if not _ALEMBIC_INI.is_file():
        raise RuntimeError(f"alembic.ini not found: {_ALEMBIC_INI}")
    cfg = Config(str(_ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", database_url)
    return cfg


def run_migrations() -> None:
    """Apply Alembic migrations to head.

    Если БД уже создали через старый create_all (есть users, нет alembic_version) —
    один раз stamp'аем 0001_create_users и дальше upgrade до head.
    """
    import template_api.item_model  # noqa: F401
    import template_api.user_model  # noqa: F401

    url = settings.database_url
    if not url:
        raise RuntimeError("TEMPLATE_DATABASE_URL / database path is not configured")

    engine = get_engine()
    table_names = set(inspect(engine).get_table_names())
    cfg = _alembic_config(url)

    if "users" in table_names and "alembic_version" not in table_names:
        command.stamp(cfg, "0001_create_users")

    command.upgrade(cfg, "head")


def init_db() -> None:
    """Совместимость для тестов/старта: прогон миграций до head."""
    run_migrations()


def get_db() -> Iterator[Session]:
    session = get_session_factory()()
    try:
        yield session
    finally:
        session.close()
