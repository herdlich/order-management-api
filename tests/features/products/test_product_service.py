from decimal import Decimal
import pytest

from app.features.products.schemas import ProductCreate
from app.features.products.repository import ProductDatabase
from app.features.products.services import ProductService
from app.features.users.models import User
from app.features.users.repository import UserDatabase
from app.enums import ProductStatus
from app.features.products.schemas import ProductUpdate
from app.exceptions.base import ProductNotFoundError, NoPermissionError
from app.features.products.models import Product


async def create_test_products(db_session, product_service, test_admin):
    products = [
        ProductCreate(
            product_name=f"Test product {i}",
            product_cost=Decimal("199.99"),
        )
        for i in range(15)
    ]

    for product in products:
        await product_service.create_product(product, test_admin.user_id)


async def test_happy_product_create_service(db_session, test_admin):
    product_to_create = ProductCreate(
        product_name="Test product",
        product_cost=Decimal("199.99"),
    )

    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    product = await product_service.create_product(product_to_create, test_admin.user_id)

    assert product.product_name == "Test product"
    assert product.product_cost == Decimal("199.99")
    assert product.quantity == 0
    assert product.status == ProductStatus.OUT_OF_STOCK


async def test_happy_product_list_service(db_session, test_admin):
    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    await create_test_products(db_session, product_service, test_admin)

    products_1 = await product_service.list_products(page_number=1)

    assert isinstance(products_1, list)
    assert len(products_1) == 10

    products_2 = await product_service.list_products(page_number=2)

    assert isinstance(products_2, list)
    assert len(products_2) == 5


async def test_happy_product_get_by_id_service(db_session, test_admin):
    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    await create_test_products(db_session, product_service, test_admin)

    product = await product_service.get_product_by_id(product_id=1)

    assert product.product_name == "Test product 0"
    assert product.product_cost == Decimal("199.99")
    assert product.quantity == 0
    assert product.status == ProductStatus.OUT_OF_STOCK


async def test_happy_product_update_service(db_session, test_admin):
    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    await create_test_products(db_session, product_service, test_admin)

    product_update_data = ProductUpdate(
        product_name="Updated product name",
        product_cost=Decimal("299.99"),
        quantity=10,
    )

    updated_product = await product_service.update_product(
        product_id=1,
        data=product_update_data,
        user_id=test_admin.user_id,
    )

    assert updated_product.product_name == "Updated product name"
    assert updated_product.product_cost == Decimal("299.99")
    assert updated_product.quantity == 10
    assert updated_product.status == ProductStatus.IN_STOCK


async def test_happy_product_archive_service(db_session, test_admin):
    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    await create_test_products(db_session, product_service, test_admin)

    archived_product = await product_service.archive_product(
        product_id=1,
        user_id=test_admin.user_id,
    )

    with pytest.raises(ProductNotFoundError):
        await product_service.get_product_by_id(product_id=1)

    actual_product = await db_session.get(Product, 1)

    assert actual_product.status == ProductStatus.ARCHIVED


async def test_product_unarchive_service(db_session, test_admin):
    product_service = ProductService(
        db_session,
        ProductDatabase(),
        UserDatabase(),
    )

    await create_test_products(db_session, product_service, test_admin)

    await product_service.archive_product(
        product_id=1,
        user_id=test_admin.user_id,
    )

    archived_product = await db_session.get(Product, 1)

    assert archived_product.status == ProductStatus.ARCHIVED

    unarchived_product = await product_service.unarchive_product(
        product_id=1,
        user_id=test_admin.user_id,
    )

    actual_product = await db_session.get(Product, 1)

    assert actual_product.status == ProductStatus.OUT_OF_STOCK