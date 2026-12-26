import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from template_api.auth import bootstrap_admin_user, hash_password
from template_api.config import settings
from template_api.db import get_session_factory
from template_api.init_db import main as init_db_main
from template_api.main import app
from template_api.user_model import User


def _create_user(
    login: str = "admin",
    password: str | None = "secret",  # noqa: S107
    *,
    is_admin: bool = True,
) -> User:
    session = get_session_factory()()
    try:
        user = User(
            login=login,
            password_hash=hash_password(password) if password else None,
            is_admin=is_admin,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        session.expunge(user)
        return user
    finally:
        session.close()


def test_login_and_me(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "auth_required", True)
    _create_user()
    client = TestClient(app)
    denied = client.get("/api/items")
    assert denied.status_code == 401
    bad = client.post("/api/auth/login", json={"login": "admin", "password": "wrong"})
    assert bad.status_code == 401
    ok = client.post("/api/auth/login", json={"login": "admin", "password": "secret"})
    assert ok.status_code == 200
    body = ok.json()
    assert body["token_type"] == "bearer"  # noqa: S105
    assert body["user"]["login"] == "admin"
    assert body["user"]["is_admin"] is True
    token = body["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["login"] == "admin"


def test_bootstrap_only_on_local(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(settings, "env", "prod")
    monkeypatch.setattr(settings, "bootstrap_login", "admin")
    monkeypatch.setattr(settings, "bootstrap_password", "admin")
    session = get_session_factory()()
    try:
        session.query(User).delete()
        session.commit()
    finally:
        session.close()
    bootstrap_admin_user()
    session = get_session_factory()()
    try:
        count = session.scalar(select(func.count()).select_from(User)) or 0
    finally:
        session.close()
    assert count == 0

    monkeypatch.setattr(settings, "env", "local")
    bootstrap_admin_user()
    session = get_session_factory()()
    try:
        user = session.scalar(select(User).where(User.login == "admin"))
    finally:
        session.close()
    assert user is not None
    assert user.is_admin is True


def test_init_db_cli(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(settings, "env", "local")
    monkeypatch.setattr(settings, "bootstrap_login", "admin")
    monkeypatch.setattr(settings, "bootstrap_password", "admin")
    init_db_main()
    captured = capsys.readouterr()
    assert "Database ready:" in captured.out
