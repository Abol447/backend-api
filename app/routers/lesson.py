import mimetypes
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.exceptions import NotFoundException
from app.models.course_access import CourseAccess
from app.models.lesson import Lesson
from app.repositories.base import CRUDBase
from app.Schema.lesson import (
    LessonCreate,
    LessonOrderUpdate,
    LessonResponse,
    LessonUpdate,
)
from app.service.accsess_service import AccessService
from app.routers.section_router import get_service_section
from app.service.lesson_service import LessonService

BASE_DIR = Path(__file__).resolve().parent.parent.parent

router = APIRouter(prefix="/lesson", tags=["lesson"])


def get_service_lesson():
    repo = CRUDBase(Lesson)
    section_service = get_service_section()
    return LessonService(repo, section_service)


def get_access_service():
    repo = CRUDBase(CourseAccess)
    return AccessService(repo)


@router.post("/", response_model=LessonResponse)
def create_lesson(
    background_tasks: BackgroundTasks,
    lesson_data: LessonCreate = Depends(LessonCreate.as_form),
    video: UploadFile = File(...),
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson),
):
    return service.create_lesson(
        db, lesson_data, video, background_tasks=background_tasks
    )


@router.get("/", response_model=list[LessonResponse])
def get_lessons(
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson),
):
    return service.get_lessons(db)


@router.get("/section/{section_id}", response_model=list[LessonResponse])
def filter_by_section_id(
    section_id: int,
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson),
):
    return service.filter_by_section_id(db, section_id)


@router.put("/section/{section_id}/order", response_model=list[LessonResponse])
def update_lesson_order(
    section_id: int,
    data: list[LessonOrderUpdate],
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson),
    user: dict = Depends(require_roles("teacher")),
):
    return service.update_order(db, section_id, data, int(user["sub"]))


# @router.get("/lessons/{lesson_id}/download")
# def download(
#     lesson_id: int,
#     user: dict = Depends(get_current_user),
#     db: Session = Depends(get_db),
#     access_service=Depends(get_access_service),
#     service: LessonService = Depends(get_service_lesson),
# ):
#     video_url = service.download_lesson(
#         db=db,
#         access_service=access_service,
#         user_id=user["sub"],
#         lesson_id=lesson_id,
#     )

#     if not video_url:
#         raise NotFoundException("Video")

#     file_path = (BASE_DIR / video_url.lstrip("/")).resolve()

#     if not file_path.is_relative_to(BASE_DIR) or not file_path.is_file():
#         raise NotFoundException("Video file")

#     media_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"

#     return FileResponse(
#         path=file_path,
#         media_type=media_type,
#         filename=file_path.name,
#         content_disposition_type="inline",
#     )


@router.get("/{lesson_id}", response_model=LessonResponse)
def get_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(get_current_user),
    service: LessonService = Depends(get_service_lesson),
):
    return service.get_lesson(db, lesson_id)


@router.put("/{lesson_id}", response_model=LessonResponse)
def update_lesson(
    background_tasks: BackgroundTasks,
    lesson_id: int,
    lesson_data: LessonUpdate = Depends(LessonUpdate.as_form),
    video: UploadFile = File(None),
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson),
):
    return service.update_lesson(db, lesson_id, lesson_data, video, background_tasks)


@router.delete("/{lesson_id}")
def delete_lesson(
    lesson_id: int,
    db: Session = Depends(get_db),
    service: LessonService = Depends(get_service_lesson),
):
    return service.delete_lesson(db, lesson_id)
