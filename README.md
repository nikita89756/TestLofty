# RSS Telegram Bot

Telegram-бот для мониторинга RSS-лент.

## Кратко

- Многопользовательская система — каждый пользователь видит только свои ленты.
- Асинхронный парсинг нескольких RSS-потоков одновременно.

## Ключевые возможности

- Подписка/отписка на RSS через Telegram-команды.
- Хранение уже отправлённых публикаций (SQLite).
- Отправка уведомлений пользователям через Telegram.

## Требования

- Python 3.10+
- Зависимости перечислены в `requirements.txt`
- Docker и Docker Compose для контейнерного запуска

## Быстрый старт

Локально:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

С Docker:

```bash
docker compose up --build
```

## Команды бота

- `/start` — помощь и информация
- `/add <URL>` — подписаться на ленту
- `/list` — список моих подписок
- `/remove <URL>` — удалить подписку

## Структура проекта

- `main.py` — точка входа приложения
- `config.py` — конфигурации и переменные окружения
- `core/` — бизнес-логика и интерфейсы
    - `interfaces.py` — контракты и абстракции
    - `schemas.py` — DTO и валидация данных
    - `use_cases.py` — реализация сценариев использования
- `infrastructure/` — реализации внешних зависимостей
    - `parser.py` — парсер RSS
    - `storage.py` — слой хранения (SQLite и т.д.)
    - `notifier.py` — отправка уведомлений (Telegram)
- `data/` — директория для БД и временных данных

## Как это работает (кратко)

1. Парсер считывает RSS и формирует сущности публикаций.
2. По каждой публикации считается SHA-256 и проверяется в хранилище.
3. Новые публикации сохраняются и отправляются подписчикам.

## Диаграмма взаимодействия

Ниже — упрощённая диаграмма последовательного взаимодействия основных компонентов (Mermaid):

```mermaid
sequenceDiagram
    participant User as Пользователь
    participant Bot as Бот (Telegram)
    participant UseCases as Use Cases
    participant Parser as Парсер RSS
    participant Storage as Хранилище
    participant Notifier as Notifier

    User->>Bot: /add <URL>
    Bot->>UseCases: validate & save subscription
    UseCases->>Parser: request fetch
    Parser->>Storage: check SHA-256 и сохранить посты
    Storage->>UseCases: новые посты
    UseCases->>Notifier: отправить сообщения
    Notifier->>User: уведомление
```

