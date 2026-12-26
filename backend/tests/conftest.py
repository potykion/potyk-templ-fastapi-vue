import shutil
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest

from template_api.config import settings
from template_api.db import get_session_factory, reset_engine, run_migrations
from template_api.user_model import User


@pytest.fixture(scope="session")
def _migrated_db_template(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Path]:
    """Один раз alembic upgrade head (+ seed user) → файл для копирования в каждый тест."""
    template = tmp_path_factory.mktemp("db_template") / "template.db"
    url = f"sqlite:///{template.as_posix()}"
    reset_engine(url)
    run_migrations()

    session = get_session_factory()()
    try:
        session.add(
            User(
                id=1,
                login="__test__",
                password_hash=None,
                is_active=True,
                is_admin=False,
                created_at=datetime.now(UTC),
            )
        )
        session.commit()
    finally:
        session.close()

    # Снять все соединения с шаблоном, иначе copy на Windows может упереться в lock
    reset_engine()
    yield template


@pytest.fixture(autouse=True)
def _configure_test_db(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    _migrated_db_template: Path,
) -> None:
    db_path = tmp_path / "test.db"
    shutil.copy2(_migrated_db_template, db_path)
    url = f"sqlite:///{db_path.as_posix()}"
    monkeypatch.setattr(settings, "database_url", url)
    monkeypatch.setattr(settings, "jwt_secret", "test-secret-at-least-32-bytes-long!!")
    monkeypatch.setattr(settings, "auth_required", False)
    monkeypatch.setattr(settings, "bootstrap_login", "")
    monkeypatch.setattr(settings, "bootstrap_password", "")
    reset_engine(url)
