from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.course_access import CourseAccess
from app.repositories.base import CRUDBase
from app.Schema.access import (
    CourseAccessCreate,
    CourseAccessUpdate,
    CourseAccessResponse,
)
from app.service.accsess_service import AccessService
from app.dependencies.auth import require_roles


router = APIRouter(
    prefix="/access",
    tags=["Course Access"],
)


def get_access_service():
    repo = CRUDBase(CourseAccess)
    return AccessService(repo)


@router.post("/", response_model=CourseAccessResponse)
def create_access(
    access_data: CourseAccessCreate,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    # _: dict = Depends(require_roles(["admin"])),
):
    return service.create_access(db, access_data)


@router.get("/", response_model=list[CourseAccessResponse])
def get_accesses(
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
):
    return service.get_accesses(db)


@router.get("/{access_id}", response_model=CourseAccessResponse)
def get_access(
    access_id: int,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
):
    return service.get_access(db, access_id)


@router.put("/{access_id}", response_model=CourseAccessResponse)
def update_access(
    access_id: int,
    access_data: CourseAccessUpdate,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    # _: dict = Depends(require_roles(["admin"])),
):
    return service.update_access(db, access_id, access_data)


@router.delete("/{access_id}", response_model=CourseAccessResponse)
def delete_access(
    access_id: int,
    db: Session = Depends(get_db),
    service: AccessService = Depends(get_access_service),
    # _: dict = Depends(require_roles(["admin"])),
):
    return service.delete_access(db, access_id)