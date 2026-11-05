import logging

from fastapi import UploadFile

from app.exceptions import BadRequestException
from app.service.storage.local_storage import LocalStorage
from app.dependencies.Svg_sanitizer import MAX_BYTES, SvgError, sanitize_svg

logger = logging.getLogger(__name__)

# آیکون‌ها عمومی‌ان (عکس‌های ساده‌ی سایت)، ولی فقط SVG پاک‌شده‌ی خودمون توشه
icon_storage = LocalStorage(
    base_path="static/uploads",
    base_url="/static/uploads",
    allowed_ext={"svg"},
    max_size_mb=1,
)

ICON_FOLDER = "categories"


def read_svg_upload(upload: UploadFile) -> bytes:
    name = (upload.filename or "").lower()
    if not name.endswith(".svg"):
        raise BadRequestException("فقط فایل SVG مجاز است")
    data = upload.file.read(MAX_BYTES + 1)  # بیشتر از سقف نمی‌خونه
    if len(data) > MAX_BYTES:
        raise BadRequestException("حجم فایل SVG بیشتر از ۲۵۶ کیلوبایت است")
    return data


def prepare_icon(upload: UploadFile | None) -> bytes | None:
    if upload is None or not upload.filename:
        return None
    try:
        return sanitize_svg(read_svg_upload(upload))
    except SvgError:
        raise BadRequestException("فایل SVG معتبر نیست")


def store_icon(clean_svg: bytes) -> str:
    return icon_storage.save_bytes(clean_svg, ICON_FOLDER, "svg")


def remove_icon(url: str | None) -> None:
    """پاک کردن فایل آیکون. خطاش نباید عملیات اصلی رو خراب کنه."""
    if not url:
        return
    try:
        icon_storage.delete(url)
    except Exception:
        logger.exception("failed to delete icon file %s", url)
