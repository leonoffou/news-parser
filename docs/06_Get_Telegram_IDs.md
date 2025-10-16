# Как получить идентификаторы и ключи Telegram

Этот документ объясняет, как получить необходимые идентификаторы и креденшелы для работы с API Telegram: `API_ID`, `API_HASH`, `channel_id` (ID канала), `message_id` (ID сообщения) и `file_id` / как скачивать медиа.

В документе приведены простые примеры с использованием Telethon и альтернативные способы (боты, экспорт).

---

## 1) Получение `API_ID` и `API_HASH`

1. Перейдите на https://my.telegram.org и войдите под своим номером телефона Telegram.
2. Нажмите "API development tools".
3. Создайте новое приложение (app) — вам будет выдан `api_id` и `api_hash`.
4. Скопируйте эти значения и поместите их в `.env` как `TG_API_ID` и `TG_API_HASH`.

Важно: никогда не публикуйте `api_hash` в публичных репозиториях.

---

## 2) Как получить `channel_username` и `channel_id`

1. `channel_username` — это @имя_канала (например, `@kvmalofeev`). Его видно в адресной строке канала.
2. `channel_id` — внутренний числовой идентификатор (целое число). Методы получения:

### Метод A — Telethon (рекомендуется для разработчиков)

Пример: получить id канала по username

```python
from telethon import TelegramClient

api_id = YOUR_API_ID
api_hash = 'YOUR_API_HASH'

client = TelegramClient('session', api_id, api_hash)

async def get_id(username):
    await client.start()
    entity = await client.get_entity(username)
    print('id:', entity.id)

with client:
    client.loop.run_until_complete(get_id('@kvmalofeev'))
```

`entity.id` — это числовой `channel_id`. Обратите внимание, что Telethon вернёт отрицательные id для каналов/чатов в некоторых версиях — нормальное поведение.

### Метод B — через бота `@RawDataBot` (быстро, без кода)

1. Перейдите в `@RawDataBot`, отправьте команду `/start`.
2. Перешлите любое сообщение из канала боту — он пришлёт вам структуру с `chat` и `id` внутри.

### Метод C — через экспорт чата в JSON (Telegram Desktop)

1. В Telegram Desktop: Menu → Export chat history → Choose format (JSON) → Export.
2. В JSON-файле ищите поля `peer_id` / `chat_id`.

---

## 3) Как получить `message_id`

`message_id` — это id сообщения внутри канала. Способы получения:

### Telethon (получение истории и message.id)

```python
from telethon import TelegramClient

client = TelegramClient('session', api_id, api_hash)

async def print_messages(username, limit=20):
    await client.start()
    entity = await client.get_entity(username)
    history = await client.get_messages(entity, limit=limit)
    for m in history:
        print(m.id, m.date, m.message[:80])

with client:
    client.loop.run_until_complete(print_messages('@kvmalofeev', limit=50))
```

`m.id` — это `message_id`.

### Через пересылку в `@RawDataBot` или `@JsonDumpBot`

Перешлите сообщение боту, он вернёт JSON с полями `id` и `chat`.

---

## 4) Как получить `file_id` и скачивать медиа

Telethon позволяет скачивать медиа напрямую, не требуя предварительного file_id. Пример:

```python
from telethon import TelegramClient

async def download_media(username, msg_id):
    await client.start()
    entity = await client.get_entity(username)
    msg = await client.get_messages(entity, ids=msg_id)
    if msg and msg.media:
        path = await client.download_media(msg.media, file='downloads/')
        print('Saved to', path)

with client:
    client.loop.run_until_complete(download_media('@kvmalofeev', 12345))
```

Если нужен `file_id` для других библиотек (например, Bot API), сохраните файл и используйте идентификатор, возвращённый Bot API после загрузки.

---

## 5) Примечания по правам доступа и приватным каналам

- Для публичных каналов достаточно username.
- Для приватных каналов/чатов необходим доступ (вход в них с учётной записью), либо использование бота с правами администратора.
- Telegram API имеет rate limits — при массовом обходе каналов учитывайте ограничения и добавляйте задержки.

---

## 6) Полезные советы

- Храните `API_HASH` и `API_ID` в `.env`, не в коде.
- Для автоматизированных сборщиков используйте сессии Telethon (файл сессии), чтобы не проходить повторный логин.
- Если хотите, я могу добавить внутрь проекта утилиту `app/utils/get_ids.py`, которая запрашивает и заполняет `telegram_channels` (username → channel_id) автоматически.

---

Если хотите — могу автоматически добавить пример-утилиту (`app/get_ids.py`) или встроить авто-импорт в `db_init.py`. Какой вариант предпочитаете? 
