from sqlalchemy.orm import Session
from app.models.user import User
from app.models.role import Role
from app.Schema.user import UserProfileUpdate
from datetime import datetime
from app.models.StudentProfile import StudentProfile
from app.Schema.student import StudentCreate
from app.Schema.user import UserCreate
from app.service.storage.local_storage import LocalStorage
from app.core.security import  hash_password , verify_password
from app.models.StudentProfile import StudentProfile
def create_user(db: Session, user_data  : UserCreate):
    

    new_user = User(
        avatar=user_data.avatar,
        role_id= user_data.role_id ,
        username=user_data.username,
        created_at=datetime.utcnow(),
        phone_number=user_data.phone_number,
        password_hash=hash_password(user_data.password),
    )

    db.add(new_user)
    db.flush()

    new_student = StudentProfile(
        user_id=new_user.id
    )

    db.add(new_student)

    db.commit()
    db.refresh(new_user)

    return new_user


def update_user(db: Session, user_data : UserProfileUpdate, user_id):
    db_user = db.query(User).filter(User.id == user_id).first()
    db_student = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if (db_user and db_student) is None:
        return None

    if user_data.avatar is not None:
        storage = LocalStorage()
        db_user.avatar = storage.save(user_data.avatar , "uploads")

    if user_data.username is not None:
        db_user.username = user_data.username
    if user_data.email is not None : 
        db_user.email = user_data.email
    if user_data.name is not None :
        db_student.name = user_data.name
    if user_data.last_name is not None :
        db_student.last_name = user_data.last_name
    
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