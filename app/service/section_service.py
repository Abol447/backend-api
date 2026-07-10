from app.exceptions import NotFoundException, InternalServerException
from app.models.section import CourseSection
from app.Schema.section import CourseSectionCreate, CourseSectionUpdate
from app.repositories.base import CRUDBase
from fastapi import HTTPException



class SectionService:
    def __init__(self, repo: CRUDBase[CourseSection, CourseSectionCreate, CourseSectionUpdate]):
        self.repo = repo

    def create_section(self, db, data: CourseSectionCreate):
        try:
            return self.repo.create(db, data)

        except HTTPException :
            raise

        except Exception as e:
            db.rollback()
            print (e)
            raise InternalServerException(
                message="Failed to create section"
            )
    
    def get_sections(self, db):
        try:
            sections = self.repo.get_all(db)
            if not sections:
                raise NotFoundException(detail="No sections found")
            return sections
        
        except HTTPException :
            raise

        except Exception:
            raise InternalServerException(
                message="Failed to get sections"
            )
    def get_section(self, db, section_id: int):
        try:
            section = self.repo.get(db, section_id)
            if not section:
                raise NotFoundException(entity="Section")
            return section
        
        except HTTPException :
            raise

        except Exception:
            raise InternalServerException(
                message="Failed to get section"
            )
    def update_section(self, db, section_id: int, data: CourseSectionUpdate):
        try:
            db_section = self.get_section(db, section_id)
            if not db_section:
                raise NotFoundException(entity="Section")
            update_data = data.model_dump(exclude_unset=True)
            return self.repo.update(db, db_section, update_data)

        except HTTPException :
            raise

        except Exception:
            db.rollback()
            raise InternalServerException(
                message="Failed to update section"
            )
        
    def delete_section(self, db, section_id: int):
        try:
            db_section = self.get_section(db, section_id)
            if not db_section:
                raise NotFoundException(entity="Section")
            return self.repo.delete(db, db_section)

        except HTTPException :
            raise

        except Exception:
            db.rollback()
            raise InternalServerException(
                message="Failed to delete section"
            )
    
    def filter_by_course_id(self , db , course_id) :
        try : 
             return  self.repo.filter_by(db, course_id = course_id)
        except Exception as e : 
            print (e)
            raise InternalServerException(
                message="failed to get sections"
            )
    