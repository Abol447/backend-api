import logging

from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.notification import Notification, NotificationEventType
from app.repositories.base import CRUDBase
from app.Schema.notification import (
    NotificationCreate,
    NotificationOut,
    NotificationUpdate,
)
from app.exceptions import InternalServerException, NotFoundException

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(
        self, repo: CRUDBase[Notification, NotificationCreate, NotificationUpdate]
    ):
        self.repo = repo

    def create_req(self, db: Session, data_in: NotificationCreate):
        try:
            notif = self.repo.create(db, data_in, auto_commit=False)
            logger.info(f"created notif with {notif.id} id")
            return notif
        except HTTPException:
            raise
        except Exception as e:
            logger.exception("failed to create notif")
            raise InternalServerException("ساخت notif موفقیت آمیز نبود")

    def get_notif(self, db: Session):
        try:
            notif = self.repo.get_all(db)
            return notif
        except HTTPException:
            raise

        except Exception as e:
            logger.exception("can't get all notif")
            raise InternalServerException("دریافت اعلان ها با خطا همراه بوده است ")

    def read_notif(self, db: Session, notif_id: int):
        try:
            notif = self.repo.get(db, notif_id)
            if notif is None:
                raise NotFoundException("اعلانی با این ایدی یافت نشد ")
            updated_notif = self.repo.update(
                db, notif, NotificationUpdate(read_at=datetime.now)
            )
            return updated_notif
        except HTTPException:
            raise

        except Exception as e:
            logger.exception("can't update notification")
            raise InternalServerException("تغییرات اعلان با موفقیت انجام نشد ")
