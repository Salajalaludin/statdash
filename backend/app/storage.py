import json
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

import pandas as pd

from .config import settings


class SessionExpiredError(KeyError):
    pass


class SessionStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or settings.session_dir).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def validate_id(session_id: str) -> str:
        try:
            parsed = UUID(session_id, version=4)
        except (ValueError, AttributeError) as exc:
            raise KeyError(session_id) from exc
        canonical = str(parsed)
        if canonical != session_id.lower():
            raise KeyError(session_id)
        return canonical

    def _folder(self, session_id: str) -> Path:
        safe_id = self.validate_id(session_id)
        folder = (self.root / safe_id).resolve()
        if folder.parent != self.root:
            raise KeyError(session_id)
        return folder

    def _write_metadata(self, folder: Path, metadata: dict) -> None:
        temporary = folder / "session.json.tmp"
        temporary.write_text(json.dumps(metadata, default=str), encoding="utf-8")
        temporary.replace(folder / "session.json")

    def save(self, session_id: str, frame: pd.DataFrame, profile: dict, *, parsing_options: dict | None = None) -> None:
        folder = self._folder(session_id)
        folder.mkdir(parents=False, exist_ok=False)
        temporary_frame = folder / "data.json.gz.tmp"
        frame.to_json(temporary_frame, orient="table", date_format="iso", compression="gzip")
        temporary_frame.replace(folder / "data.json.gz")
        now = datetime.now(UTC)
        metadata = {
            "session_id": session_id,
            "created_at": now.isoformat(),
            "expires_at": (now + timedelta(minutes=settings.session_minutes)).isoformat(),
            "parsing_options": parsing_options or {},
            "schema_overrides": {},
            "excluded_columns": [],
            "profile": profile,
            "analysis": None,
        }
        self._write_metadata(folder, metadata)

    def _active_metadata(self, session_id: str) -> tuple[Path, dict]:
        folder = self._folder(session_id)
        path = folder / "session.json"
        if not path.is_file():
            raise KeyError(session_id)
        try:
            metadata = json.loads(path.read_text(encoding="utf-8"))
            expires = datetime.fromisoformat(metadata["expires_at"])
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            raise KeyError(session_id) from exc
        if expires <= datetime.now(UTC):
            shutil.rmtree(folder, ignore_errors=True)
            raise SessionExpiredError(session_id)
        return folder, metadata

    def get_frame(self, session_id: str) -> pd.DataFrame:
        folder, _ = self._active_metadata(session_id)
        path = folder / "data.json.gz"
        if not path.is_file():
            raise KeyError(session_id)
        return pd.read_json(path, orient="table", compression="gzip")

    def get_metadata(self, session_id: str) -> dict:
        _, metadata = self._active_metadata(session_id)
        return metadata

    def update(self, session_id: str, **changes) -> dict:
        folder, metadata = self._active_metadata(session_id)
        metadata.update(changes)
        self._write_metadata(folder, metadata)
        return metadata

    def delete(self, session_id: str) -> None:
        folder = self._folder(session_id)
        if not folder.is_dir():
            raise KeyError(session_id)
        shutil.rmtree(folder)

    def cleanup(self) -> int:
        now = datetime.now(UTC)
        removed = 0
        if not self.root.exists():
            return 0
        for path in self.root.iterdir():
            if not path.is_dir():
                continue
            try:
                self.validate_id(path.name)
                metadata = json.loads((path / "session.json").read_text(encoding="utf-8"))
                expires = datetime.fromisoformat(metadata["expires_at"])
                if expires <= now:
                    shutil.rmtree(path)
                    removed += 1
            except (OSError, KeyError, ValueError, json.JSONDecodeError):
                continue
        return removed


store = SessionStore()
