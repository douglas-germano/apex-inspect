from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from app.core.config import settings


class StorageService:
    def __init__(self) -> None:
        self.root = Path(settings.local_storage_path)
        self.root.mkdir(parents=True, exist_ok=True)

    def save_bytes(self, folder: str, filename: str, content: bytes) -> str:
        safe_name = f"{uuid4().hex}-{filename}"
        target_dir = self.root / folder
        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / safe_name
        path.write_bytes(content)
        return str(path)

    def resolve(self, path: str) -> Path:
        return Path(path)
