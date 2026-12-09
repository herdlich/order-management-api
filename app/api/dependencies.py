from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.enums import UserRole
from app.features.cart_items.repository import CartItemDatabase
from app.features.cart_items.services import CartItemService
from app.features.carts.repository import CartDatabase
from app.features.carts.services import CartService
from app.features.orders.repository import OrderDatabase
from app.features.orders.services import OrderService
from app.features.products.repository import ProductDatabase
from app.features.products.services import ProductService
from app.features.users.models import User
from app.features.users.repository import UserDatabase
from app.features.users.services import UserService
from app.security.jwt_tokens import oauth2_scheme


async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
        session: Annotated[AsyncSession, Depends(get_session)],
        user_repository: Annotated[UserDatabase, Depends(UserDatabase)],
        cart_repository: Annotated[CartDatabase, Depends(CartDatabase)],
):
    service = UserService(session, user_repository, cart_repository)

    user = await service.get_user_by_token(token)

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_roles(*roles: UserRole):
    async def check_role(
        current_user: CurrentUser,
    ):
        if current_user.role not in roles:
            raise PermissionError("Access denied")

        return current_user

    return check_role



async def get_user_service(session: Annotated[AsyncSession, Depends(get_session)],
                           user_repository: Annotated[UserDatabase, Depends(UserDatabase)],
                           cart_repository: Annotated[CartDatabase, Depends(CartDatabase)], ) -> UserService:
    return UserService(session, user_repository, cart_repository)


async def get_product_service(session: Annotated[AsyncSession, Depends(get_session)],
                              product_repository: Annotated[
                                  ProductDatabase, Depends(ProductDatabase)],
                              user_repository: Annotated[UserDatabase, Depends(UserDatabase)]) -> ProductService:
    return ProductService(session, product_repository, user_repository)


async def get_cart_service(session: Annotated[AsyncSession, Depends(get_session)],
                           cart_repository: Annotated[CartDatabase, Depends(CartDatabase)],
                           cart_item_repository: Annotated[
                               CartItemDatabase, Depends(CartItemDatabase)], ) -> CartService:
    return CartService(session, cart_repository, cart_item_repository)


async def get_cart_item_service(session: Annotated[AsyncSession, Depends(get_session)],
                                cart_item_repository: Annotated[
                                    CartItemDatabase, Depends(CartItemDatabase)],
                                cart_repository: Annotated[CartDatabase, Depends(CartDatabase)],
                                product_repository: Annotated[
                                    ProductDatabase, Depends(ProductDatabase)], ) -> CartItemService:
    return CartItemService(session, cart_item_repository, cart_repository, product_repository)


async def get_order_service(session: Annotated[AsyncSession, Depends(get_session)],
                            order_repository: Annotated[OrderDatabase, Depends(OrderDatabase)],
                            cart_repository: Annotated[CartDatabase, Depends(CartDatabase)],
                            cart_item_repository: Annotated[CartItemDatabase, Depends(CartItemDatabase)],
                            product_repository: Annotated[ProductDatabase, Depends(ProductDatabase)]) -> OrderService:
    return OrderService(session, order_repository, cart_repository, cart_item_repository, product_repository)
