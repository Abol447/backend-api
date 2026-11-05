from pathlib import Path
import re

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.lesson import Lesson
from app.models.course_access import CourseAccess

from app.repositories.base import CRUDBase
from app.service.accsess_service import AccessService
from app.service.lesson_service import LessonService
from app.routers.lesson import get_service_lesson

from app.service.encrypt import KEYS_DIR, VIDEOS_DIR

router = APIRouter(prefix="/api/videos", tags=["Videos"])

VIDEO_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
SEGMENT_RE = re.compile(r"^seg_\d{3}\.ts$")


def get_access_service():
    repo = CRUDBase(CourseAccess)
    return AccessService(repo)


def check_video_access(
    video_id: str,
    user: dict,
    db: Session,
    access_service: AccessService,
    lesson_service: LessonService,
):
    if not VIDEO_ID_RE.fullmatch(video_id):
        raise HTTPException(status_code=404, detail="Video not found")

    lesson = db.query(Lesson).filter(Lesson.video_id == video_id).first()

    if not lesson:
        raise HTTPException(status_code=404, detail="Video not found")

    if lesson.video_status != "ready":
        raise HTTPException(status_code=409, detail="Video is not ready")

    lesson_service.get_playable_lesson(
        db=db,
        access_service=access_service,
        user_id=user["sub"],
        lesson_id=lesson.id,
    )

    return lesson


@router.get("/{video_id}/index.m3u8")
def get_playlist(
    video_id: str,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    access_service: AccessService = Depends(get_access_service),
    lesson_service: LessonService = Depends(get_service_lesson),
):
    check_video_access(video_id, user, db, access_service, lesson_service)

    playlist_path = (VIDEOS_DIR / video_id / "index.m3u8").resolve()

    if not playlist_path.is_file():
        raise HTTPException(status_code=404, detail="Playlist not found")

    return FileResponse(
        path=playlist_path,
        media_type="application/vnd.apple.mpegurl",
        headers={"Cache-Control": "no-store"},
    )


@router.get("/{video_id}/key")
def get_video_key(
    video_id: str,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    access_service: AccessService = Depends(get_access_service),
    lesson_service: LessonService = Depends(get_service_lesson),
):
    check_video_access(video_id, user, db, access_service, lesson_service)

    key_path = (KEYS_DIR / f"{video_id}.key").resolve()

    if not key_path.is_file():
        raise HTTPException(status_code=404, detail="Encryption key not found")

    key_data = key_path.read_bytes()

    if len(key_data) != 16:
        raise HTTPException(status_code=500, detail="Invalid AES-128 key")

    return Response(
        content=key_data,
        media_type="application/octet-stream",
        headers={"Cache-Control": "no-store"},
    )


@router.get("/{video_id}/{filename}")
def get_video_segment(
    video_id: str,
    filename: str,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    access_service: AccessService = Depends(get_access_service),
    lesson_service: LessonService = Depends(get_service_lesson),
):
    check_video_access(video_id, user, db, access_service, lesson_service)

    if not SEGMENT_RE.fullmatch(filename):
        raise HTTPException(status_code=404, detail="Segment not found")

    segment_path = (VIDEOS_DIR / video_id / filename).resolve()

    if not segment_path.is_file():
        raise HTTPException(status_code=404, detail="Segment not found")

    return FileResponse(
        path=segment_path,
        media_type="video/mp2t",
        headers={"Cache-Control": "no-store"},
    )
