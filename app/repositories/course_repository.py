from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.TeacherProfile import TeacherProfile
from sqlalchemy import or_
from app.models.course_access import CourseAccess
from app.models.review import CourseReview
from app.models.course import Course
from app.models.user import User
from app.models.section import CourseSection
from app.Schema.course import CourseCreate, CourseUpdate , TeacherDetail , TeacherOut
from app.repositories.base import CRUDBase
from sqlalchemy.orm import selectinload
from app.Schema.course_filter import CourseFilter , CourseSort
from math import ceil
from app.models.category import Category
from app.models.discount import Discount 
from app.models.discount_course import DiscountCourse
from sqlalchemy.sql import func


class CourseRepository(CRUDBase[Course , CourseCreate , CourseUpdate]):
    def __init__(self):
        super().__init__(Course) 
    
    SORT_MAP = {
        CourseSort.newest: Course.id.desc(),
        CourseSort.oldest: Course.id.asc(),
        CourseSort.price_low: Course.price.asc(),
        CourseSort.price_high: Course.price.desc(),
        CourseSort.popular: func.avg(CourseReview.rating).desc() 

    }

    def get_courses_byId (
        self , 
        db:Session , 
        id : int
    ):
        query = (
            db.query(
            Course,
            TeacherProfile.firstname,
            TeacherProfile.lastname,
            func.avg(CourseReview.rating).label("rating"),
            func.count(CourseAccess.id).label("students"),
            Discount.percent.label("discount")
        )
            .join(
                TeacherProfile,
                Course.teacher_id == TeacherProfile.id
            )
            .outerjoin(
                CourseReview,
                Course.id == CourseReview.course_id
            )
            .outerjoin(
                CourseAccess,
                Course.id == CourseAccess.course_id
            )
            .outerjoin(
                DiscountCourse ,
                DiscountCourse.course_id == Course.id 
            )
            .outerjoin(
                Discount , 
                DiscountCourse.discount_id == Discount.id
            )
            .filter(
                Course.id == id
            )
            .group_by(
                Course.id,
                TeacherProfile.firstname,
                TeacherProfile.lastname , 
                Discount.percent
            )   
        )
        reviews = (
            db.query(
                CourseReview
            )
            .options(selectinload(CourseReview.user))
            .filter(CourseReview.course_id == id)
            .all()
        )
        

        sections = (
            db.query(CourseSection)
            .options(selectinload(CourseSection.lessons))
            .filter(CourseSection.course_id == id)
            .all()
        )
        summary = self.get_review_summary(db, id)

        teacher_id = db.query(Course.teacher_id).filter(Course.id == id).scalar()

        teacher_data = self.get_teacher_detail(db, teacher_id)
        
        teacher_detail = None
        if teacher_data:
            teacher_profile, rating, course_count, student_count = teacher_data

            teacher_detail = TeacherDetail(
                teacher=TeacherOut.model_validate(teacher_profile),
                rating=float(rating or 0),
                course_count=course_count,
                student_count=student_count,
            )
        return query.one_or_none(), reviews, sections, summary ,teacher_detail
        

    def get_teacher_detail(self , db :Session , teacher_id : int):
        query = (
                db.query(
                    TeacherProfile,
                    func.avg(CourseReview.rating).label("rating"),
                    func.count(func.distinct(Course.id)).label("course_count"),
                    func.count(func.distinct(CourseAccess.id)).label("student_count"),
                )
                .join(
                    Course,
                    Course.teacher_id == TeacherProfile.id
                )
                .outerjoin(
                    CourseReview,
                    CourseReview.course_id == Course.id
                )
                .outerjoin(
                    CourseAccess,
                    CourseAccess.course_id == Course.id
                )
                .filter(
                    TeacherProfile.id == teacher_id
                )
                .group_by(
                    TeacherProfile.id
                )
        )
        return query.one_or_none()

    def get_my_course (self , db :Session , user_id  ):
          query = db.query(Course).join(
                CourseAccess,
                Course.id == CourseAccess.course_id
          ).filter(
                CourseAccess.user_id == user_id
          ).options(selectinload(Course.teacher))

          return query

    def get_review_summary(self, db: Session, course_id: int):
            average = (
                db.query(func.avg(CourseReview.rating))
                .filter(CourseReview.course_id == course_id)
                .scalar()
            )

            total = (
                db.query(func.count(CourseReview.id))
                .filter(CourseReview.course_id == course_id)
                .scalar()
            )

            ratings = (
                db.query(
                    CourseReview.rating,
                    func.count(CourseReview.id)
                )
                .filter(CourseReview.course_id == course_id)
                .group_by(CourseReview.rating)
                .all()
            )

            rating_map = {rating: count for rating, count in ratings}

            rates = []

            for star in range(5, 0, -1):
                count = rating_map.get(star, 0)

                rates.append({
                    "star": star,
                    "count": count,
                    "percent": round((count / total) * 100) if total else 0
                })

            return {
                "average": round(float(average or 0), 1),
                "total": total,
                "rates": rates,
            }

    def get_courses(
        self,
        db: Session,
        filters: CourseFilter
    ):

        query = (
            db.query(
            Course,
            TeacherProfile.firstname,
            TeacherProfile.lastname,
            func.avg(CourseReview.rating).label("rating"),
            func.count(CourseAccess.id).label("students"),
            Discount.percent.label("discount")
        )
            .join(
                TeacherProfile,
                Course.teacher_id == TeacherProfile.id
            )
            .outerjoin(
                CourseReview,
                Course.id == CourseReview.course_id
            )
            .outerjoin(
                CourseAccess,
                Course.id == CourseAccess.course_id
            )
            .outerjoin(
                DiscountCourse ,
                DiscountCourse.course_id == Course.id 
            )
            .outerjoin(
                Discount , 
                DiscountCourse.discount_id == Discount.id
            )
            
            .group_by(
                Course.id,
                TeacherProfile.firstname,
                TeacherProfile.lastname , 
                Discount.percent
            )
        )


        count_query = db.query(func.count(Course.id))

        

        if filters.search:
            query = query.filter(
                Course.title.ilike(f"%{filters.search}%")
            )

            count_query = count_query.filter(
                Course.title.ilike(f"%{filters.search}%")
            )


        if filters.category_id:
            category_ids = self.get_category_children(
                db,
                filters.category_id
            )

            query = query.filter(
                Course.category_id.in_(category_ids)
            )

            count_query = count_query.filter(
                Course.category_id.in_(category_ids)
            )

        if filters.user_id:
            query = query.filter(
                CourseAccess.user_id == filters.user_id
            )

            count_query = count_query.filter(
                CourseAccess.user_id == filters.user_id
            )

        if filters.level:
                    query = query.filter(
                        Course.course_level == filters.level
                    )
        
                    count_query = count_query.filter(
                        Course.course_level == filters.level
                    )

        if filters.teacher_id:
            query = query.filter(
                Course.teacher_id == filters.teacher_id
            )

            count_query = count_query.filter(
                Course.teacher_id == filters.teacher_id
            )

        if filters.is_free :
            query = query.filter(
                Course.is_free == filters.is_free
            )
            count_query = count_query.filter(
                Course.is_free == filters.is_free
            )

        if filters.min_price :
                    query = query.filter(
                        Course.price >= filters.min_price
                    )
                    count_query = count_query.filter(
                        Course.price >= filters.min_price
                    )

        if filters.max_price :
                    query = query.filter(
                        Course.price < filters.max_price
                    )
                    count_query = count_query.filter(
                          Course.price < filters.max_price
                    )
        
        total_items = count_query.scalar()


        

        if filters.sort:
            query = query.order_by(
                self.SORT_MAP[filters.sort]
            )


        

        offset = (filters.page - 1) * filters.page_size

        items = (
            query
            .offset(offset)
            .limit(filters.page_size)
            .all()
        )


        return items, total_items



    # def have_access (self , db:Session , course_id : int ,  user_id : int) : 
    #       query = db.query(Course).join(
    #             CourseAccess ,
    #             CourseAccess.course_id == Course.id
    #       ).filter(
    #             CourseAccess.user_id ==  user_id , 
    #             Course.id == course_id
    #       ).all()

    #       if len(query) == 0 :
    #             return False
    #       return True
    def get_category_children(self,db, category_id):
        categories = [category_id]

        children = db.query(Category.id).filter(
            Category.parent_id == category_id
        ).all()

        categories.extend([c.id for c in children])

        return categories