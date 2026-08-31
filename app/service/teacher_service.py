from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.TeacherProfile import TeacherProfile as Teacher
from app.Schema.teacher import TeacherCreate, TeacherUpdate, teacher_register
from app.models.role import Role
from app.models.user import User
from app.service.user_service import update_user, UserProfileUpdate
from app.repositories.base import CRUDBase
from app.exceptions import NotFoundException, InternalServerException
from fastapi import HTTPException
from app.exceptions import InternalServerException, NotFoundException
from fastapi import HTTPException
from app.service.student_service import StudentService
from app.Schema.student import StudentUpdate


class teacherService:
    def __init__(
        self,
        repo: CRUDBase[Teacher, TeacherCreate, TeacherUpdate],
        student_service: StudentService,
    ):
        self.repo = repo
        self.student_service = student_service

    def get_teacher(self, db: Session, teacher_id: int) -> Optional[Teacher]:
        teacher = db.query(Teacher).filter(Teacher.user_id == teacher_id).first()
        return self.repo.get(db, teacher.id) if teacher else None

    def get_teachers(self, db: Session) -> List[Teacher]:
        return self.repo.get_all(db)

    def create_teacher(self, db: Session, teacher_data: teacher_register) -> Teacher:
        try:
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
            print(e)
            raise InternalServerException("failed to create teacher: " + str(e))

    def update_teacher(
        self, db: Session, teacher_id: int, teacher_data: TeacherUpdate
    ) -> Optional[Teacher]:
        teacher = db.query(Teacher).filter(Teacher.user_id == teacher_id).first()
        db_teacher = self.repo.get(db, teacher.id) if teacher else None
        if not db_teacher:
            return None
        update_data = teacher_data.model_dump(exclude_unset=True)
        return self.repo.update(db, db_teacher, update_data)

    def delete_teacher(self, db: Session, teacher_id: int) -> bool:
        db_teacher = self.repo.get(db, teacher_id)
        if not db_teacher:
            return False
        return self.repo.delete(db, db_teacher)

    def get_teacher_by_user_id(self, db: Session, user_id: int):
        try:
            teacher = self.repo.filter_by(db, user_id=user_id)
            if len(teacher) == 0:
                raise NotFoundException("teacher was not found")
            return teacher[0]
        except HTTPException:
            raise
        except Exception as e:
            print(e)
            raise InternalServerException()
