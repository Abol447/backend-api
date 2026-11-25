from fastapi import APIRouter, Depends 
from app.repositories.base import CRUDBase
from app.models.cart_course import CartCourse
from app.Schema.cart_course import CartCourseCreate , CartCourseResponse , cart_item
from sqlalchemy.orm import Session
from app.core.database import get_db 
from app.service.cart_course_service import CartCourseService
from app.dependencies.auth import get_current_user, require_roles
from app.models.cart import Cart
from app.service.cart_service import cart_service
from app.routers.cart_router import get_cart_service

router = APIRouter (
    prefix= "/cart-course",
    tags= ["cart_course"]
)
def get_cart_course_service () :
    repo = CRUDBase(CartCourse)
    return CartCourseService(repo)

@router.post("/" , response_model= CartCourseResponse)
def creat_cart_course (
    course_id  : cart_item ,
    db : Session  = Depends(get_db),
    service  : CartCourseService = Depends (get_cart_course_service),
    user : dict = Depends(get_current_user),
    cart_service : cart_service = Depends (get_cart_service)
):
    return service.create_cart_course(db , course_id ,user["sub"] , cart_service)

@router.get("/{id}", dependencies=[Depends(require_roles("admin"))], response_model= CartCourseResponse) 
def get_cart_course (
    id : int ,
    db : Session  = Depends(get_db),
    service : CartCourseService = Depends (get_cart_course_service)
):
    return service.get_cart_course(db, id)

@router.get("/", dependencies=[Depends(require_roles("admin"))], response_model= list[CartCourseResponse])
def get_cart_courses (
    db : Session = Depends (get_db),
    service : CartCourseService = Depends (get_cart_course_service)
):
    return service.get_cart_courses(db)

@router.put("/{id}", dependencies=[Depends(require_roles("admin"))], response_model= CartCourseResponse)
def update_course_cart (
    id : int , 
    data : CartCourseCreate ,
    db : Session = Depends(get_db) ,
    service : CartCourseService = Depends(get_cart_course_service)
):
    return service.update_cart_course(db , id , data)

@router.delete("/{id}", dependencies=[Depends(require_roles("admin"))], response_model= CartCourseResponse)
def delete_cart_course (
    id : int ,
    db : Session = Depends(get_db) ,
    service : CartCourseService = Depends(get_cart_course_service)
):
    return service.delete_cart_course(db , id)

# @router.get("/cart/{cart_id}" , response_model= list[CartCourseResponse])
# def get_cart_courses_by_cart_id (
#     cart_id : int ,
#     db : Session = Depends(get_db) ,
#     service : CartCourseService = Depends(get_cart_course_service)
# ):
#     return service.filter_by_cart_id(db , cart_id)

@router.get("/cart/items" , response_model= list[CartCourseResponse])
def get_cart_items (
    db :Session = Depends(get_db),
    cart_service : cart_service = Depends(get_cart_service) , 
    cart_course_service : CartCourseService = Depends(get_cart_course_service),
    user : dict = Depends(get_current_user)
):
    return cart_course_service.filter_by_cart_id(db , user["sub"] , cart_service) 