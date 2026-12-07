from sqlalchemy.ext.asyncio import AsyncSession

from app.enums import ProductStatus, UserRole
from app.exceptions.base import (
    NoPermissionError,
    ProductAlreadyArchivedError,
    ProductNotFoundError,
    ProductNotInArchiveError,
    UnknownProductCreateError,
)
from app.features.products.models import Product
from app.features.products.repository import ProductDatabase
from app.features.products.schemas import ProductCreate, ProductUpdate
from app.features.users.repository import UserDatabase
from app.features.products.schemas import ProductFilters
from app.core.permissions import ROLE_PERMISSIONS, Permission
from app.features.users.models import User

PAGE_SIZE = 10


class ProductService:
    def __init__(self, session: AsyncSession, product_repository: ProductDatabase, user_repository: UserDatabase):
        self.session = session
        self.product_repository = product_repository
        self.user_repository = user_repository

    async def create_product(self, product_model: ProductCreate, current_user: User):
        permission = Permission.CREATE_PRODUCT

        if permission not in ROLE_PERMISSIONS.get(current_user.role, set()):
            raise NoPermissionError

        product_model_to_db = Product(
            product_name=product_model.product_name,
            product_cost=product_model.product_cost,

        )

        created_product = await self.product_repository.add_product_to_db(self.session, product_model_to_db)

        if not created_product:
            raise UnknownProductCreateError
        
        await self.session.commit()

        return created_product

    async def list_products(self, filters: ProductFilters) -> list[Product]:
        products = await self.product_repository.list_products_from_database(
            self.session,
            page_size=PAGE_SIZE,
            filters=filters,
        )

        return products

    async def get_product_by_id(self, product_id: int) -> Product:
        product = await self.product_repository.get_product_by_id(self.session, product_id)

        if product.status == ProductStatus.ARCHIVED:
            raise ProductNotFoundError

        return product

    async def update_product(self, product_id: int, data: ProductUpdate, current_user: User):
        permission = Permission.UPDATE_PRODUCT

        if permission not in ROLE_PERMISSIONS.get(current_user.role, set()):
            raise NoPermissionError

        product = await self.product_repository.get_product_by_id(self.session, product_id)

        update_data = data.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(product, field, value)

        return await self.product_repository.update_product_in_database(self.session, product)

    async def archive_product(self, user_id: int, product_id: int):
        permission = Permission.UPDATE_PRODUCT

        if permission not in ROLE_PERMISSIONS.get(current_user.role, set()):
            raise NoPermissionError

        product = await self.product_repository.get_product_by_id(self.session, product_id)

        if product.status == ProductStatus.ARCHIVED:
            raise ProductAlreadyArchivedError

        product.status = ProductStatus.ARCHIVED

        await self.session.commit()

    async def unarchive_product(self, user_id: int, product_id: int) -> None:
        permission = Permission.UPDATE_PRODUCT

        if permission not in ROLE_PERMISSIONS.get(current_user.role, set()):
            raise NoPermissionError

        product = await self.product_repository.get_product_by_id(self.session, product_id)

        if product.status != ProductStatus.ARCHIVED:
            raise ProductNotInArchiveError

        product.status = (ProductStatus.IN_STOCK if product.quantity > 0 else ProductStatus.OUT_OF_STOCK)

        await self.session.commit()
