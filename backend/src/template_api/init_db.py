"""Инициализация локальной БД: миграции до head + bootstrap-пользователь.

При `TEMPLATE_ENV=local` на пустой базе создаётся пользователь из
`TEMPLATE_BOOTSTRAP_LOGIN` / `TEMPLATE_BOOTSTRAP_PASSWORD` (дефолт `admin` / `admin`).
На `prod` (дефолт env) bootstrap пропускается.
Повторный запуск безопасен: миграции идемпотентны, существующий users не трогается.

Запуск: `uv run template-init-db` (setup-deps.bat вызывает сам).
"""

from template_api.auth import bootstrap_admin_user
from template_api.config import settings
from template_api.db import run_migrations


def main() -> None:
    run_migrations()
    bootstrap_admin_user()
    if settings.env == "local" and settings.bootstrap_login and settings.bootstrap_password:
        login = settings.bootstrap_login
    else:
        login = f"(skipped, env={settings.env})"
    print(f"Database ready: {settings.database_path} (bootstrap login: {login})")


if __name__ == "__main__":
    main()
