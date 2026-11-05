import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile


class LocalStorage:

    def __init__(
        self,
        base_path: str = "static/uploads",
        base_url: str = "/static/uploads",
        allowed_ext: set[str] | None = None,
        max_size_mb: int = 10,
    ):
        self.base_path = Path(base_path).resolve()
        self.base_url = base_url.rstrip("/")
        self.allowed_ext = allowed_ext or {"jpg", "jpeg", "png", "webp"}
        self.max_size = max_size_mb * 1024 * 1024

    def _safe_path(self, *parts: str) -> Path:
        path = self.base_path.joinpath(*parts).resolve()
        if not path.is_relative_to(self.base_path):
            raise HTTPException(400, "Invalid path")
        return path

    def save(self, file: UploadFile, folder: str) -> str:

        ext = ""
        if file.filename and "." in file.filename:
            ext = file.filename.rsplit(".", 1)[-1].lower()

        if ext not in self.allowed_ext:
            raise HTTPException(400, f"File type .{ext} not allowed")

        unique_name = f"{uuid.uuid4()}.{ext}"

        save_dir = self._safe_path(folder)
        save_dir.mkdir(parents=True, exist_ok=True)

        file_path = save_dir / unique_name

        written = 0
        try:
            with open(file_path, "wb") as buffer:
                while chunk := file.file.read(1024 * 1024):
                    written += len(chunk)
                    if written > self.max_size:
                        raise HTTPException(413, "File too large")
                    buffer.write(chunk)
        except Exception:
            file_path.unlink(missing_ok=True)
            raise

        return f"{self.base_url}/{folder}/{unique_name}"

    def save_bytes(self, data: bytes, folder: str, ext: str) -> str:
        """ذخیره‌ی داده‌ی آماده (مثلاً SVG پاک‌شده) به‌جای UploadFile."""
        ext = ext.lower().lstrip(".")
        if ext not in self.allowed_ext:
            raise HTTPException(400, f"File type .{ext} not allowed")
        if len(data) > self.max_size:
            raise HTTPException(413, "File too large")

        save_dir = self._safe_path(folder)
        save_dir.mkdir(parents=True, exist_ok=True)

        unique_name = f"{uuid.uuid4()}.{ext}"
        (save_dir / unique_name).write_bytes(data)

        return f"{self.base_url}/{folder}/{unique_name}"

    def path_from_url(self, file_url: str) -> Path:
        if not file_url.startswith(self.base_url + "/"):
            raise HTTPException(400, "Invalid url")
        relative = file_url[len(self.base_url) + 1 :]
        return self._safe_path(relative)

    def delete(self, file_url: str) -> bool:

        try:
            file_path = self.path_from_url(file_url)
        except HTTPException:
            return False

        if file_path.is_file():
            file_path.unlink()
            return True

        return False
