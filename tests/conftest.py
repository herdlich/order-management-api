import os

import pytest
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.features.users.models import User

load_dotenv(".env")


@pytest.fixture
async def test_engine():
    database_test_url = os.getenv("DATABASE_TEST_URL")

    if not database_test_url:
        raise RuntimeError("DATABASE_TEST_URL not set")

    engine = create_async_engine(database_test_url)

    yield engine

    await engine.dispose()


@pytest.fixture
async def prepare_db(test_engine):
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db_session(test_engine, prepare_db):
    SessionFactory = async_sessionmaker(
        bind=test_engine,
        expire_on_commit=False,
    )

    async with SessionFactory() as session:
        yield session


@pytest.fixture
async def test_admin(db_session):
    admin = User(
        username="test_admin",
        email="test_admin@test.py",
        password_hash="$argon2hashedpassword",
        role="admin",
    )

    db_session.add(admin)
    await db_session.flush()

    return admin


@pytest.fixture
async def test_user(db_session):
    user = User(
        username="test_user",
        email="test_user@test.py",
        password_hash="$argon2hashedpassword",
        role="user",
    )
    
    db_session.add(user)
    await db_session.flush()

    return user
