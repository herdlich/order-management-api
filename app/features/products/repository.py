from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.enums import ProductStatus
from app.exceptions.base import (
    NonExistentPageError,
    PageSizeMustBeGreaterThanZeroError,
    ProductAlreadyExistsError,
    ProductNotFoundError,
)
from app.features.cart_items.models import CartItem
from app.features.products.models import Product
from app.features.products.schemas import ProductFilters


class ProductDatabase:
    @staticmethod
    async def add_product_to_db(session: AsyncSession, product_model: Product):
        try:
            statement_check_product = select(Product).where(Product.product_name == product_model.product_name)
            check_product_name_exists = await session.scalar(statement_check_product)

            if check_product_name_exists is not None:
                raise ProductAlreadyExistsError

            session.add(product_model)
            await session.flush()
            await session.refresh(product_model)

            return product_model

        except Exception as e:
            await session.rollback()
            raise e

    @staticmethod
    async def get_cart_items_and_products_by_cart_id(session: AsyncSession, cart_id: int):
        stmt = (
            select(CartItem, Product)
            .join(Product, CartItem.product_id == Product.product_id)
            .where(CartItem.cart_id == cart_id)
            .with_for_update(of=Product)
        )

        products = await session.execute(stmt)

        return products.all()

    @staticmethod
    async def list_products_from_database(session: AsyncSession, *, page_size: int, filters: ProductFilters) -> list:
        if filters.page < 1:
            raise NonExistentPageError

        if page_size < 1:
            print("page_size must be greater than 0")  # temporary replacement for logs
            raise PageSizeMustBeGreaterThanZeroError

        stmt = select(Product)

        if filters.search is not None:
            stmt = stmt.where(Product.product_name.ilike(f"%{filters.search}%"))

        if filters.min_price is not None:
            stmt = stmt.where(Product.product_cost >= filters.min_price, Product.status != ProductStatus.ARCHIVED)

        if filters.max_price is not None:
            stmt = stmt.where(Product.product_cost <= filters.max_price, Product.status != ProductStatus.ARCHIVED)

        count = await session.scalar(select(Product).where(stmt.whereclause).count())

        sorting = {
            "id": Product.product_id.asc(),
            "price_asc": Product.product_cost.asc(),
            "price_desc": Product.product_cost.desc(),
        }

        stmt = (
            stmt.order_by(sorting[filters.sort], Product.product_id)
            .limit(page_size)
            .offset((filters.page - 1) * page_size)
        )

        result = await session.scalars(stmt)

        return result

    @staticmethod
    async def get_product_by_id(session: AsyncSession, product_id: int) -> Product:
        result = await session.get(
            Product,
            product_id,
            with_for_update=True,
        )

        if result is None:
            raise ProductNotFoundError

        # noinspection PyTypeChecker
        return result

    @staticmethod
    async def update_product_in_database(session: AsyncSession, product: Product) -> Product:
        await session.commit()
        await session.refresh(product)

        return product
