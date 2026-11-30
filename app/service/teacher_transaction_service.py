from datetime import date, datetime, time
from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import NotFoundException
from app.models.TeacherProfile import TeacherProfile
from app.models.course import Course
from app.models.teacher_payment_profile import TeacherPaymentProfile
from app.models.teacher_transaction import TeacherTransaction
from app.repositories.base import CRUDBase
from app.Schema.teacher_transaction import TeacherTransactionCreate


class TeacherTransactionService:
    def __init__(self, repo: CRUDBase[TeacherTransaction, TeacherTransactionCreate]):
        self.repo = repo

    def record_payment(self, db: Session, order, payment, paid_at: datetime) -> None:
        items = sorted(order.items, key=lambda item: item.id)
        subtotal = sum((Decimal(item.final_price) for item in items), Decimal("0"))
        discount = Decimal(order.coupon_discount_amount or 0)
        if discount < 0 or discount > subtotal or subtotal - discount != Decimal(order.total_amount):
            raise HTTPException(status_code=409, detail="Invalid order discount allocation")

        courses = {
            course.id: course
            for course in db.scalars(
                select(Course).where(Course.id.in_([item.course_id for item in items]))
            )
        }
        teacher_ids = {course.teacher_id for course in courses.values()}
        contracts = {
            contract.teacher_id: contract
            for contract in db.scalars(
                select(TeacherPaymentProfile)
                .where(
                    TeacherPaymentProfile.teacher_id.in_(teacher_ids),
                    TeacherPaymentProfile.is_active.is_(True),
                    TeacherPaymentProfile.start_at <= paid_at,
                )
                .order_by(TeacherPaymentProfile.id)
            )
        }
        if len(courses) != len({item.course_id for item in items}) or any(
            contracts.get(course.teacher_id) is None
            or contracts[course.teacher_id].revenue_share_percent is None
            for course in courses.values()
        ):
            raise HTTPException(status_code=409, detail="Every course needs an active teacher contract with a revenue share")

        allocated = Decimal("0")
        for index, item in enumerate(items):
            if index == len(items) - 1:
                item_discount = discount - allocated
            else:
                item_discount = (discount * Decimal(item.final_price) / subtotal).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                ) if subtotal else Decimal("0")
                allocated += item_discount
            sale_amount = Decimal(item.final_price) - item_discount
            course = courses[item.course_id]
            contract = contracts[course.teacher_id]
            share_percent = Decimal(contract.revenue_share_percent)
            self.repo.create(db, TeacherTransactionCreate(
                teacher_id=course.teacher_id,
                course_id=course.id,
                order_item_id=item.id,
                payment_id=payment.id,
                contract_id=contract.id,
                sale_amount=sale_amount,
                share_percent=share_percent,
                teacher_amount=(sale_amount * share_percent / Decimal("100")).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                ),
                created_at=paid_at,
            ), auto_commit=False)

    def list_transactions(
        self, db: Session, *, teacher_id: int | None = None,
        course_id: int | None = None, start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[TeacherTransaction]:
        if start_date and end_date and start_date > end_date:
            raise HTTPException(status_code=422, detail="End date must not be before start date")
        query = select(TeacherTransaction)
        if teacher_id is not None:
            query = query.where(TeacherTransaction.teacher_id == teacher_id)
        if course_id is not None:
            query = query.where(TeacherTransaction.course_id == course_id)
        if start_date is not None:
            query = query.where(TeacherTransaction.created_at >= datetime.combine(start_date, time.min))
        if end_date is not None:
            query = query.where(TeacherTransaction.created_at <= datetime.combine(end_date, time.max))
        return list(db.scalars(query.order_by(TeacherTransaction.created_at.desc(), TeacherTransaction.id.desc())))

    def list_for_user(self, db: Session, user_id: int, **filters) -> list[TeacherTransaction]:
        teacher_id = db.scalar(select(TeacherProfile.id).where(TeacherProfile.user_id == user_id))
        if teacher_id is None:
            raise NotFoundException(entity="teacher")
        return self.list_transactions(db, teacher_id=teacher_id, **filters)

    def settle(self, db: Session, transaction_id: int) -> TeacherTransaction:
        try:
            transaction = db.scalar(
                select(TeacherTransaction)
                .where(TeacherTransaction.id == transaction_id)
                .with_for_update()
            )
            if transaction is None:
                raise NotFoundException(entity="teacher transaction")
            if not transaction.is_settled:
                transaction.is_settled = True
                transaction.settled_at = datetime.utcnow()
                db.commit()
                db.refresh(transaction)
            return transaction
        except Exception:
            db.rollback()
            raise
