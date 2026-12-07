from sqlalchemy.orm import DeclarativeBase

from app.modules.product.models import Product


class ProductRepository(DeclarativeBase):
    def query_by_category(self, category:str|None) -> list[Product]:
        return "1"
