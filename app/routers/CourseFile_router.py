from app.models.course_file import CourseFile 
from app.repositories.base import CRUDBase 
from app.Schema.course_file import CourseFileCreate , CourseUpdate , CourseFileOut 
from fastapi import APIRouter , Depends
from sqlalchemy.orm import Session
from app.service.CourseFile_service import CourseFile_service
from app.core.database import get_db
router = APIRouter(
    prefix= "/CourseFiles",
    tags=["CourseFiles"]
)

def  course_file_service () :
    repo = CRUDBase(CourseFile)
    return course_file_service(repo)


@router.get("" , response_model=CourseFileOut) 
def get_all (
    db : Session = Depends(get_db),
    service : CourseFile_service = Depends(course_file_service)
):
    return service.get_all(db)



    