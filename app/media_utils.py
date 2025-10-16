import os
import uuid
from pathlib import Path

MEDIA_DIR = Path(os.getenv('MEDIA_DIR', 'media'))
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def save_media_bytes(content_bytes: bytes, ext: str) -> str:
    """Save bytes to MEDIA_DIR with a uuid filename and return relative path."""
    file_id = uuid.uuid4().hex
    filename = f"{file_id}{ext}"
    filepath = MEDIA_DIR / filename
    with open(filepath, 'wb') as f:
        f.write(content_bytes)
    return str(filepath)
