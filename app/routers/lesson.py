from fastapi import APIRouter, Depends , File , UploadFile 
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.repositories.base import CRUDBase
from app.Schema.lesson import LessonCreate, LessonUpdate, LessonResponse
from app.models.lesson import Lesson
from app.service.lesson_service import LessonService
from app.models.course_access import CourseAccess
from app.service.accsess_service import AccessService
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
router = APIRouter(
    prefix="/lesson",
    tags=["lesson"]
)

def get_service_lesson () :
    repo = CRUDBase(Lesson)
    return LessonService(repo)

def get_access_service () : 
    repo = CRUDBase(CourseAccess)
    return AccessService (repo)



@router.post("/", response_model=LessonResponse)
def create_lesson(
    lesson_data: LessonCreate = Depends(LessonCreate.as_form),
    video: UploadFile = File(...),
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson)
):
    return service.create_lesson(db, lesson_data, video)

@router.get("/{lesson_id}", response_model=LessonResponse)
def get_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    _ : dict = Depends(get_current_user),
    service: LessonService = Depends(get_service_lesson)
):
    return service.get_lesson(db, lesson_id)

@router.get("/", response_model=list[LessonResponse])
def get_lessons(
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson)
):
    return service.get_lessons(db)

@router.put("/{lesson_id}", response_model=LessonResponse)
def update_lesson(
    lesson_id: int,
    lesson_data: LessonUpdate = Depends(LessonUpdate.as_form),
    video: UploadFile = File(...),
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson)
):
    return service.update_lesson(db, lesson_id, lesson_data, video)

@router.delete("/{lesson_id}")
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson)
):
    return service.delete_lesson(db, lesson_id)

@router.get("/{section_id}")
def filter_by_section_id(
    section_id : int , 
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson)
):
    return service.filter_by_section_id(db, section_id)

@router.get("/lessons/{lesson_id}/download")
def download(
    lesson_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    access_service=Depends(get_access_service),
    service: LessonService = Depends(get_service_lesson),
):

    path = service.download_lesson(
        db=db,
        access_service=access_service,
        user_id=user["sub"],
        lesson_id=lesson_id,
    )
    relative_path = path.lstrip("/") 
    return FileResponse(
        path = BASE_DIR / relative_path ,
        media_type="video/mp4",
        filename="lesson.mp4"
    )
    

