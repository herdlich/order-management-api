from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.base import (
    NoPermissionError,
    UnauthorizedError,
    UnknownUserCreateError,
)
from app.features.carts.repository import CartDatabase
from app.features.users.models import User
from app.features.users.repository import UserDatabase
from app.features.users.schemas import TokenResponse, UserCreate, UserLogin
from app.security.jwt_tokens import create_access_token, decode_access_token
from app.security.password import hash_password


class UserService:
    def __init__(self, session: AsyncSession, user_repository: UserDatabase, cart_repository: CartDatabase):
        self.session = session
        self.user_repository = user_repository
        self.cart_repository = cart_repository

    async def create_user(self, user_data: UserCreate):
        password_hash = hash_password(user_data.password)

        user_data_to_db = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=password_hash,
        )

        created_user = await self.user_repository.add_user_to_db(self.session, user_data_to_db)

        if not created_user:
            raise UnknownUserCreateError

        await self.cart_repository.create_cart(self.session, created_user.user_id)

        await self.session.commit()

        return created_user

    async def login_user(self, user_data: UserLogin):
        user = await self.user_repository.check_user_login(self.session, user_data)

        token = await create_access_token(user.user_id)

        return TokenResponse(
            access_token=token,
            token_type="bearer",
        )

    async def get_user_by_token(self, token):
        user_id = await decode_access_token(token)

        if not isinstance(user_id, int):
            raise UnauthorizedError

        user = await self.user_repository.get_user_by_id(self.session, user_id)

        if user is None:
            raise UnauthorizedError

        return user

    async def set_role(self, current_user: User, user_id: int, role: str) -> None:
        try:
            if not await self.user_repository.check_is_admin(self.session, current_user.user_id):
                raise NoPermissionError

            updated_user = await self.user_repository.set_role_to_db(self.session, user_id, role)

            await self.session.commit()

            return updated_user

        except Exception:
            raise