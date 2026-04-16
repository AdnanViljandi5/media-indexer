from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import re
from uuid import uuid4

from src.db import BASE_DIR


UPLOADS_DIR = BASE_DIR / "uploads"


@dataclass(frozen=True)
class StoredFileMetadata:
    file_path: str
    storage_provider: str
    storage_path: str
    external_file_id: str | None
    web_url: str | None


class StorageService(ABC):
    """Abstraction point for file storage integrations."""

    @abstractmethod
    def save_file(self, file_name: str, content: bytes) -> StoredFileMetadata:
        """Save a file and return normalized storage metadata."""


class LocalStorageService(StorageService):
    """Local file-system storage for prototype use."""

    def __init__(self, uploads_dir: Path = UPLOADS_DIR) -> None:
        self.uploads_dir = uploads_dir

    def save_file(self, file_name: str, content: bytes) -> StoredFileMetadata:
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

        saved_path = self.uploads_dir / self._build_storage_name(file_name)
        saved_path.write_bytes(content)

        return StoredFileMetadata(
            file_path=str(saved_path),
            storage_provider="local",
            storage_path=str(saved_path),
            external_file_id=None,
            web_url=None,
        )

    def _build_storage_name(self, file_name: str) -> str:
        original_name = Path(file_name).name or "uploaded_file"
        stem = Path(original_name).stem or "uploaded_file"
        suffix = Path(original_name).suffix

        safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._-")
        if not safe_stem:
            safe_stem = "uploaded_file"

        return f"{safe_stem}_{uuid4().hex[:8]}{suffix}"
