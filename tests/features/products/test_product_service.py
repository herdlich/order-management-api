from decimal import Decimal

from app.features.products.schemas import ProductCreate
from app.features.products.repository import ProductDatabase
from app.features.products.services import ProductService
from app.features.users.models import User
from app.features.users.repository import UserDatabase


async def test_happy_product_create_service(db_session):
    admin = User(
        username="product_admin",
        email="product_admin@test.py",
        password_hash="$argon2hashedpassword",
        role="admin",
    )
    db_session.add(admin)
    await db_session.flush()

    product_to_create = ProductCreate(
        product_name="Test product",
        product_cost=Decimal("199.99"),
    )

    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    product = await product_service.create_product(product_to_create, admin.user_id)

    assert product.product_name == "Test product"
    assert product.product_cost == Decimal("199.99")
    assert product.quantity == 0