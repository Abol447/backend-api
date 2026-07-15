from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.discount_course import DiscountCourse
from app.core.database import get_db
from app.Schema.discount_course import (
    DiscountCourseCreate,
    DiscountCourseResponse
)

from app.service.discountCourse_srvice import DiscountCourseService
from app.repositories.base import CRUDBase



router = APIRouter(
    prefix="/discount-courses",
    tags=["Discount Courses"]
)



def get_discount_course_service():

    return DiscountCourseService(
        CRUDBase(DiscountCourse)
    )



@router.post(
    "",
    response_model=DiscountCourseResponse
)
def create_discount_course(
    data: DiscountCourseCreate,
    db: Session = Depends(get_db),
    service: DiscountCourseService = Depends(
        get_discount_course_service
    )
):

    return service.create_discount_course(
        db,
        data
    )



@router.get(
    "",
    response_model=list[DiscountCourseResponse]
)
def get_discount_courses(
    db: Session = Depends(get_db),
    service: DiscountCourseService = Depends(
        get_discount_course_service
    )
):

    return service.get_discount_courses(
        db
    )



@router.delete(
    "/{discount_course_id}"
)
def delete_discount_course(
    discount_course_id: int,
    db: Session = Depends(get_db),
    service: DiscountCourseService = Depends(
        get_discount_course_service
    )
):

    service.delete_discount_course(
        db,
        discount_course_id
    )


    return {
        "message": "discount removed from course"
    }