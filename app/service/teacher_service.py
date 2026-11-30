from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.teacher_transaction import TeacherTransaction
from app.service.teacher_transaction_service import TeacherTransactionService
from app.Schema.teacher import TeacherRevenuePoint, TeacherRevenueResponse
from typing import Optional, List
from app.models.TeacherProfile import TeacherProfile as Teacher
from app.Schema.teacher import TeacherCreate, TeacherUpdate, teacher_register , TeacherUpdateIn
from app.models.role import Role
from app.models.user import User
from app.service.user_service import update_user, UserProfileUpdate
from app.repositories.base import CRUDBase
from app.exceptions import NotFoundException, InternalServerException ,BadRequestException
from fastapi import HTTPException
from app.exceptions import InternalServerException, NotFoundException
from fastapi import HTTPException
from app.service.student_service import StudentService
from app.Schema.student import StudentUpdate
from app.Schema.user import UserProfileUpdate
from app.service.user_service import update_user
import logging
# [Cline] Added: logging import.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.

class teacherService:
    def __init__(
        self,
        repo: CRUDBase[Teacher, TeacherCreate, TeacherUpdate],
        student_service: StudentService,
        transaction_service: TeacherTransactionService | None = None,
    ):
        self.repo = repo
        self.student_service = student_service
        self.transaction_service = transaction_service or TeacherTransactionService(
            CRUDBase(TeacherTransaction)
        )

    def get_teacher(self, db: Session, teacher_id: int) -> Optional[Teacher]:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            teacher = db.query(Teacher).filter(Teacher.user_id == teacher_id).first()
            return self.repo.get(db, teacher.id) if teacher else None
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get teacher by user id=%s", teacher_id)
            raise InternalServerException(message="failed to get teacher")

    def get_teachers(self, db: Session) -> List[Teacher]:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            return self.repo.get_all(db)
        except HTTPException:
            raise
        except Exception:
            logger.exception("failed to get teachers")
            raise InternalServerException(message="failed to get teachers")

    def create_teacher(self, db: Session, teacher_data: teacher_register) -> Teacher:
        try:
            national_code  = self.repo.filter_by(db , national_code = teacher_data.national_code )
            if len(national_code) > 0 :
                raise BadRequestException("معلمی با این کد ملی ثبت شده است")
            teacher = self.repo.create(
                db,
                TeacherCreate(
                    user_id=teacher_data.user_id,
                    national_code=teacher_data.national_code,
                ),
                auto_commit=False,
            )
            user = db.query(User).filter(User.id == teacher.user_id).first()
            if user:
                user.email = teacher_data.email
                teacher_role = db.query(Role).filter(Role.name == "teacher").first()
                if teacher_role:
                    user.role_id = teacher_role.id
                db.flush()
            else:
                raise NotFoundException("user was not found")

            student = self.student_service.repo.filter_by(db, user_id=user.id)

            if len(student) == 0:
                raise NotFoundException("student was not found")

            student_profile = self.student_service.update_student(
                db,
                student_data=StudentUpdate(
                    name=teacher_data.first_name, last_name=teacher_data.last_name
                ),
                student_id=student[0].id,
            )
            db.commit()
            db.refresh(teacher)
            return teacher
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to create teacher")
            raise InternalServerException("failed to create teacher: " + str(e))

    def update_teacher(
        self, db: Session, teacher_id: int, teacher_data: TeacherUpdateIn
    ) -> Optional[Teacher]:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            teacher_update_info = TeacherUpdate(bio=teacher_data.bio , national_code=teacher_data.national_code , education= teacher_data.education)
            user_update = UserProfileUpdate(phone_number=teacher_data.phone_number  , birthday= teacher_data.birthday , name=teacher_data.name , last_name=teacher_data.last_name)

            teacher = db.query(Teacher).filter(Teacher.user_id == teacher_id).first()
            db_teacher = self.repo.get(db, teacher.id) if teacher else None
            if not db_teacher:
                logger.warning("update_teacher: teacher for user id=%s not found", teacher_id)
                return None
            update_data = teacher_data.model_dump(exclude_unset=True)
            update_user(user_data=user_update , db=db , user_id=teacher.user_id)
            teacher = self.repo.update(db, db_teacher, teacher_update_info)
            logger.info("teacher updated for user id=%s", teacher_id)
            return teacher
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to update teacher for user id=%s", teacher_id)
            raise InternalServerException(message="failed to update teacher")

    def delete_teacher(self, db: Session, teacher_id: int) -> bool:
        # [Cline] Changed: wrapped in try/except with logging (was unprotected).
        try:
            db_teacher = self.repo.get(db, teacher_id)
            if not db_teacher:
                logger.warning("delete_teacher: teacher id=%s not found", teacher_id)
                return False
            self.repo.delete(db, db_teacher)
            logger.info("teacher deleted id=%s", teacher_id)
            return True
        except HTTPException:
            raise
        except Exception:
            db.rollback()
            logger.exception("failed to delete teacher id=%s", teacher_id)
            raise InternalServerException(message="failed to delete teacher")

    def get_teacher_by_user_id(self, db: Session, user_id: int):
        try:
            teacher = self.repo.filter_by(db, user_id=user_id)
            if len(teacher) == 0:
                raise NotFoundException("teacher was not found")
            return teacher[0]
        except HTTPException:
            raise
        except Exception as e:
            # [Cline] Changed: replaced print(e) with logger.exception.
            logger.exception("failed to get teacher by user id=%s", user_id)
            raise InternalServerException()


    def get_revenue(
        self, db: Session, user_id: int, start_date: date | None, end_date: date | None
    ) -> TeacherRevenueResponse:
        try:
            teacher = self.get_teacher(db, user_id)
            if teacher is None:
                raise NotFoundException("Teacher")

            start_date = start_date or teacher.created_at.date()
            end_date = end_date or datetime.now(timezone.utc).date()
            day_count = (end_date - start_date).days + 1
            if day_count < 1:
                raise BadRequestException("End date must not be before start date")

            daily_revenue = {
                start_date + timedelta(days=offset): Decimal("0.00")
                for offset in range(day_count)
            }
            transactions = self.transaction_service.list_transactions(
                db,
                teacher_id=teacher.id,
                start_date=start_date,
                end_date=end_date,
            )
            for transaction in transactions:
                daily_revenue[transaction.created_at.date()] += transaction.teacher_amount

            return TeacherRevenueResponse(
                total_revenue=sum(daily_revenue.values(), Decimal("0.00")),
                points=[
                    TeacherRevenuePoint(date=day, revenue=revenue)
                    for day, revenue in daily_revenue.items()
                ],
            )
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("Failed to get revenue for teacher user %s", user_id)
            raise InternalServerException("Failed to get teacher revenue") from exc
