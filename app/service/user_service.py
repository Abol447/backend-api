from sqlalchemy.orm import Session
from app.models.user import User
from app.models.role import Role
from app.Schema.user import UserProfileUpdate
from datetime import datetime
from app.models.StudentProfile import StudentProfile
from app.Schema.student import StudentCreate
from app.Schema.user import UserCreate
from app.service.storage.local_storage import LocalStorage
from app.core.security import hash_password, verify_password
from app.models.StudentProfile import StudentProfile
import logging
# [Cline] Added: logging import.
from fastapi import HTTPException
# [Cline] Added: HTTPException import for re-raising known HTTP errors.
from app.exceptions import InternalServerException , BadRequestException
# [Cline] Added: InternalServerException import for error handling.

logger = logging.getLogger(__name__)
# [Cline] Added: module-level logger.


def create_user(db: Session, user_data: UserCreate):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:

        new_user = User(
            avatar=user_data.avatar,
            role_id=user_data.role_id,
            username=user_data.username,
            created_at=datetime.utcnow(),
            phone_number=user_data.phone_number,
            password_hash=hash_password(user_data.password),
        )

        db.add(new_user)
        db.flush()

        new_student = StudentProfile(user_id=new_user.id)

        db.add(new_student)

        db.commit()
        db.refresh(new_user)
        logger.info("user created id=%s", new_user.id)

        return new_user
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to create user")
        raise InternalServerException(message="failed to create user")


def update_user(db: Session, user_data: UserProfileUpdate, user_id):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:
        db_user = db.query(User).filter(User.id == user_id).first()
        db_student = (
            db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
        )
        if (db_user and db_student) is None:
            return None
        
        if user_data.avatar is not None:
            storage = LocalStorage()
            db_user.avatar = storage.save(user_data.avatar, "uploads")
        if user_data.birthday is not None : 
            db_student.birthday = user_data.birthday
        if user_data.username is not None:
            db_user.username = user_data.username
        if user_data.email is not None:
            email = (
                db.query(User)
                .filter(
                    User.email == user_data.email,
                    User.id != user_id
                )
                .first()
            )

            if email is not None:
                raise BadRequestException(
                    "این ایمیل قبلاً توسط کاربر دیگری ثبت شده است."
                )
            db_user.email = user_data.email
        if user_data.name is not None:
            db_student.name = user_data.name
        if user_data.last_name is not None:
            db_student.last_name = user_data.last_name

        db.commit()
        db.refresh(db_user)
        logger.info("user updated id=%s", user_id)
        return db_user
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to update user id=%s", user_id)
        raise InternalServerException(message="failed to update user")


def get_user_by_id(db: Session, user_id):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:
        return db.query(User).filter(User.id == user_id).first()
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to get user id=%s", user_id)
        raise InternalServerException(message="failed to get user")


def delete_user(db: Session, user_id):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:
        deleted_user = db.query(User).filter(User.id == user_id).first()

        if deleted_user is None:
            logger.warning("delete_user: user id=%s not found", user_id)
            return False

        db.delete(deleted_user)
        db.commit()
        logger.info("user deleted id=%s", user_id)
        return True
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        logger.exception("failed to delete user id=%s", user_id)
        raise InternalServerException(message="failed to delete user")


def get_users(db: Session):
    # [Cline] Changed: wrapped in try/except with logging (was unprotected).
    try:
        return db.query(User).all()
    except HTTPException:
        raise
    except Exception:
        logger.exception("failed to get users")
        raise InternalServerException(message="failed to get users")
