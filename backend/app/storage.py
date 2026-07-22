import json
import shutil
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

import pandas as pd

from .config import settings


class SessionExpiredError(KeyError):
    pass


class SessionStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or settings.session_dir).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self._locks: dict[str, threading.RLock] = {}
        self._locks_guard = threading.Lock()

    def _lock(self, session_id: str) -> threading.RLock:
        safe_id = self.validate_id(session_id)
        with self._locks_guard:
            return self._locks.setdefault(safe_id, threading.RLock())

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
        with NamedTemporaryFile("w", encoding="utf-8", dir=folder, prefix="session.json.", suffix=".tmp", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(metadata, handle, default=str)
            handle.flush()
        try:
            temporary.replace(folder / "session.json")
        finally:
            temporary.unlink(missing_ok=True)

    def save(self, session_id: str, frame: pd.DataFrame, profile: dict, *, parsing_options: dict | None = None) -> None:
        with self._lock(session_id):
            folder = self._folder(session_id)
            folder.mkdir(parents=False, exist_ok=False)
            temporary_frame = folder / f"data.json.gz.{threading.get_ident()}.tmp"
            try:
                frame.to_json(temporary_frame, orient="table", date_format="iso", compression="gzip")
                temporary_frame.replace(folder / "data.json.gz")
                now = datetime.now(UTC)
                expires_at = (now + timedelta(minutes=settings.session_minutes)).isoformat()
                profile["expiresAt"] = expires_at
                metadata = {
                    "session_id": session_id,
                    "created_at": now.isoformat(),
                    "expires_at": expires_at,
                    "parsing_options": parsing_options or {},
                    "schema_overrides": {},
                    "excluded_columns": [],
                    "profile": profile,
                    "analysis": None,
                }
                self._write_metadata(folder, metadata)
            except Exception:
                shutil.rmtree(folder, ignore_errors=True)
                raise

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
        with self._lock(session_id):
            folder, _ = self._active_metadata(session_id)
            path = folder / "data.json.gz"
            if not path.is_file():
                raise KeyError(session_id)
            return pd.read_json(path, orient="table", compression="gzip")

    def get_metadata(self, session_id: str) -> dict:
        with self._lock(session_id):
            _, metadata = self._active_metadata(session_id)
            return metadata

    def update(self, session_id: str, **changes) -> dict:
        with self._lock(session_id):
            folder, metadata = self._active_metadata(session_id)
            metadata.update(changes)
            self._write_metadata(folder, metadata)
            return metadata

    def delete(self, session_id: str) -> None:
        with self._lock(session_id):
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
                with self._lock(path.name):
                    metadata = json.loads((path / "session.json").read_text(encoding="utf-8"))
                    expires = datetime.fromisoformat(metadata["expires_at"])
                    if expires <= now:
                        shutil.rmtree(path)
                        removed += 1
            except (OSError, KeyError, ValueError, json.JSONDecodeError):
                continue
        return removed


store = SessionStore()
