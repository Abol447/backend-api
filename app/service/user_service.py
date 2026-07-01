from sqlalchemy.orm import Session
from app.models.user import User
from app.models.role import Role
from datetime import datetime
from app.core.security import  hash_password , verify_password

def create_user(db: Session, user_data):
    student_role = (
    db.query(Role)
    .filter(Role.name == "Student")
    .first()
)
    new_user = User(
        avatar=user_data.avatar,
        role_id = student_role.id if user_data.role_id is None else user_data.role_id ,
        username=user_data.username,
        created_at=datetime.utcnow(),
        phone_number = user_data.phone_number,
        password_hash = hash_password(user_data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def update_user(db: Session, user_data, user_id):
    db_user = db.query(User).filter(User.id == user_id).first()

    if db_user is None:
        return None

    if user_data.avatar is not None:
        db_user.avatar = user_data.avatar

    if user_data.role_id is not None:
        db_user.role_id = user_data.role_id

    if user_data.username is not None:
        db_user.username = user_data.username

    if user_data.phone_number is not None:
        db_user.phone_number = user_data.phone_number    

    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_id(db: Session, user_id):
    return db.query(User).filter(User.id == user_id).first()


def delete_user(db: Session, user_id):
    deleted_user = db.query(User).filter(User.id == user_id).first()

    if deleted_user is None:
        return False

    db.delete(deleted_user)
    db.commit()
    return True
def get_users(db:Session):
    return db.query(User).all()