import logging
import re
import shutil
from pathlib import Path

from app.core.database import SessionLocal
from app.models.lesson import Lesson
from app.service.encrypt import KEYS_DIR, VIDEOS_DIR, encrypt_video

logger = logging.getLogger(__name__)

VIDEO_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def delete_video_files(video_id: str | None) -> None:
    """پاک کردن تکه‌های رمزشده و کلید یک ویدیو."""
    if not video_id or not VIDEO_ID_RE.match(video_id):
        return
    try:
        shutil.rmtree(VIDEOS_DIR / video_id, ignore_errors=True)
        for suffix in (".key", ".keyinfo"):
            (KEYS_DIR / f"{video_id}{suffix}").unlink(missing_ok=True)
    except Exception:
        logger.exception("failed to delete video files video_id=%s", video_id)


def _set_status(video_id: str, status: str) -> bool:
    """وضعیت درس رو عوض می‌کنه. اگه درسی با این video_id نبود False برمی‌گردونه."""
    db = SessionLocal()
    try:
        lesson = db.query(Lesson).filter(Lesson.video_id == video_id).first()
        if lesson is None:
            return False
        lesson.video_status = status
        db.commit()
        return True
    except Exception:
        db.rollback()
        logger.exception("failed to set status video_id=%s", video_id)
        return False
    finally:
        db.close()


def encrypt_and_cleanup(
    raw_path: str, video_id: str, old_video_id: str | None = None
) -> None:
    try:
        encrypt_video(raw_path, video_id)
    except Exception:
        logger.exception("encrypt failed video_id=%s", video_id)
        delete_video_files(video_id)  # خروجی ناقص
        _set_status(video_id, "failed")
        return  # فایل خام می‌مونه برای تلاش دوباره

    if not _set_status(video_id, "ready"):
        # درس توی این فاصله حذف شده، پس خروجی بی‌صاحبه
        delete_video_files(video_id)
    elif old_video_id:
        # ویدیوی جدید آماده شد، قدیمی دیگه لازم نیست
        delete_video_files(old_video_id)

    Path(raw_path).unlink(missing_ok=True)
