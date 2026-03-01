# DNS-like Shop Backend (study project)

Простой учебный бэкенд интернет-магазина на FastAPI + Poetry.

## Запуск

1. Установить зависимости:

```bash
poetry install
```

2. Создать `.env` из примера и указать `SECRET_KEY`:

```bash
copy .env.example .env
```

3. Запустить сервер:

```bash
poetry run uvicorn app.main:app --reload
```

## Что есть

- `GET /health`
- Auth: `POST /register`, `POST /login`, `GET /me`
- Categories: `POST /categories`, `GET /categories`, `GET /categories/{id}`
- Products: `POST /products`, `GET /products`, `GET /products/{id}`
- Cart: `POST /cart/add`, `GET /cart`, `DELETE /cart/{item_id}`
- Orders: `POST /orders/checkout`, `GET /orders`, `GET /orders/{id}`

База: SQLite (`shop.db` рядом с проектом).
