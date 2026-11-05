import logging
import uuid

from fastapi import BackgroundTasks, HTTPException
from sqlalchemy.orm import Session

from app.exceptions import (
    BadRequestException,
    ForbiddenException,
    InternalServerException,
    NotFoundException,
)
from app.core.storage import private_storage
from app.models.lesson import Lesson
from app.repositories.base import CRUDBase
from app.Schema.lesson import LessonCreate, LessonUpdate
from app.service.accsess_service import AccessService
from app.service.section_service import SectionService
from app.service.storage.local_storage import LocalStorage
from app.service.video_tasks import delete_video_files, encrypt_and_cleanup

logger = logging.getLogger(__name__)


class LessonService:
    def __init__(
        self,
        repo: CRUDBase[Lesson, LessonCreate, LessonUpdate],
        section_service: SectionService,
    ):
        self.repo = repo
        self.section_service = section_service

    @staticmethod
    def _remove_file(storage: LocalStorage, file_url: str | None) -> None:
        if not file_url:
            return
        try:
            storage.delete(file_url)
        except Exception:
            logger.exception("failed to delete file %s", file_url)

    # ---------- ساخت ----------
    def create_lesson(
        self,
        db: Session,
        lesson_data: LessonCreate,
        video,
        background_tasks: BackgroundTasks,
    ):
        raw_url = None
        try:
            if video is None:
                raise BadRequestException(message="video file is required")

            # اول چک فصل، بعد ذخیره‌ی فایل (تا فایل بی‌خود نوشته نشه)
            section = self.section_service.get_section(db, lesson_data.section_id)
            if section is None:
                raise BadRequestException("فصلی با این مشخصات وجود ندارد ")

            raw_url = private_storage.save(video, "raw")

            video_id = uuid.uuid4().hex
            lesson_data.video_id = video_id
            lesson_data.video_status = "processing"
            result = self.repo.create(db, lesson_data)
        except HTTPException:
            db.rollback()
            self._remove_file(private_storage, raw_url)
            raise
        except Exception:
            db.rollback()
            self._remove_file(private_storage, raw_url)
            logger.exception("failed to create lesson")
            raise InternalServerException(message="Failed to create lesson")

        # رمزنگاری فقط بعد از ثبت موفق درس توی دیتابیس
        raw_path = private_storage.path_from_url(raw_url)
        background_tasks.add_task(encrypt_and_cleanup, str(raw_path), video_id)

        logger.info("lesson created id=%s video_id=%s", result.id, video_id)
        return result

    # ---------- خواندن ----------
    def get_lesson(self, db: Session, lesson_id: int):
        try:
            lesson = self.repo.get(db, lesson_id)
            if lesson is None:
                raise NotFoundException("Lesson")
            return lesson
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get lesson id=%s", lesson_id)
            raise InternalServerException(message="Failed to get lesson")

    def get_lessons(self, db: Session):
        try:
            return self.repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get lessons")
            raise InternalServerException(message="Failed to get lessons")

    def filter_by_section_id(self, db: Session, section_id: int):
        try:
            return self.repo.filter_by(db, section_id=section_id)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get lessons by section id=%s", section_id)
            raise InternalServerException(message="Failed to get lessons")

    # ---------- ویرایش ----------
    def update_lesson(
        self,
        db: Session,
        lesson_id: int,
        lesson_data: LessonUpdate,
        video,
        background_tasks: BackgroundTasks,
    ):
        raw_url = None
        new_video_id = None
        try:
            db_lesson = self.get_lesson(db, lesson_id)
            old_video_id = db_lesson.video_id
            update_data = lesson_data.model_dump(exclude_unset=True)

            if video:
                raw_url = private_storage.save(video, "raw")
                new_video_id = uuid.uuid4().hex
                update_data["video_id"] = new_video_id
                update_data["video_status"] = "processing"

            result = self.repo.update(db, db_lesson, update_data)
        except HTTPException:
            db.rollback()
            self._remove_file(private_storage, raw_url)
            raise
        except Exception:
            db.rollback()
            self._remove_file(private_storage, raw_url)
            logger.exception("failed to update lesson id=%s", lesson_id)
            raise InternalServerException(message="Failed to update lesson")

        if new_video_id:
            raw_path = private_storage.path_from_url(raw_url)
            # ویدیوی قدیمی بعد از آماده شدن ویدیوی جدید پاک می‌شه
            background_tasks.add_task(
                encrypt_and_cleanup, str(raw_path), new_video_id, old_video_id
            )

        logger.info("lesson updated id=%s", lesson_id)
        return result

    # ---------- حذف ----------
    def delete_lesson(self, db: Session, lesson_id: int):
        try:
            lesson = self.get_lesson(db, lesson_id)
            video_id = lesson.video_id

            result = self.repo.delete(db, lesson)

            delete_video_files(video_id)

            logger.info("lesson deleted id=%s", lesson_id)
            return result
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete lesson id=%s", lesson_id)
            raise InternalServerException(message="Failed to delete lesson")

    # ---------- دسترسی برای پخش (جایگزین download_lesson) ----------
    def get_playable_lesson(
        self,
        db: Session,
        access_service: AccessService,
        user_id: int,
        lesson_id: int,
        is_admin: bool = False,
    ):
        """درس رو فقط وقتی برمی‌گردونه که کاربر اجازه‌ی دیدنش رو داشته باشه."""
        try:
            lesson = self.get_lesson(db, lesson_id)

            if is_admin or lesson.is_free:
                return lesson

            section = lesson.section
            if section is None:
                raise NotFoundException("Section")

            # آرگومان‌ها با اسم، تا ترتیبشون قاطی نشه
            if not access_service.have_access(
                db, course_id=section.course_id, user_id=user_id
            ):
                raise ForbiddenException()

            return lesson
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to check lesson access id=%s", lesson_id)
            raise InternalServerException(message="Failed to check lesson access")
