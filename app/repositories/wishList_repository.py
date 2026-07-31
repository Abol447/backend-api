from app.models.wishlist import Wishlist
from app.repositories.base import CRUDBase
from app.Schema.wishlist import WishlistCreate , WishlistUpdate
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException , BadRequestException


class WishListRepo(CRUDBase[Wishlist , WishlistCreate , WishlistUpdate]) :
    def __init__(self):
        super().__init__(Wishlist)


    def creat_whishLlist (self , db : Session , wishData : WishlistCreate ):
        try: 
            whish = db.query(Wishlist).filter(
                Wishlist.user_id == wishData.user_id ,
                Wishlist.course_id == wishData.course_id
            ).first()

            if whish : 
                raise BadRequestException("this course is already in course wishList")

            return self.create(db , wishData)
        except Exception as e :
            print (e)
            raise InternalServerException("cant add the course to the wishlist")
    