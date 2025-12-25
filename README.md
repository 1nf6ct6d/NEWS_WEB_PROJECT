
# Пишем тесты

## TL;DR
#### Необходимо добавить тесты в приложение
- Покрыть приложение тестами
- Можно использовать реальную бд, так и моковый словарь
- Покрытие тестами должно быть >= 60%
- Написать один e2e тест с использованием playwrite для базового флоу (создание новости, чтение, редактирование, удаление) через UI

## Техническое задание
#### Функциональные требования
- Использовать pytest, pytest-asyncio, playwrite
- Использовать фикстуру для тестового пользователя

#### Нефункциональные требования
- Поддерживаемая версия Python: 3.10+
- Используемые библиотеки: pytest, pytest-asyncio, playwrite


## Установка

### 1) Создать и активировать venv
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
### 2) Поставить зависимости
```powershell
pip install -r requirements.txt
```

### 3) Playwright
```powershell
python -m playwright install
```

## Запуск тестов

### UNIT
```powershell
pytest -v -m "not e2e"
```

### Проверка покрытия
```powershell
pytest -m "not e2e" --cov=app --cov-report=term-missing --cov-report=html --cov-fail-under=60
```

### E2E
```powershell
pytest -m e2e -v
```

# Результат
**Все скриншоты тестов прикреплены к PR и к ответу на LMS**