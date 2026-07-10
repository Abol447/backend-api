from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.TeacherProfile import TeacherProfile as Teacher
from app.Schema.teacher import TeacherCreate, TeacherUpdate 
from app.models.role import Role
from app.models.user import User
from app.repositories.base import  CRUDBase



class teacherService:
    def __init__(self, repo: CRUDBase[Teacher, TeacherCreate, TeacherUpdate]):
        self.repo = repo

    def get_teacher(self, db: Session, teacher_id: int) -> Optional[Teacher]:
        teacher = db.query(Teacher).filter(Teacher.user_id == teacher_id).first()
        return self.repo.get(db, teacher.id) if teacher else None

    def get_teachers(self, db: Session) -> List[Teacher]:
        return self.repo.get_all(db)  
    
    def create_teacher(self, db: Session, teacher_data: TeacherCreate) -> Teacher:
        teacher = self.repo.create(db, teacher_data)
        user = db.query(User).filter(User.id == teacher.user_id).first()
        if user:
            teacher_role = db.query(Role).filter(Role.name == "teacher").first()
            if teacher_role:
                user.role_id = teacher_role.id
            db.commit()
            db.refresh(user)
        return teacher 
    
    def update_teacher(self, db: Session, teacher_id: int, teacher_data: TeacherUpdate) -> Optional[Teacher]:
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
