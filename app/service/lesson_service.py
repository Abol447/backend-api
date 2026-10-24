from app.exceptions import NotFoundException, InternalServerException , ForbiddenException
from app.repositories.base import CRUDBase
from app.models.lesson import Lesson
from app.Schema.lesson import LessonCreate , LessonUpdate , download
from sqlalchemy.orm import Session
from app.service.storage.local_storage import LocalStorage
from fastapi import HTTPException
from app.service.accsess_service import AccessService
import logging
# [Cline] Added: logging import.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.

class LessonService:

    def __init__(self , repo : CRUDBase[Lesson , LessonCreate , LessonUpdate]):
        self.repo = repo

    def create_lesson ( self, db : Session , lesson_data : LessonCreate , video ):
        try :
            storage = LocalStorage() 
            video_url = storage.save(video , "uploads")
            if not video_url:
                raise InternalServerException(message="Failed to save video")
            lesson_data.video_url = video_url
            result = self.repo.create(db , lesson_data)
            logger.info("lesson created id=%s", result.id)
            return result

        except HTTPException:
            raise 

        except  Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create lesson")
            raise InternalServerException(message="Failed to create lesson")
        
    def get_lesson (self , db : Session , lesson_id : int):
        try:
            lesson = self.repo.get(db , lesson_id)
            if not lesson:
                raise NotFoundException(entity="Lesson")
            return lesson

        except HTTPException:
            raise

        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get lesson id=%s", lesson_id)
            raise InternalServerException(message="Failed to get lesson")
        
    def get_lessons (self , db : Session):
        try:
            lessons = self.repo.get_all(db)
            if not lessons:
                raise NotFoundException(detail="No lessons found")
            return lessons

        except HTTPException:
            raise 

        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get lessons")
            raise InternalServerException(message="Failed to get lessons")
    
    def update_lesson (self , db : Session , lesson_id : int , lesson_data : LessonUpdate , video):
        try:
            db_lesson = self.get_lesson(db , lesson_id)
            if not db_lesson:
                raise NotFoundException(entity="Lesson")
            
            update_data = lesson_data.model_dump(exclude_unset=True)
            storage = LocalStorage()

            if video:
                if db_lesson.video_url:
                    storage.delete(db_lesson.video_url)
                update_data["video_url"] = storage.save(video , "uploads")

            return self.repo.update(db , db_lesson , update_data)

        except HTTPException:
            raise 

        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to update lesson id=%s", lesson_id)
            raise InternalServerException(message="Failed to update lesson")
    
    def delete_lesson(self , db: Session , lesson_id : int ):
        try :
            lesson = self.get_lesson(db , lesson_id)
            if not lesson : 
                raise NotFoundException("lesson")
            video_url = lesson.video_url
            if  video_url : 
                storage = LocalStorage()
                try : 
                    storage.delete(video_url)
                except Exception as e:
                    # [Cline] Changed: replaced re-raise-as-500 with rollback + logger.exception.
                    db.rollback()
                    logger.exception("failed to delete lesson video file")
                    raise InternalServerException(message="Failed to delete video")
            result = self.repo.delete(db , lesson)
            logger.info("lesson deleted id=%s", lesson_id)
            return result
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to delete lesson id=%s", lesson_id)
            raise InternalServerException(message="Failed to delete lesson")
    
    def filter_by_section_id (self , db , section_id : int):
        try : 
            return self.repo.filter_by(db , section_id = section_id)
        except HTTPException:
            # [Cline] Added: re-raise known HTTP errors untouched.
            raise
        except Exception as e :
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get lessons by section id=%s", section_id)
            raise InternalServerException(
                message= "failed to get lessons"
            )
    
    def download_lesson(self , db:Session , access_service : AccessService  , user_id , lesson_id : int ):
        try :
            lesson = self.get_lesson(db,lesson_id)
            if not lesson :
                raise NotFoundException(
                    entity= "lesson"
                )
            # [Cline] Changed: replaced print(lesson.section.course_id) with logger.debug (access check kept).
            logger.debug("download_lesson course_id=%s user_id=%s", lesson.section.course_id, user_id)
            access = access_service.have_access(db, user_id , lesson.section.course_id )
            if not access :
                raise ForbiddenException()
            return lesson.video_url

        except HTTPException :
            raise

        except Exception as e :
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to download lesson id=%s", lesson_id)
            raise InternalServerException()
            
            
            


