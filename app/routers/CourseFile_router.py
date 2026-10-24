from app.models.course_file import CourseFile 
from app.repositories.base import CRUDBase 
from app.Schema.course_file import CourseFileCreate , CourseUpdate , CourseFileOut 
from fastapi import APIRouter , Depends
from sqlalchemy.orm import Session
from typing import List
from fastapi import UploadFile, File
from app.service.CourseFile_service import CourseFile_service
from app.core.database import get_db
router = APIRouter(
    prefix= "/CourseFiles",
    tags=["CourseFiles"]
)
def get_course_file_service() -> CourseFile_service:
    repo = CRUDBase[CourseFile, CourseFileCreate, CourseUpdate](CourseFile)
    return CourseFile_service(repo)


@router.get("" , response_model=List[CourseFileOut]) 
def get (
    db : Session = Depends(get_db),
    service : CourseFile_service = Depends(get_course_file_service)
):
    return service.get_course_files(db)

@router.post("" , response_model= CourseFileOut)
def create_course_file (
    data : CourseFileCreate = Depends(CourseFileCreate.as_form),
    file: UploadFile = File(...),
    db : Session = Depends(get_db),
    service : CourseFile_service = Depends (get_course_file_service)
):
    return service.create(db , data , file )


@router.delete("" , response_model=CourseFileOut)
def delete_course_file(
    course_file_id : int ,
    db : Session = Depends(get_db),
    service : CourseFile_service = Depends (get_course_file_service)

):
    return service.delete_course_file(db , CourseFile_id=course_file_id)




    