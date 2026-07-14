from app.core.database import get_db
from app.models.course import Course
from app.repositories.base import CRUDBase 
from app.service.course_service import CourseService
from app.Schema.course import CourseCreate , CourseResponse , CourseUpdate 
from fastapi import APIRouter , Depends , File ,UploadFile
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user , require_roles
from app.service.accsess_service import CourseAccess , AccessService
from app.service.teacher_service import teacherService , Teacher
from app.service.review_service import CourseReviewService , CourseReview

router = APIRouter(
    prefix= "/course" , 
    tags=["course"]
)


def get_review_service():
    repo = CRUDBase(CourseReview)
    return CourseReviewService(repo)


def get_access_service():
    repo = CRUDBase(CourseAccess)
    return AccessService(repo)


def get_teacher_service():
    repo = CRUDBase(Teacher)
    return teacherService(repo)


def get_course_service(
    review_service: CourseReviewService = Depends(get_review_service),
    access_service: AccessService = Depends(get_access_service),
    teacher_service: teacherService = Depends(get_teacher_service),
):
    repo = CRUDBase(Course)
    return CourseService(
        repo,
        review_service,
        access_service,
        teacher_service,
    )

@router.post("/", response_model=CourseResponse)
def create_course(
    course_data: CourseCreate = Depends(CourseCreate.as_form),
    banner_file : UploadFile = File(...),
    trailer_file : UploadFile = File(...) ,
    db: Session = Depends(get_db),
    _ : dict = Depends(require_roles(["teacher"])),
    service: CourseService = Depends(get_course_service)
):
    return service.create_course(db,course_data,banner_file , trailer_file)


@router.put("/id" , response_model= CourseResponse)
def update_course(
    id : int ,
    course_data :   CourseUpdate = Depends(CourseUpdate.as_form),
    banner_file : UploadFile = File(None), 
    trailer_file : UploadFile = File(None) ,
    _ : dict = Depends(require_roles(*["teacher"])),
    service: CourseService = Depends(get_course_service) ,

    db :Session = Depends(get_db)

):
    return service.update_course(db,id , course_data , banner_file , trailer_file )

@router.get("/id" , response_model=CourseResponse)
def get_course(
    id:int ,
    service: CourseService = Depends(get_course_service) ,    
    db : Session = Depends(get_db)
):
    return service.get_course(db,id)

@router.get("/" , response_model=list[CourseResponse])
def get_courses(
    service: CourseService = Depends(get_course_service) ,
    db : Session = Depends(get_db)
):
    return service.get_courses(db)

@router.delete("/id" , response_model=CourseResponse)
def delete_course(
    id:int ,
    service: CourseService = Depends(get_course_service) ,
    db : Session = Depends(get_db),
    _ : dict = Depends(require_roles(*["teacher" , "admin"])),
    
):
    return service.delete_course(db,id)

@router.get("/teacher_id" , response_model= list[CourseResponse])
def get_teacher_courses (
    id : int ,
    service: CourseService = Depends(get_course_service) ,
    db : Session = Depends(get_db)
):
    return service.get_by_teacher_id(db,id)

@router.get("/category/category_id" , response_model= list[CourseResponse])
def get_teacher_courses (
    category_id : int , 
    service: CourseService = Depends(get_course_service) ,
    db : Session = Depends(get_db)
):
    return service.get_by_teacher_id(db,category_id)