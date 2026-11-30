from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.Schema.teacher_payment_profile import (
    TeacherPaymentProfileAdminUpdate,
    TeacherPaymentProfileContractCreate,
    TeacherPaymentProfileCreate,
    TeacherPaymentProfileWrite,
)
from app.exceptions import NotFoundException
from app.models.TeacherProfile import TeacherProfile
from app.models.teacher_payment_profile import TeacherPaymentProfile
from app.repositories.base import CRUDBase


class TeacherPaymentProfileService:
    def __init__(self, repo: CRUDBase[TeacherPaymentProfile, TeacherPaymentProfileCreate]):
        self.repo = repo

    def _teacher(self, db: Session, teacher_id: int) -> TeacherProfile:
        teacher = db.scalar(
            select(TeacherProfile).where(TeacherProfile.id == teacher_id).with_for_update()
        )
        if teacher is None:
            raise NotFoundException(entity="teacher")
        return teacher

    def _teacher_for_user(self, db: Session, user_id: int) -> TeacherProfile:
        teacher = db.scalar(
            select(TeacherProfile)
            .where(TeacherProfile.user_id == user_id)
            .with_for_update()
        )
        if teacher is None:
            raise NotFoundException(entity="teacher")
        return teacher

    def _current(self, db: Session, teacher_id: int) -> TeacherPaymentProfile | None:
        return db.scalar(
            select(TeacherPaymentProfile)
            .where(
                TeacherPaymentProfile.teacher_id == teacher_id,
                TeacherPaymentProfile.is_active.is_(True),
            )
        )

    def _history(self, db: Session, teacher_id: int) -> list[TeacherPaymentProfile]:
        return list(db.scalars(
            select(TeacherPaymentProfile)
            .where(TeacherPaymentProfile.teacher_id == teacher_id)
            .order_by(TeacherPaymentProfile.id.desc())
        ))

    def _replace(
        self,
        db: Session,
        previous: TeacherPaymentProfile,
        *,
        revenue_share_percent,
        details: dict | None = None,
    ) -> TeacherPaymentProfile:
        now = datetime.utcnow()
        if previous.is_active:
            previous.is_active = False
            previous.end_at = now
        values = details or {
            "account_holder_name": previous.account_holder_name,
            "sheba_number": previous.sheba_number,
            "card_number": previous.card_number,
            "postal_code": previous.postal_code,
            "address": previous.address,
        }
        bank_changed = any(
            values[field] != getattr(previous, field)
            for field in ("account_holder_name", "sheba_number", "card_number")
        )
        new_profile = self.repo.create(db, TeacherPaymentProfileCreate(
            teacher_id=previous.teacher_id,
            revenue_share_percent=revenue_share_percent,
            payment_details_verified_at=(
                None if bank_changed else previous.payment_details_verified_at
            ),
            start_at=now,
            is_active=True,
            **values,
        ), auto_commit=False)
        return new_profile

    def get_for_teacher(self, db: Session, user_id: int) -> TeacherPaymentProfile:
        profile = db.scalar(
            select(TeacherPaymentProfile)
            .join(TeacherProfile)
            .where(
                TeacherProfile.user_id == user_id,
                TeacherPaymentProfile.is_active.is_(True),
            )
        )
        if profile is None:
            raise NotFoundException(entity="teacher payment profile")
        return profile

    def list_for_teacher(self, db: Session, user_id: int) -> list[TeacherPaymentProfile]:
        teacher = db.scalar(select(TeacherProfile).where(TeacherProfile.user_id == user_id))
        if teacher is None:
            raise NotFoundException(entity="teacher")
        return self._history(db, teacher.id)

    def save_for_teacher(
        self, db: Session, user_id: int, data: TeacherPaymentProfileWrite
    ) -> TeacherPaymentProfile:
        try:
            teacher = self._teacher_for_user(db, user_id)
            current = self._current(db, teacher.id)
            details = data.model_dump()
            if current is None:
                if self._history(db, teacher.id):
                    raise HTTPException(
                        status_code=409, detail="Only an admin can renew an inactive contract"
                    )
                profile = self.repo.create(
                    db, TeacherPaymentProfileCreate(teacher_id=teacher.id, **details),
                    auto_commit=False,
                )
            elif all(getattr(current, field) == value for field, value in details.items()):
                profile = current
            else:
                profile = self._replace(
                    db, current, revenue_share_percent=current.revenue_share_percent,
                    details=details,
                )
            db.commit()
            db.refresh(profile)
            return profile
        except Exception:
            db.rollback()
            raise

    def get_for_admin(self, db: Session, teacher_id: int) -> TeacherPaymentProfile:
        profile = self._current(db, teacher_id)
        if profile is None:
            raise NotFoundException(entity="teacher payment profile")
        return profile

    def list_for_admin(self, db: Session, teacher_id: int) -> list[TeacherPaymentProfile]:
        return self._history(db, teacher_id)

    def create_contract(
        self, db: Session, teacher_id: int, data: TeacherPaymentProfileContractCreate
    ) -> TeacherPaymentProfile:
        try:
            self._teacher(db, teacher_id)
            history = self._history(db, teacher_id)
            if not history:
                raise NotFoundException(entity="teacher payment profile")
            profile = self._replace(
                db, history[0], revenue_share_percent=data.revenue_share_percent
            )
            db.commit()
            db.refresh(profile)
            return profile
        except Exception:
            db.rollback()
            raise

    def update_for_admin(
        self, db: Session, teacher_id: int, data: TeacherPaymentProfileAdminUpdate
    ) -> TeacherPaymentProfile:
        try:
            self._teacher(db, teacher_id)
            profile = self._current(db, teacher_id)
            if profile is None:
                raise NotFoundException(entity="teacher payment profile")
            changes = data.model_dump(exclude_unset=True)
            percent = changes.get("revenue_share_percent")
            if "revenue_share_percent" in changes and percent is None:
                raise HTTPException(status_code=422, detail="Revenue share cannot be null")
            if percent is not None and percent != profile.revenue_share_percent:
                profile = self._replace(db, profile, revenue_share_percent=percent)
            if changes.get("verify_payment_details") is not None:
                profile.payment_details_verified_at = (
                    datetime.utcnow() if changes["verify_payment_details"] else None
                )
            db.commit()
            db.refresh(profile)
            return profile
        except Exception:
            db.rollback()
            raise
