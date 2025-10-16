Telegram worker (app)
=====================

This `app/` directory contains a lightweight worker that:

- reads the list of channels from the `telegram_channels` table
- fetches recent messages from each channel (Telethon)
- stores new messages into the `news` table
- downloads media (photo/video) to `media/` with UUID filenames and stores paths in `media_links`
- stores reaction info (if available) into `reactions` JSONB

Quick start
-----------

1. Ensure `.env` is configured with DB and Telegram credentials.
2. Initialize DB schema:

   python app/db_init.py

3. Install dependencies:

   pip install -r requirements.txt

4. Run worker once (for testing):

   python app/worker.py

Run every hour
--------------

Cron example (runs at minute 0 every hour):

    0 * * * * cd /path/to/repo && /usr/bin/env bash -lc 'export $(grep -v "^#" .env | xargs) && /usr/bin/python3 app/worker.py >> app/worker.log 2>&1'

Systemd timer example: you can create a small service + timer unit to run hourly.

Notes
-----
- The worker currently fetches up to 200 recent messages per channel; adjust `limit` in `app/worker.py` as needed.
- For large numbers of channels consider batching or parallelizing requests.
- Media files are written to `MEDIA_DIR` (default `media/`). Ensure enough disk space.
