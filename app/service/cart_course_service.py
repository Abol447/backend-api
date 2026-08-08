from app.models.cart_course import CartCourse 
from app.Schema.cart_course import  CartCourseCreate , cart_item , CartCourseUpdate
from app.repositories.base import CRUDBase
from app.exceptions import InternalServerException , NotFoundException , BadRequestException
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.service.cart_service import cart_service 

class CartCourseService : 
    def __init__(self , repo : CRUDBase[CartCourse , CartCourseCreate , CartCourseUpdate]):
        self.repo = repo

    def create_cart_course (self , db : Session , course_id :  cart_item , user_id : int , cart_service : cart_service):
        try : 
            cart_id  = cart_service.get_cart_by_user_id(db , user_id).id
            cart_item = self.repo.filter_by(db,
                cart_id = cart_id ,
                course_id = course_id.course_id
            )
            if cart_item : 
                raise BadRequestException("course is already in cart")
            cart_course_data = CartCourseCreate(
                course_id= course_id.course_id ,
                cart_id= cart_id

            )
            return self.repo.create(db , cart_course_data)
        except HTTPException :
            raise
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to create cart course"    
            )
    def get_cart_courses (self , db : Session):
        try : 
            cart_courses = self.repo.get_all(db)
            if not cart_courses :
                raise NotFoundException(
                    entity= "cart courses"
                )
            return cart_courses
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to get cart courses"    
            )
    
    def get_cart_course (self , db : Session , cart_course_id : int):
        try :
            cart_course = self.repo.get(db , cart_course_id)
            if not cart_course :
                raise NotFoundException(
                    entity= "cart course"
                )
            return cart_course
        except HTTPException:
            raise
        except Exception as e :
            print (e)
            raise InternalServerException(
                message="failed to get cart course"
            )

    def update_cart_course (self , db : Session , cart_course_id : int , cart_course_data : CartCourseUpdate):
        try :
            cart_course = self.get_cart_course(db , cart_course_id)
            return self.repo.update(db , cart_course , cart_course_data)
        except HTTPException:
            raise
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to update cart course"    
            )

    def delete_cart_course (self , db : Session , cart_course_id : int):
        try :
            cart_course = self.get_cart_course(db , cart_course_id)
            return self.repo.delete(db , cart_course.id)
        except HTTPException:
            raise
        except Exception as e :
            print (e)
            raise InternalServerException(
                message="failed to delete cart course"
            )
        
    def filter_by_cart_id (self , db : Session , user_id : int , cart_service : cart_service):
        try :
            cart_id  = cart_service.get_cart_by_user_id(db , user_id).id
            return self.repo.filter_by(db , cart_id = cart_id)
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to get cart courses by cart id"    
            )