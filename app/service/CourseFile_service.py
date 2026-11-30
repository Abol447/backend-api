from app.models.course_file import  CourseFile
from app.Schema.course_file import CourseFileCreate, CourseUpdate
from app.repositories.base import CRUDBase
from sqlalchemy.orm import Session
from app.exceptions import BadRequestException , InternalServerException
from app.service.storage.local_storage import LocalStorage
from fastapi import HTTPException
from app.dependencies.file_validation import validate_pdf
from app.service.course_publication import mark_published_course_draft
import logging
# [Cline] Added: logging import.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


class CourseFile_service  :

    def __init__(self , repo : CRUDBase):
        self.repo = repo

    def create (self , db : Session , file_data : CourseFileCreate ,  file_url):
        try : 
              if file_url is None : 
                   raise BadRequestException(
                        message="you have to insert file")
              storage = LocalStorage()
              validate_pdf(file_url)
              file_data.file_url = storage.save(file_url , "uploads")
              mark_published_course_draft(db, file_data.course_id)
              result = self.repo.create(db, file_data)
              logger.info("course file created id=%s", result.id)
              return result
        except  HTTPException :
            raise
        except Exception as e  : 
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create course file")
            raise InternalServerException("cant create course_file")

    def get_course_files (self , db:Session ) : 
        try : 
            return self.repo.get_all(db)
        except HTTPException :
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e : 
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get course files")
            raise InternalServerException("cant get course_files")

    def delete_course_file(self, db: Session, CourseFile_id: int):
        try:
            result = self.repo.get(db, CourseFile_id)

            if not result:
                raise BadRequestException(
                    message="course file not found"
                )

            storage = LocalStorage()

            if result.file_url:
                storage.delete(result.file_url)

            mark_published_course_draft(db, result.course_id)
            self.repo.delete(db, CourseFile_id)

            logger.info(
                "course file deleted id=%s",
                CourseFile_id
            )

            return result

        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception(
                "failed to delete course file id=%s",
                CourseFile_id
            )
            raise InternalServerException(
                "cant delete course_file"
            )
            
