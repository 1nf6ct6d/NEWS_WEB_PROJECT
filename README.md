# Myasnikov Evgeniy  Добавить email воркер

## TL;DR
Необходимо добавить моковые уведомления о новых новостях для пользователей по email, используя celery worker
Отправлять сообщения пользователям о новой новости + еженедельный дайджест

## Функциональные требования
- Использовать celery, redis rq
- Реализовать механизм ретраев и backoff
- настроить graceful shutdown
- Реализовать идемпотентность отправляемых сообщений

## Нефункциональные требования
- Поддерживаемая версия Python: 3.10+
- Используемые библиотеки: FastAPI, SQLAlchemy, redis, celery
- Используемая СУБД: Postgres
- Приложение должно корректно стартовать и отвечать на по созданным ручкам без без ошибок.

## Стек
FastAPI 
Celery
Redis
PostgreSQL
JWT

## Установка и запуск

### Создание окружения
```PowerShell
python -m venv .venv
.venv\Scripts\activate      
pip install -r requirements.txt
```

### Запуск базы данных
```PowerShell
docker compose up -d db
```

### Применение миграций
```PowerShell
alembic upgrade head
```

### Запуск приложения
```PowerShell
uvicorn app.main:app --reload
```

### Запуск Celery
#### Worker
```PowerShell
celery -A app.core.celery_app worker --loglevel=info -P solo
```
#### Bear
```PowerShell
celery -A app.core.celery_app beat --loglevel=info
```

#### Тестирование:
Переход в Swagger, регистрация пользователя, логин и получение JWT токена, создание новостей. Логи в notifications.log.
