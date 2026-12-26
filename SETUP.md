# Сетап нового проекта из шаблона

Этот файл — короткий чеклист для агента. Полные правила в `AGENTS.md`.

Промпт пользователя обычно такой: «засетапь проект X» / «новый проект X для Y».

## Шаги

1. Прочитай `.template.json`. Если `initialized` уже `true`, не переименовывай повторно без явной просьбы.
2. `powershell -File scripts/init-project.ps1 -Name <slug> -Title "<Title>"`
3. `powershell -File scripts/setup.ps1`
   Если `backend/.env` уже был создан до init, скрипт init его тоже переименует. На всякий случай сверь префикс env с `.env.example`.
4. Перепиши `AGENTS.md` и `README.md` под продукт.
5. Замени пример `items` только когда пользователь описал первую сущность; иначе оставь как рабочий каркас.
6. Проверь:
   - `cd backend; uv run pytest`
   - `cd frontend; npm run qa`
   - логин `admin` / `admin` на http://127.0.0.1:5173/

Не запускай `start.bat` в фоне без нужды: у него отдельные окна. Для проверки API достаточно uvicorn + curl/pytest.

## Плейсхолдеры до init

| Что | Значение |
|-----|----------|
| Python package | `template_api` |
| Env prefix | `TEMPLATE_` |
| DB | `template.db` |
| Token key | `template_auth_token` |
| CLI init | `template-init-db` |
