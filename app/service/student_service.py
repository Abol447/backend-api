from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.StudentProfile import StudentProfile as Student
from app.Schema.student import StudentCreate, StudentUpdate
from app.repositories.base import  CRUDBase
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.
from app.exceptions import InternalServerException
# [Cline] Added: InternalServerException import for error handling.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


class StudentService:
    def __init__(self, repo: CRUDBase[Student, StudentCreate, StudentUpdate]):
        self.repo = repo

    def get_student(self, db: Session, student_id: int) -> Optional[Student]:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            return self.repo.get(db, student_id)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get student id=%s", student_id)
            raise InternalServerException(message="failed to get student")
    
    def get_students(self, db: Session) -> List[Student]:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            return self.repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get students")
            raise InternalServerException(message="failed to get students")
    
    def create_student(self, db: Session, student_data: StudentCreate) -> Student:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            student = self.repo.create(db, student_data)
            logger.info("student created id=%s", student.id)
            return student
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to create student")
            raise InternalServerException(message="failed to create student")

    def update_student(self, db: Session, student_id: int, student_data: StudentUpdate) -> Optional[Student]:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            db_student = self.repo.get(db, student_id)
            if not db_student:
                logger.warning("update_student: student id=%s not found", student_id)
                return None
            student = self.repo.update(db, db_student, student_data)
            logger.info("student updated id=%s", student_id)
            return student
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to update student id=%s", student_id)
            raise InternalServerException(message="failed to update student")

    def delete_student(self, db: Session, student_id: int) -> bool:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            db_student = self.repo.get(db, student_id)
            if not db_student:
                logger.warning("delete_student: student id=%s not found", student_id)
                return False
            self.repo.delete(db, db_student)
            logger.info("student deleted id=%s", student_id)
            return True
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete student id=%s", student_id)
            raise InternalServerException(message="failed to delete student")