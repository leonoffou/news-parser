"""Hourly worker: fetches new messages from channels and stores them in DB.

Behavior:
- Reads channel list from `telegram_channels` table.
- For each channel, fetches recent messages (using Telethon GetHistory).
- If message (channel_id, message_id) not in `news`, inserts it.
- Downloads media (photo/video) if present, saves to `MEDIA_DIR` by uuid, stores paths in `media_links` JSON.
- Stores reactions if available in `reactions` JSONB column (Telethon supports reactions in recent API versions).

Run guide (example): export env or source .env and run periodically (cron/systemd timer).
"""

import asyncio
import json
import os
from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.tl.functions.messages import GetHistoryRequest
from telethon.tl.types import PeerChannel
from pathlib import Path
from datetime import datetime
from media_utils import save_media_bytes
from models import database, TelegramChannel, News

load_dotenv()

API_ID = os.getenv('TG_API_ID')
API_HASH = os.getenv('TG_API_HASH')
SESSION_DIR = os.getenv('SESSION_DIR', '/workspace/session')
Path(SESSION_DIR).mkdir(parents=True, exist_ok=True)


def fetch_channels():
    database.connect(reuse_if_open=True)
    rows = [c.channel_username for c in TelegramChannel.select()]
    database.close()
    return rows


async def process_channel(client, channel_username):
    try:
        entity = await client.get_entity(channel_username)
        channel_id = entity.id
        channel_name = getattr(entity, 'title', None)
    except Exception as e:
        print(f'Error getting entity for {channel_username}: {e}')
        return

    # fetch recent history; limit can be tuned
    history = await client(GetHistoryRequest(peer=PeerChannel(channel_id), limit=200, offset_id=0, max_id=0, min_id=0, add_offset=0, hash=0))
    messages = history.messages if hasattr(history, 'messages') else []

    for msg in messages:
        if not getattr(msg, 'message', None) and not getattr(msg, 'media', None):
            continue

        message_id = msg.id
        # check uniqueness via model
        database.connect(reuse_if_open=True)
        exists = News.select().where((News.channel_id == channel_id) & (News.message_id == message_id)).exists()
        if exists:
            database.close()
            continue

        # gather fields
        text = getattr(msg, 'message', None)
        time = getattr(msg, 'date', None)
        views = getattr(msg, 'views', 0)
        reposts = getattr(msg, 'forwards', 0)

        # reactions: Telethon stores reactions in msg.reactions (if available). We'll attempt to serialize it.
        reactions = None
        if hasattr(msg, 'reactions') and msg.reactions is not None:
            try:
                reactions = json.loads(str(msg.reactions)) if not isinstance(msg.reactions, dict) else msg.reactions
            except Exception:
                reactions = str(msg.reactions)

        media_links = []
        if getattr(msg, 'media', None):
            try:
                # download media bytes
                file = await client.download_media(msg.media, file=bytes)
                # attempt to infer extension from mime or attributes
                ext = ''
                mime = getattr(msg.media, 'mime_type', None)
                if mime and '/' in mime:
                    ext = '.' + mime.split('/')[-1]
                # fallback to .bin
                if not ext:
                    ext = '.bin'
                saved = save_media_bytes(file, ext)
                media_links.append(saved)
            except Exception as e:
                print(f'Failed to download media for {channel_username}:{message_id} -> {e}')

        # insert row
        try:
            News.create(
                channel_id=channel_id,
                channel_username=channel_username,
                message_id=message_id,
                time=time,
                message=text,
                views=views,
                reposts=reposts,
                reactions=reactions if reactions is not None else None,
                media_links=media_links if media_links else None,
                created_at=datetime.utcnow()
            )
        except Exception as e:
            print(f'Error inserting news for {channel_username}:{message_id} -> {e}')
        finally:
            database.close()


async def collect_once():
    """Async collection run: connects client and processes all channels once."""
    if API_ID is None or API_HASH is None:
        raise RuntimeError('TG_API_ID and TG_API_HASH must be set')

    channels = fetch_channels()
    session_path = str(Path(SESSION_DIR) / 'worker_session')
    client = TelegramClient(session_path, int(API_ID), API_HASH)

    async with client:
        for ch in channels:
            try:
                await process_channel(client, ch)
            except Exception as e:
                print(f'Error processing channel {ch}: {e}')


def run_once():
    """Synchronous wrapper for running the async collector once.

    This is convenient for calling from a scheduler (APScheduler) or from the
    docker entrypoint script.
    """
    try:
        asyncio.run(collect_once())
    except Exception as e:
        print(f'run_once failed: {e}')


if __name__ == '__main__':
    run_once()
