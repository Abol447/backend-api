from decimal import Decimal
from datetime import datetime
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.Schema.teacher_payment_profile import (
    TeacherPaymentProfileAdminUpdate,
    TeacherPaymentProfileContractCreate,
    TeacherPaymentProfileWrite,
)
from app.models.teacher_payment_profile import TeacherPaymentProfile
from app.models.TeacherProfile import TeacherProfile
from app.models.role import Role
from app.models.user import User
from app.core.database import Base
from app.service.teacher_payment_profile_service import TeacherPaymentProfileService
from app.repositories.base import CRUDBase


def payment_profile_service():
    return TeacherPaymentProfileService(CRUDBase(TeacherPaymentProfile))


def payment_details():
    return TeacherPaymentProfileWrite(
        account_holder_name="مدرس نمونه",
        sheba_number="IR" + "1" * 24,
        card_number="1" * 16,
        postal_code="1" * 10,
        address="تهران، خیابان نمونه",
    )


def test_teacher_creates_profile_without_revenue_share():
    db = Mock()
    db.scalar.side_effect = [Mock(id=4), None]
    db.scalars.return_value = []

    result = payment_profile_service().save_for_teacher(db, 10, payment_details())

    assert isinstance(result, TeacherPaymentProfile)
    assert result.teacher_id == 4
    assert result.revenue_share_percent is None
    db.commit.assert_called_once()


def test_bank_change_requires_new_verification():
    db = Mock()
    profile = TeacherPaymentProfile(
        teacher_id=4,
        revenue_share_percent=Decimal("70.00"),
        account_holder_name="مدرس نمونه",
        sheba_number="IR" + "2" * 24,
        card_number="1" * 16,
        postal_code="1" * 10,
        address="تهران، خیابان نمونه",
    )
    profile.payment_details_verified_at = object()
    db.scalar.side_effect = [Mock(id=4), profile]

    profile.is_active = True
    result = payment_profile_service().save_for_teacher(db, 10, payment_details())

    assert result is not profile
    assert result.payment_details_verified_at is None
    assert profile.is_active is False
    assert profile.end_at is not None
    assert profile.payment_details_verified_at is not None
    assert profile.revenue_share_percent == Decimal("70.00")


def test_admin_sets_share_and_verifies_details():
    db = Mock()
    profile = TeacherPaymentProfile(teacher_id=4, is_active=True, **payment_details().model_dump())
    db.scalar.return_value = profile

    result = payment_profile_service().update_for_admin(
        db, 4, TeacherPaymentProfileAdminUpdate(
            revenue_share_percent=Decimal("65.25"), verify_payment_details=True
        )
    )

    assert result is not profile
    assert result.revenue_share_percent == Decimal("65.25")
    assert result.payment_details_verified_at is not None
    assert profile.is_active is False
    db.commit.assert_called_once()


def test_admin_cannot_clear_share_with_null():
    db = Mock()
    db.scalar.return_value = TeacherPaymentProfile(teacher_id=4)

    with pytest.raises(HTTPException) as error:
        payment_profile_service().update_for_admin(
            db, 4, TeacherPaymentProfileAdminUpdate(revenue_share_percent=None)
        )

    assert error.value.status_code == 422
    db.rollback.assert_called_once()


def test_payment_details_and_share_are_validated():
    invalid = payment_details().model_dump()
    invalid["sheba_number"] = "123"
    with pytest.raises(ValidationError):
        TeacherPaymentProfileWrite.model_validate(invalid)
    with pytest.raises(ValidationError):
        TeacherPaymentProfileAdminUpdate(revenue_share_percent=Decimal("101"))


def test_contract_history_is_kept_when_admin_creates_another_contract():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(
        engine,
        tables=[Role.__table__, User.__table__, TeacherProfile.__table__, TeacherPaymentProfile.__table__],
    )
    with Session(engine) as db:
        db.execute(User.__table__.insert().values(id=10, phone_number="09120000000", created_at=datetime(2026, 1, 1)))
        db.execute(TeacherProfile.__table__.insert().values(id=4, user_id=10, created_at=datetime(2026, 1, 1), is_verified=True))
        db.commit()

        service = payment_profile_service()
        first = service.save_for_teacher(db, 10, payment_details())
        first_id = first.id
        second = service.create_contract(
            db, 4, TeacherPaymentProfileContractCreate(revenue_share_percent=Decimal("60"))
        )

        assert second.id != first_id
        assert second.is_active is True
        assert second.end_at is None
        assert second.revenue_share_percent == Decimal("60")
        history = service.list_for_admin(db, 4)
        assert len(history) == 2
        assert history[1].id == first_id
        assert history[1].is_active is False
        assert history[1].end_at == second.start_at
