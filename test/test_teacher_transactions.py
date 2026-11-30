from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock
from fastapi import HTTPException
import pytest

from app.models.teacher_transaction import TeacherTransaction
from app.service.teacher_transaction_service import TeacherTransactionService
from app.repositories.base import CRUDBase


def test_paid_order_creates_item_snapshots_with_coupon_allocation():
    db = Mock()
    db.scalars.side_effect = [
        [SimpleNamespace(id=10, teacher_id=4), SimpleNamespace(id=11, teacher_id=5)],
        [
            SimpleNamespace(id=20, teacher_id=4, revenue_share_percent=Decimal("60")),
            SimpleNamespace(id=21, teacher_id=5, revenue_share_percent=Decimal("40")),
        ],
    ]
    order = SimpleNamespace(
        items=[
            SimpleNamespace(id=1, course_id=10, final_price=Decimal("100")),
            SimpleNamespace(id=2, course_id=11, final_price=Decimal("50")),
        ],
        coupon_discount_amount=Decimal("15"),
        total_amount=Decimal("135"),
    )

    TeacherTransactionService(CRUDBase(TeacherTransaction)).record_payment(
        db, order, SimpleNamespace(id=7), datetime(2026, 11, 26)
    )

    records = [call.args[0] for call in db.add.call_args_list]
    assert all(isinstance(record, TeacherTransaction) for record in records)
    assert [(record.sale_amount, record.share_percent, record.teacher_amount) for record in records] == [
        (Decimal("90.00"), Decimal("60"), Decimal("54.00")),
        (Decimal("45.00"), Decimal("40"), Decimal("18.00")),
    ]
    assert [record.contract_id for record in records] == [20, 21]


def test_admin_marks_transaction_settled_once(monkeypatch):
    db = Mock()
    transaction = SimpleNamespace(id=8, is_settled=False, settled_at=None)
    db.scalar.return_value = transaction
    service = TeacherTransactionService(CRUDBase(TeacherTransaction))
    settled_at = datetime(2026, 11, 26, 12)
    monkeypatch.setattr("app.service.teacher_transaction_service.datetime", Mock(utcnow=Mock(return_value=settled_at)))

    assert service.settle(db, 8) is transaction
    assert transaction.is_settled is True
    assert transaction.settled_at == settled_at
    assert service.settle(db, 8) is transaction
    db.commit.assert_called_once()


def test_settle_missing_transaction_returns_404():
    db = Mock()
    db.scalar.return_value = None
    service = TeacherTransactionService(CRUDBase(TeacherTransaction))

    with pytest.raises(HTTPException) as error:
        service.settle(db, 99)

    assert error.value.status_code == 404
