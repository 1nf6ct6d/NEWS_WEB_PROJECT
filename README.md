# Myasnikov Evgeniy  CRUD API

## TL;DR
CRUD API с сущностями: **User**, **News**, **Comment**.

## Требования
- Python 3.10+
- Библиотеки: SQLAlchemy, FastAPI, Alembic, psycopg
- СУБД: Postgres
- Хранение контента как JSONB

## Архитектура
- `app/models.py` — SQLAlchemy модели
- `app/schemas.py` — Pydantic-схемы
- `app/db.py` — подключение к БД
- `app/routers/*.py` — CRUD-ручки
- `alembic/` — миграции

## Проверка
- Проверка curl
- В ответы API: 400 - ошибка валидации, 201 - создано, 404 - не найдено, 403 - запрещено

## Модель данных
Связи:
- Один пользователь может оставить много комментариев.
- Одна новость может содержать много комментариев.
- При удалении новости или пользователя их комментарии удаляются автоматически.

Поля:
Поля модели:
- id — уникальный идентификатор комментария. Присваивается автоматически.
- text — текст комментария, который написал пользователь.
- published_at — дата и время публикации комментария. Устанавливается автоматически в момент создания.
- news_id — ссылка на новость, под которой оставлен комментарий (внешний ключ к таблице news).
- author_id — ссылка на пользователя, который оставил комментарий (внешний ключ к таблице users).

### 1) Запуск Postgres
```PowerShell
docker compose up -d db
```

### 2) Создаём и активируем venv
```PowerShell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

### 3) Миграции
```PowerShell
$env:PYTHONPATH = (Get-Location)
alembic upgrade head
```

### 4) Запуск сервера
```PowerShell
uvicorn app.main:app --reload
```

### Ping
```PowerShell
curl.exe -s http://127.0.0.1:8000/ping
```

### Пользователи
Создаём пользователя:
```PowerShell
curl -s -X POST http://127.0.0.1:8000/users/ -H "Content-Type: application/json" -d '{
  "name": "Zhenya",
  "email": "zhenya52@example.com",
  "is_verified_author": true,
  "avatar_url": null
}'

curl -s -X POST http://127.0.0.1:8000/users/ -H "Content-Type: application/json" -d '{
  "name": "Alexei",
  "email": "alexei69@example.com",
  "is_verified_author": false,
  "avatar_url": null
}'
```

### Список:
```PowerShell
curl.exe -s http://127.0.0.1:8000/users/
```
### Обновляем данные пользователя:
```PowerShell
curl.exe -s -X PATCH http://127.0.0.1:8000/users/1 -H "Content-Type: application/json" -d '{
  "name": "Alice Updated"
}'
```

### Удаляем пользователя:
```PowerShell
curl.exe -i -X DELETE http://127.0.0.1:8000/users/1
```

### Создаём новости
Создать новость:
```PowerShell
curl.exe -s -X POST http://127.0.0.1:8000/news/ -H "Content-Type: application/json" -d '{
  "title": "Breaking",
  "content": {"body":"JSON body"},
  "cover_url": null,
  "author_id": 1
}'
```

### Список новостей:
```PowerShell
curl.exe -s http://127.0.0.1:8000/news/
```

### Обновляем новость:
```PowerShell
curl.exe -s -X PATCH http://127.0.0.1:8000/news/1 -H "Content-Type: application/json" -d '{
  "title": "Breaking Updated"
}'
```

### Удаляем новость:
```PowerShell
curl.exe -i -X DELETE http://127.0.0.1:8000/news/1
```

### Создание комментария
```PowerShell
curl.exe -s -X POST http://127.0.0.1:8000/comments/ -H "Content-Type: application/json" -d '{
  "news_id": 1,
  "author_id": 2,
  "text": "Nice!"
}'
```

### Список комментариев:
```PowerShell
curl.exe -s "http://127.0.0.1:8000/comments/?news_id=1"
```

### Обновляем коммент:
```PowerShell
curl.exe -s -X PATCH http://127.0.0.1:8000/comments/1 -H "Content-Type: application/json" -d '{
  "text": "Edited text"
}'
```

### Удаляем коммент:
```PowerShell
curl.exe -i -X DELETE http://127.0.0.1:8000/comments/1
```

## Генерация новой миграции при изменениях моделей
```PowerShell
alembic revision --autogenerate -m "feat: change models"
alembic upgrade head
```
