from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.Schema.notification import NotificationCreate, NotificationOut
from app.core.database import get_db
from app.dependencies.auth import require_roles
from app.exceptions import InternalServerException
from app.models.notification import Notification
from app.repositories.base import CRUDBase
from app.service.notification_service import NotificationService


router = APIRouter(prefix="/notifications", tags=["Notifications"])


def get_notification_service() -> NotificationService:
    return NotificationService(CRUDBase(Notification))


@router.post("/", response_model=NotificationOut, status_code=status.HTTP_201_CREATED)
def create_notification(
    data: NotificationCreate,
    db: Session = Depends(get_db),
    service: NotificationService = Depends(get_notification_service),
    _: dict = Depends(require_roles("admin")),
):
    try:
        notification = service.create_req(db, data)
        if notification is None:
            raise InternalServerException("ساخت نوتیفیکیشن انجام نشد")
        db.refresh(notification)
        return notification
    except Exception:
        db.rollback()
        raise
