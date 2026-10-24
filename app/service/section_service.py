import logging

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.exceptions import InternalServerException, NotFoundException
from app.models.section import CourseSection
from app.repositories.base import CRUDBase
from app.Schema.section import CourseSectionCreate, CourseSectionUpdate

logger = logging.getLogger(__name__)


class SectionService:
    def __init__(
        self,
        repo: CRUDBase[CourseSection, CourseSectionCreate, CourseSectionUpdate],
    ):
        self.repo = repo

    def create_section(self, db: Session, data: CourseSectionCreate):
        try:
            sections = self.filter_by_course_id(db=db, course_id=data.course_id)
            data.order_index = max((s.order_index for s in sections), default=-1) + 1
            result = self.repo.create(db, data)
            logger.info("section created id=%s", result.id)
            return result
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to create section")
            raise InternalServerException(message="Failed to create section")

    def get_sections(self, db: Session):
        try:
            return self.repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get sections")
            raise InternalServerException(message="Failed to get sections")

    def get_section(self, db: Session, section_id: int):
        try:
            section = self.repo.get(db, section_id)
            if section is None:
                raise NotFoundException("Section")
            return section
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get section id=%s", section_id)
            raise InternalServerException(message="Failed to get section")

    def update_section(
        self, db: Session, section_id: int, data: CourseSectionUpdate
    ):
        try:
            db_section = self.get_section(db, section_id)
            update_data = data.model_dump(exclude_unset=True)
            result = self.repo.update(db, db_section, update_data)
            logger.info("section updated id=%s", section_id)
            return result
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to update section id=%s", section_id)
            raise InternalServerException(message="Failed to update section")

    def delete_section(self, db: Session, section_id: int):
        try:
            db_section = self.get_section(db, section_id)
            result = self.repo.delete(db, db_section)
            logger.info("section deleted id=%s", section_id)
            return result
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete section id=%s", section_id)
            raise InternalServerException(message="Failed to delete section")

    def filter_by_course_id(self, db: Session, course_id: int):
        try:
            return self.repo.filter_by(db, course_id=course_id)
        except HTTPException:
            raise
        except Exception:
            logger.exception(
                "failed to get sections by course id=%s", course_id
            )
            raise InternalServerException(message="Failed to get sections")