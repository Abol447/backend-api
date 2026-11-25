from decimal import Decimal
from inspect import signature
from unittest.mock import Mock, create_autospec

import pytest
from fastapi import BackgroundTasks


pytestmark = pytest.mark.usefixtures("api")


@pytest.mark.xfail(strict=True, raises=TypeError, reason="Update omits background tasks")
def test_lesson_update_passes_background_tasks():
    from app.routers.lesson import update_lesson
    from app.service.lesson_service import LessonService

    service = LessonService(Mock(), Mock())
    tasks = BackgroundTasks()
    arguments = dict(lesson_id=1, lesson_data=Mock(), video=None, db=Mock(), service=service)
    if "background_tasks" in signature(update_lesson).parameters:
        arguments["background_tasks"] = tasks
    with pytest.MonkeyPatch.context() as patch:
        update = create_autospec(service.update_lesson)
        patch.setattr(service, "update_lesson", update)
        update_lesson(**arguments)
        update.assert_called_once()


@pytest.mark.xfail(strict=True, raises=AttributeError, reason="Download calls a removed method")
def test_lesson_download_handles_missing_video(tmp_path):
    from fastapi import HTTPException
    from app.routers.lesson import download
    from app.service.lesson_service import LessonService

    service = LessonService(Mock(), Mock())
    with pytest.MonkeyPatch.context() as patch:
        from app.routers import lesson

        patch.setattr(lesson, "BASE_DIR", tmp_path)
        with pytest.raises(HTTPException) as error:
            download(1, {"sub": "1"}, Mock(), Mock(), service)
    assert error.value.status_code == 404


@pytest.mark.xfail(strict=True, raises=TypeError, reason="Anonymous wishlist indexes None")
def test_anonymous_wishlist_is_handled():
    from fastapi import HTTPException
    from app.routers.wishlist_router import get_wishlists_by_user

    try:
        result = get_wishlists_by_user(user=None, db=Mock(), service=Mock())
    except HTTPException as error:
        assert error.status_code in {401, 403}
    else:
        assert result == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="Admin path is missing a slash")
def test_admin_course_list_path():
    from app.routers.admin.course_router import router

    assert any(route.path == "/admin/course/courses" for route in router.routes)


def test_section_id_is_a_path_parameter():
    from app.routers.section_router import router

    methods = {
        method
        for route in router.routes
        if route.path == "/section/{section_id}"
        for method in route.methods
    }
    assert {"GET", "PUT", "DELETE"} <= methods


@pytest.mark.xfail(strict=True, raises=AttributeError, reason="Category icon service method is missing")
def test_category_service_has_icon_delete():
    from app.service.category_service import CategoryService

    assert callable(CategoryService(Mock()).delete_category_icon)


@pytest.fixture
def checkout():
    from app.service.payment_service import PaymentService
    from app.models.Order import OrderStatus

    payments = Mock()
    order = Mock(
        id=3, user_id=1, status=OrderStatus.PENDING,
        total_amount=Decimal("90"), coupon_id=2,
        items=[Mock(price=Decimal("100"))],
    )
    db = Mock()
    db.scalar.side_effect = [order, None]
    return PaymentService(payments), payments, db, order


def test_coupon_discount_is_applied(checkout):
    service, payments, db, _ = checkout
    service.create_payment(db, user_id=1, order_id=3)
    payment = payments.create.call_args.args[1]
    assert payment.amount == Decimal("90")
    assert payment.coupon_id == 2
    assert payment.order_id == 3
    assert payment.discount_amount == Decimal("10")


def test_pending_payment_is_reused(checkout):
    from app.Schema.payment import PaymentStatus

    service, payments, db, order = checkout
    existing = Mock(amount=Decimal("90"), coupon_id=2, status=PaymentStatus.PENDING)
    db.scalar.side_effect = [order, existing]
    assert service.create_payment(db, user_id=1, order_id=3) is existing
    payments.create.assert_not_called()


def test_paid_order_records_coupon_and_course_access(checkout):
    from app.Schema.payment import PaymentStatus, PaymentUpdate
    from app.models.Order import OrderStatus
    from app.models.course_access import CourseAccess
    from app.models.coupon_usage import CouponUsage

    service, _, db, order = checkout
    order.items = [Mock(course_id=5)]
    payment = Mock(
        id=7, order_id=order.id, status=PaymentStatus.PENDING,
        amount=order.total_amount, coupon_id=order.coupon_id,
        transaction_id=None,
    )
    db.scalar.side_effect = [payment, order, None, None]

    service.update(db, 7, PaymentUpdate(
        status=PaymentStatus.SUCCESS, transaction_id="transaction-7"
    ))

    assert order.status == OrderStatus.PAID
    assert order.transaction_code == "transaction-7"
    assert any(isinstance(call.args[0], CouponUsage) for call in db.add.call_args_list)
    assert any(isinstance(call.args[0], CourseAccess) for call in db.add.call_args_list)
    db.commit.assert_called_once()


def test_cart_lookup_handles_a_user_without_a_cart():
    from app.service.cart_service import cart_service

    repository = Mock()
    repository.filter_by.return_value = []
    repository.create.return_value = Mock(id=1)
    service = cart_service(repository, Mock())
    db = Mock()
    db.scalar.side_effect = [1, None]
    result = service.get_cart_by_user_id(db, user_id=1)
    assert result.id == 1
