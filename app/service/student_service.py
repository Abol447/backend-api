from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.StudentProfile import StudentProfile as Student
from app.Schema.student import StudentCreate, StudentUpdate
from app.repositories.base import  CRUDBase


class StudentService:
    def __init__(self, repo: CRUDBase[Student, StudentCreate, StudentUpdate]):
        self.repo = repo

    def get_student(self, db: Session, student_id: int) -> Optional[Student]:
        return self.repo.get(db, student_id)
    
    def get_students(self, db: Session) -> List[Student]:
        return self.repo.get_all(db)  
    
    def create_student(self, db: Session, student_data: StudentCreate) -> Student:
        return self.repo.create(db, student_data)
    
    def update_student(self, db: Session, student_id: int, student_data: StudentUpdate) -> Optional[Student]:
        db_student = self.repo.get(db, student_id)
        if not db_student:
            return None
        return self.repo.update(db, db_student, student_data)
    def delete_student(self, db: Session, student_id: int) -> bool:
        db_student = self.repo.get(db, student_id)
        if not db_student:
            return False
        return self.repo.delete(db, db_student)  