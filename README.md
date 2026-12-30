# potyk-templ-fastapi-vue

Клонируемый шаблон веб-приложения на стеке `62tattoo-web`: FastAPI + Vue 3 + PrimeVue, SQLite, JWT, OpenAPI-клиент, Windows-сетап и QA.

После клона можно сразу попросить агента: **«засетапь новый проект `<имя>`»**.

## Как сделать новый проект

1. Скопируй или клонируй эту папку в новый каталог.
2. Открой её в Cursor и напиши агенту имя и цель продукта.
3. Агент сам переименует шаблон (`scripts/init-project.ps1`), поставит зависимости и перепишет `AGENTS.md` под продукт.

Вручную:

```powershell
powershell -File scripts/init-project.ps1 -Name my-app-web -Title "My App"
powershell -File scripts/setup.ps1
.\start.bat
```

Локальный вход: **`admin` / `admin`**.

## Быстрый старт шаблона (Windows)

```powershell
.\setup-tools.bat
.\setup-deps.bat
.\start.bat
```

`setup-tools.bat` ставит Node.js LTS (≥22) и uv. Python 3.14 подтягивается через uv.

- UI: http://127.0.0.1:5173/
- API docs: http://127.0.0.1:8000/docs

Вручную:

```powershell
# терминал 1
cd backend
uv run uvicorn template_api.main:app --reload --host 127.0.0.1 --port 8000

# терминал 2
cd frontend
npm run dev
```

## Стек

| Часть | Технологии |
|-------|------------|
| Backend | Python 3.14, uv, FastAPI, Uvicorn, Pydantic, SQLAlchemy 2, SQLite, Alembic, JWT |
| Frontend | Vite, TypeScript, Vue 3, PrimeVue 4, Pinia, openapi-ts |
| QA | ruff, mypy, pytest, pip-audit, Biome, vue-tsc, Vitest, lefthook, GitHub Actions |

## Полезные команды

```powershell
# backend QA
cd backend
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest

# frontend QA
cd frontend
npm run qa

# после изменения API
cd frontend
npm run openapi:sync
```

## Что уже есть в шаблоне

- Логин/пароль, JWT, bootstrap `admin`/`admin` только при `TEMPLATE_ENV=local`
- Пример CRUD `/api/items` + страница «Записи» — образец, который потом заменяют доменной моделью
- Миграции Alembic, тесты, generated API client
- Скрипты `setup-tools.bat` / `setup-deps.bat` / `start.bat`

Пример `items` можно удалить, когда появится своя сущность. Паттерн тот же: ORM → schemas → service → route → Pinia store → Vue page.

## Структура

```
backend/src/template_api/   # FastAPI app
backend/alembic/            # миграции
backend/tests/
frontend/src/views/         # страницы
frontend/src/stores/        # Pinia
frontend/src/api/           # generated openapi-ts (не править руками)
scripts/init-project.ps1    # переименование шаблона под новый проект
scripts/setup.ps1           # зависимости без pause (для агента)
setup-tools.bat
setup-deps.bat
start.bat
```
