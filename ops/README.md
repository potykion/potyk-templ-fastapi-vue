# Prod ops

Шаблон оставляет деплой на потом: после `init-project` добавь Caddy/systemd/CI deploy под конкретный хост.

Ориентир стека продакшена — `62tattoo-web`:

- uvicorn на localhost
- Caddy: `/api` → backend, SPA из `frontend/dist`
- systemd unit для API
- `TEMPLATE_ENV=prod`, свой `TEMPLATE_JWT_SECRET`
- bootstrap admin на prod выключен

Пока деплой не настроен, CI гоняет только QA и сборку фронта.
