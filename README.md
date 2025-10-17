# Myasnikov Evgeniy  Настройка авторизации через GitHub

## TL;DR
У созданного API из предыдущего модуля необходимо настроить авторизацию
Необходимо закрыть все ручки
Необходимо поддержать авторизацию через GitHub OAuth
Пользователь может редактировать только свои новости и комментарии
Необходимо поддержать флаг "верифицирован ли как автор" при попытке создать новость, добавить флаг для админов, которые могу выполнять все операции.

## Требования
- Поддерживаемая версия Python: 3.10+
- Используемые библиотеки: FastAPI, SQLAlchemy, Alembic, fastapi_sso, argon2
- Используемая СУБД: Postgres
- Приложение должно корректно стартовать и отвечать на по созданным ручкам без без ошибок.

## Установка и запуск
### Клонирование репозитория
```PowerShell
git clone https://github.com/<username>/lab2_fastapi_crud.git
cd lab2_fastapi_crud
```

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

## Swagger UI
### Регистрация
```json
{
  "email": "user1@test.com",
  "password": "pass123",
  "name": "User1"
}
```

### Логин
```json
{
  "email": "user1@test.com",
  "password": "pass123"
}
```

## Структура БД
- users
- news
- comments
- refresh_sessions
- alembic_version
