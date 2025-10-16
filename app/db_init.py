"""Initialize database schema for the Telegram worker.

Creates two tables if they don't exist:
- telegram_channels(channel_username...) for channel list
- news for collected messages and media metadata
"""
import os
from datetime import datetime
from models import database, TelegramChannel, News


def init_db():
    database.connect(reuse_if_open=True)
    database.create_tables([TelegramChannel, News])
    # Ensure news.created_at has default for existing rows (handled by model on insert)
    database.close()


if __name__ == '__main__':
    init_db()
    print('DB initialized')
