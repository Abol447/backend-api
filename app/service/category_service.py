from app.repositories.base import CRUDBase
from app.models.category import Category
from app.Schema.category import categoryCreate, categoryUpdate



class CategoryService:
    def __init__(self, repo: CRUDBase[Category, categoryCreate, categoryUpdate]):
        self.repo = repo

    def get_category(self, db, category_id: int):
        return self.repo.get(db, category_id)
    
    def get_categories(self, db):
        return self.repo.get_all(db)
    
    def create_category(self, db, category_data: categoryCreate):
        return self.repo.create(db, category_data)
    
    def update_category(self, db, category_id: int, category_data: categoryUpdate):
        db_category = self.repo.get(db, category_id)
        if not db_category:
            return None
        update_data = category_data.model_dump(exclude_unset=True)
        return self.repo.update(db, db_category, update_data)
    
    def delete_category(self, db, category_id: int):
        db_category = self.repo.get(db, category_id)
        if not db_category:
            return False
        return self.repo.delete(db, db_category)
    
    def get_category_by_parent_id(self, db, parent_id: int):
        return self.repo.filter_by(db, parent_id=parent_id)
    