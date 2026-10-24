from pathlib import Path
from fastapi import UploadFile
from app.exceptions import BadRequestException
MB = 1024 * 1024


def validate_upload(
    upload: UploadFile,
    *,
    allowed_extensions: set[str],
    allowed_content_types: set[str],
    max_size: int,
    magic: bytes | None = None,
) -> None:
    ext = Path(upload.filename or "").suffix.lower()
    if ext not in allowed_extensions or upload.content_type not in allowed_content_types:
        raise BadRequestException(message="file type is not allowed")

    stream = upload.file
    header = stream.read(len(magic)) if magic else b""
    stream.seek(0, 2)
    size = stream.tell()
    stream.seek(0)  

    if magic and header != magic:
        raise BadRequestException(message="invalid file content")
    if size > max_size:
        raise BadRequestException(message="file is too large")


def validate_pdf(upload: UploadFile, max_size: int = 20 * MB) -> None:
    validate_upload(
        upload,
        allowed_extensions={".pdf"},
        allowed_content_types={"application/pdf"},
        max_size=max_size,
        magic=b"%PDF-",
    )