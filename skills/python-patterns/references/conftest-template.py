"""Adaptable FastAPI + SQLAlchemy async fixtures (Python 3.11+).

Replace the imports below with your application's actual module paths. This template assumes
an async-generator get_db dependency and an application whose lifespan is safe in the test
environment. Override external startup resources separately if necessary. SQLite does not
establish production-database locking/type behavior. Install the matching dev dependency group.
"""

import pytest
import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from myservice.domain.users import Role, User
from myservice.infra.database import Base, get_db

# Application-specific imports: adapt these paths and names before use.
from myservice.main import app
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with AsyncSession(engine, expire_on_commit=False) as session:
            yield session
    finally:
        await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session):
    previous_overrides = app.dependency_overrides.copy()

    async def override_db():
        yield db_session

    app.dependency_overrides[get_db] = override_db
    try:
        async with (
            LifespanManager(app) as manager,
            AsyncClient(
                transport=ASGITransport(app=manager.app), base_url="http://test"
            ) as test_client,
        ):
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


@pytest.fixture
def user_factory(db_session):
    async def create_user(**overrides):
        values = {"name": "Test User", "email": "test@example.com", "role": Role.MEMBER}
        user = User(**(values | overrides))
        db_session.add(user)
        await db_session.commit()
        return user

    return create_user
