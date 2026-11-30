from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.Schema.teacher_transaction import TeacherTransactionOut
from app.core.database import get_db
from app.dependencies.auth import require_roles
from app.models.teacher_transaction import TeacherTransaction
from app.repositories.base import CRUDBase
from app.service.teacher_transaction_service import TeacherTransactionService

router = APIRouter(prefix="/teacher-transactions", tags=["Teacher Transactions"])


def get_teacher_transaction_service() -> TeacherTransactionService:
    repo = CRUDBase(TeacherTransaction)
    return TeacherTransactionService(repo)


@router.get("/", response_model=list[TeacherTransactionOut])
def list_teacher_transactions(
    teacher_id: int | None = Query(default=None, gt=0),
    course_id: int | None = Query(default=None, gt=0),
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    service: TeacherTransactionService = Depends(get_teacher_transaction_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.list_transactions(
        db, teacher_id=teacher_id, course_id=course_id,
        start_date=start_date, end_date=end_date,
    )


@router.get("/me", response_model=list[TeacherTransactionOut])
def list_my_teacher_transactions(
    course_id: int | None = Query(default=None, gt=0),
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    service: TeacherTransactionService = Depends(get_teacher_transaction_service),
    user: dict = Depends(require_roles("teacher")),
):
    return service.list_for_user(
        db, int(user["sub"]), course_id=course_id,
        start_date=start_date, end_date=end_date,
    )


@router.patch("/{transaction_id}/settle", response_model=TeacherTransactionOut)
def settle_teacher_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    service: TeacherTransactionService = Depends(get_teacher_transaction_service),
    _: dict = Depends(require_roles("admin")),
):
    return service.settle(db, transaction_id)
