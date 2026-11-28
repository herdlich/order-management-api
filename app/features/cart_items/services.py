from sqlalchemy.ext.asyncio import AsyncSession

from app.enums import ProductStatus
from app.exceptions.base import (
    CartItemNotFoundError,
    PermissibleQuantityExceededError,
    ProductNotFoundError,
    CartNotFoundError,
)
from app.features.cart_items.models import CartItem
from app.features.cart_items.repository import CartItemDatabase
from app.features.cart_items.schemas import CartItemCreate
from app.features.carts.repository import CartDatabase
from app.features.products.repository import ProductDatabase


class CartItemService:
    def __init__(self, session: AsyncSession, cart_item_repository: CartItemDatabase, cart_repository: CartDatabase,
                 product_repository: ProductDatabase):
        self.session = session
        self.cart_item_repository = cart_item_repository
        self.cart_repository = cart_repository
        self.product_repository = product_repository

    async def add_cart_item(self, cart_item_model: CartItemCreate, user_id: int) -> CartItem | None:
        try:
            product = await self.product_repository.get_product_by_id(self.session, cart_item_model.product_id)

            if product is None or product.status == ProductStatus.ARCHIVED:
                raise ProductNotFoundError

            cart = await self.cart_repository.get_cart_by_user_id(self.session, user_id)

            if cart is None:
                cart = await self.cart_repository.create_cart(self.session, user_id)

            existing_item = await self.cart_item_repository.get_cart_item_by_cart_and_product_ids(
                self.session,
                cart.cart_id,
                product.product_id,
            )

            total_quantity = (
                existing_item.quantity if existing_item else 0
            ) + cart_item_model.quantity

            if product.quantity < total_quantity:
                raise PermissibleQuantityExceededError

            cart_item_model_to_db = CartItem(
                cart_id=cart.cart_id,
                product_id=cart_item_model.product_id,
                quantity=cart_item_model.quantity,
            )

            created_cart_item = await self.cart_item_repository.add_or_increment(self.session, cart_item_model_to_db)

            total_cost = product.product_cost * cart_item_model.quantity

            cart.total_cost += total_cost

            self.session.add(created_cart_item)

            await self.session.commit()
            await self.session.refresh(created_cart_item)

            return created_cart_item



        except Exception:
            await self.session.rollback()
            raise

    async def delete_cart_item(self, user_id, cart_item_id):
        cart = await self.cart_repository.get_cart_by_user_id(self.session, user_id)

        if cart is None:
            raise CartNotFoundError

        cart_item = await self.cart_item_repository.get_cart_item_with_its_product(self.session, cart_item_id)

        if cart_item is None or cart_item.cart_id != cart.cart_id:
            raise CartItemNotFoundError

        total_cost = cart_item.product.product_cost * cart_item.quantity

        cart.total_cost -= total_cost

        await self.session.delete(cart_item)

        await self.session.commit()

    async def set_cart_item_quantity(self, user_id: int, cart_item_id: int, quantity: int) -> None:
        cart_item = await self.cart_item_repository.get_cart_item_by_its_id(self.session, cart_item_id)

        if cart_item is None:
            raise CartItemNotFoundError

        product = await self.product_repository.get_product_by_id(self.session, cart_item.product_id)

        if product.quantity < quantity:
            raise PermissibleQuantityExceededError

        await self.cart_item_repository.set_cart_item_quantity_by_its_id(
            self.session,
            user_id,
            cart_item_id,
            quantity,
        )

        await self.session.commit()
