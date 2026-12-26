from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import inspect

from template_api.config import settings
from template_api.db import get_engine, reset_engine, run_migrations

_BACKEND_DIR = Path(__file__).resolve().parents[1]
_ALEMBIC_INI = _BACKEND_DIR / "alembic.ini"


def _alembic_head() -> str:
    cfg = Config(str(_ALEMBIC_INI))
    heads = ScriptDirectory.from_config(cfg).get_heads()
    assert len(heads) == 1, f"expected single alembic head, got {heads}"
    return heads[0]


def test_migrations_create_all_tables_on_fresh_db(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_path = tmp_path / "fresh.db"
    url = f"sqlite:///{db_path.as_posix()}"
    monkeypatch.setattr(settings, "database_url", url)
    monkeypatch.setattr(settings, "database_path", db_path)
    reset_engine(url)
    run_migrations()
    engine = get_engine()
    names = set(inspect(engine).get_table_names())
    assert "users" in names
    assert "items" in names
    assert "alembic_version" in names
    user_cols = {col["name"] for col in inspect(engine).get_columns("users")}
    assert "is_admin" in user_cols
    item_cols = {col["name"] for col in inspect(engine).get_columns("items")}
    assert "user_id" in item_cols
    assert "title" in item_cols
    assert _alembic_head() == "0002_create_items"
