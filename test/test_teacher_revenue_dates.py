from datetime import date, datetime, timezone
from unittest.mock import Mock
from types import SimpleNamespace
from decimal import Decimal

import pytest

from app.exceptions import BadRequestException
from app.service.teacher_service import teacherService


def test_revenue_defaults_to_teacher_creation_and_today(monkeypatch):
    teacher = Mock(id=7, created_at=datetime(2024, 1, 1))
    service = teacherService(Mock(), Mock())
    monkeypatch.setattr(service, "get_teacher", lambda db, user_id: teacher)
    service.transaction_service.list_transactions = Mock(return_value=[])

    result = service.get_revenue(Mock(), 10, None, None)

    assert result.points[0].date == date(2024, 1, 1)
    assert result.points[-1].date == datetime.now(timezone.utc).date()
    assert result.total_revenue == 0
    service.transaction_service.list_transactions.assert_called_once()


def test_revenue_uses_teacher_share_snapshots(monkeypatch):
    service = teacherService(Mock(), Mock())
    monkeypatch.setattr(
        service,
        "get_teacher",
        lambda db, user_id: Mock(id=7, created_at=datetime(2024, 1, 1)),
    )
    service.transaction_service.list_transactions = Mock(return_value=[
        SimpleNamespace(created_at=datetime(2025, 2, 1, 10), teacher_amount=Decimal("45.00")),
        SimpleNamespace(created_at=datetime(2025, 2, 1, 11), teacher_amount=Decimal("20.00")),
        SimpleNamespace(created_at=datetime(2025, 2, 2, 10), teacher_amount=Decimal("30.00")),
    ])

    db = Mock()
    result = service.get_revenue(db, 10, date(2025, 2, 1), date(2025, 2, 2))

    assert result.total_revenue == Decimal("95.00")
    assert [point.revenue for point in result.points] == [Decimal("65.00"), Decimal("30.00")]
    service.transaction_service.list_transactions.assert_called_once_with(
        db,
        teacher_id=7,
        start_date=date(2025, 2, 1),
        end_date=date(2025, 2, 2),
    )


def test_revenue_rejects_reversed_explicit_dates(monkeypatch):
    service = teacherService(Mock(), Mock())
    monkeypatch.setattr(
        service, "get_teacher", lambda db, user_id: Mock(created_at=datetime(2024, 1, 1))
    )

    with pytest.raises(BadRequestException):
        service.get_revenue(Mock(), 10, date(2025, 1, 2), date(2025, 1, 1))
