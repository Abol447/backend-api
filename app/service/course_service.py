from app.repositories.base import CRUDBase
from app.models.course import Course
from app.Schema.course import CourseCreate, CourseUpdate
from app.service.storage.local_storage import LocalStorage


class CourseService:
    def __init__(
        self,
        repo: CRUDBase[Course, CourseCreate, CourseUpdate]
    ):
        self.repo = repo
    
    def create_course(self, db, data: CourseCreate , banner , trailer):
        banner_url = None
        trailer_url = None
        storage = LocalStorage()
        if banner:
           
            banner_url = storage.save(banner, "uploads")
            print(banner_url)

        if trailer:
            trailer_url = storage.save(trailer, "uploads")
        data.banner = banner_url
        data.trailer_url = trailer_url
        return self.repo.create(db, data)

    def get_courses(self, db):
        return self.repo.get_all(db)

    def get_course(self, db, course_id: int):
        return self.repo.get(db, course_id)

    def update_course(self, db, course_id: int, data: CourseUpdate, banner, trailer):

        storage = LocalStorage()

        db_course = self.get_course(db, course_id)
        if not db_course:
            return None

        update_data = data.model_dump(exclude_unset=True)

        if banner:
            if db_course.banner:
                storage.delete(db_course.banner)

            update_data["banner"] = storage.save(banner, "uploads")


        if trailer:
            if db_course.trailer_url:
                storage.delete(db_course.trailer_url)

            update_data["trailer_url"] = storage.save(trailer, "uploads")

        return self.repo.update(db, db_course, update_data)

    def get_by_teacher_id (self,db, teacher_id ):
        return self.repo.filter_by(db , teacher_id = teacher_id )

    def get_course_by_category_id ( self , db  , category_id):
        return self.repo.filter_by(db , category_id = category_id)

    def delete_course(self, db, course_id: int):
        storage = LocalStorage()
        course = self.get_course(db,course_id)
        if course.banner :
            if not storage.delete(course.banner) :
                return None
        if course.trailer_url:
            if not storage.delete(course.trailer_url):
                return None
        return self.repo.delete(db, course_id)