from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.Schema.teacher_payment_profile import (
    TeacherPaymentProfileAdminUpdate,
    TeacherPaymentProfileContractCreate,
    TeacherPaymentProfileOut,
    TeacherPaymentProfileWrite,
)
from app.core.database import get_db
from app.dependencies.auth import require_roles
from app.models.teacher_payment_profile import TeacherPaymentProfile
from app.repositories.base import CRUDBase
from app.service.teacher_payment_profile_service import TeacherPaymentProfileService

router = APIRouter(prefix="/teachers", tags=["Teacher Payment Profiles"])


def get_payment_profile_service() -> TeacherPaymentProfileService:
    repo = CRUDBase(TeacherPaymentProfile)
    return TeacherPaymentProfileService(repo)


@router.get("/me/payment-profile", response_model=TeacherPaymentProfileOut)
def get_my_payment_profile(
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    user: dict = Depends(require_roles("teacher")),
):
    return service.get_for_teacher(db, int(user["sub"]))


@router.put("/me/payment-profile", response_model=TeacherPaymentProfileOut)
def save_my_payment_profile(
    data: TeacherPaymentProfileWrite,
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    user: dict = Depends(require_roles("teacher")),
):
    return service.save_for_teacher(db, int(user["sub"]), data)


@router.get("/me/payment-profile/contracts", response_model=list[TeacherPaymentProfileOut])
def list_my_payment_profiles(
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    user: dict = Depends(require_roles("teacher")),
):
    return service.list_for_teacher(db, int(user["sub"]))


@router.get("/{teacher_id}/payment-profile", response_model=TeacherPaymentProfileOut)
def get_teacher_payment_profile(
    teacher_id: int,
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.get_for_admin(db, teacher_id)


@router.get(
    "/{teacher_id}/payment-profile/contracts",
    response_model=list[TeacherPaymentProfileOut],
)
def list_teacher_payment_profiles(
    teacher_id: int,
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.list_for_admin(db, teacher_id)


@router.post(
    "/{teacher_id}/payment-profile/contracts",
    response_model=TeacherPaymentProfileOut,
)
def create_teacher_contract(
    teacher_id: int,
    data: TeacherPaymentProfileContractCreate,
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.create_contract(db, teacher_id, data)


@router.patch("/{teacher_id}/payment-profile", response_model=TeacherPaymentProfileOut)
def update_teacher_payment_profile(
    teacher_id: int,
    data: TeacherPaymentProfileAdminUpdate,
    db: Session = Depends(get_db),
    service: TeacherPaymentProfileService = Depends(get_payment_profile_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.update_for_admin(db, teacher_id, data)
