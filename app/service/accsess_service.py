from app.models.course_access import CourseAccess
from app.repositories.base import CRUDBase
from app.Schema.access import CourseAccessCreate , CourseAccessUpdate
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException , NotFoundException
from fastapi import HTTPException
import logging
# [Cline] Added: logging import.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.

class AccessService :
    def __init__(self , repo : CRUDBase[CourseAccess,CourseAccessCreate, CourseAccessUpdate]):
        self.repo = repo
    def create_access ( self ,db : Session , access_data : CourseAccessCreate ):
        try :
            return self.repo.create(db, access_data)
        except Exception as e :
            # [Cline] Changed: replaced print(e) with logger.exception and added rollback.
            db.rollback()
            logger.exception("failed to create access")
            raise InternalServerException(
                message= "failed to create access"
            )
    def get_access (self , db : Session , access_id : int):
        try :
            access = self.repo.get(db , access_id)
            if not access :
                raise NotFoundException(
                    message= "access not found"
                )
            return access
        except HTTPException:
            raise

        except Exception as e :
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to get access id=%s", access_id)
            raise InternalServerException(
                message= "failed to get access"
            )
    
    def get_accesses (self , db : Session):
        try :
            accesses = self.repo.get_all(db)
            if not accesses :
                raise NotFoundException(
                    message= "accesses not found"
                )
            return accesses
        except HTTPException:
            raise

        except Exception as e :
            # [Cline] Added: logger.exception call (was a bare except with no logging).
            logger.exception("failed to get accesses")
            raise InternalServerException(
                message= "failed to get accesses"
            )
    
    def update_access (self , db : Session , access_id : int , access_data : CourseAccessUpdate):
        try :
            access = self.get_access(db , access_id)
            return self.repo.update(db , access , access_data)
        except HTTPException:
            raise

        except Exception as e :
            # [Cline] Added: logger.exception call + rollback (was a bare except with no logging).
            db.rollback()
            logger.exception("failed to update access id=%s", access_id)
            raise InternalServerException(
                message= "failed to update access"
            )
    
    def delete_access (self , db : Session , access_id : int):
        try :
            access = self.get_access(db , access_id)
            return self.repo.delete(db , access)
        except HTTPException:
            raise

        except Exception as e :
            # [Cline] Added: logger.exception call + rollback (was a bare except with no logging).
            db.rollback()
            logger.exception("failed to delete access id=%s", access_id)
            raise InternalServerException(
                message= "failed to delete access"
            )
        
    # def have_access(
    #     self,
    #     db: Session,
    #     user_id: int,
    #     course_id: int
    # ):
    #     access = self.repo.filter_by(
    #         db,
    #         user_id=user_id,
    #         course_id=course_id
    #     )

    #     return len(access) > 0