from app.models.cart import Cart
from app.repositories.base import CRUDBase
from app.Schema.cart import CartCreate , CartUpdate
from sqlalchemy.orm import Session
from app.exceptions import InternalServerException , NotFoundException
from fastapi import HTTPException

class cart_service :
    def __init__(self , repo : CRUDBase[Cart , CartCreate , CartUpdate]):
        self.repo = repo

    def create_cart (self ,  db : Session , cart_data : CartCreate) : 
        try : 
            return self.repo.create(db, cart_data)
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to create cart"    
            )
    def get_cart (self, db: Session , cart_id : int) : 
        try : 
            cart =  self.repo.get(db, cart_id)
            if not cart :
                raise NotFoundException(
                    entity= "cart"
                )
        except HTTPException:
            raise
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to get cart"    
            )
    def get_carts (self , db : Session) :
        try : 
            carts = self.repo.get_all(db)
            if not carts :
                raise NotFoundException(
                    entity= "carts"
                )
        except HTTPException:
            raise
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to get carts"    
            )
    def update_cart (self , db : Session , cart_id : int , cart_data : CartUpdate) :
        try : 
            cart = self.get_cart(db , cart_id)
            return self.repo.update(db , cart , cart_data)
        except HTTPException:
            raise
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to update cart"    
            )
    def delete_cart (self , db : Session , cart_id : int) :
        try : 
            cart = self.get_cart(db , cart_id)
            return self.repo.delete(db , cart)
        except HTTPException:
            raise
        except Exception as e :
            print (e) 
            raise InternalServerException(
                message="failed to delete cart"    
            )
    
    def get_cart_by_user_id (self , db : Session , user_id : int) :
        try : 
            print(user_id)
            cart = self.repo.filter_by(db , user_id = user_id)
            if not cart :
                raise NotFoundException(
                    entity= "cart"
                )
            return cart[0]
        except HTTPException:
            raise
        except Exception as e :
            print (e) 
            print(type(e))
            raise InternalServerException(
                message="failed to get cart by user id"    
            )