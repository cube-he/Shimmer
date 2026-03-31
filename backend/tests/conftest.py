"""测试配置和 Fixtures"""
import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token
from app.main import app


# 使用 SQLite 内存数据库进行测试
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """每个测试前重建数据库"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session():
    """获取测试数据库会话"""
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_session):
    """获取测试 HTTP 客户端"""
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session):
    """创建测试用户"""
    from app.models.user import User
    user = User(
        phone="13800000001",
        nickname="测试用户",
        cooking_skill_level="beginner",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def auth_headers(test_user):
    """获取认证头"""
    token = create_access_token({"sub": str(test_user.id), "phone": test_user.phone})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def test_recipe(db_session, test_user):
    """创建测试食谱"""
    from app.models.recipe import Recipe, RecipeIngredient, CookingStep
    recipe = Recipe(
        author_id=test_user.id,
        title="测试食谱",
        description="这是一个测试食谱",
        category="午餐",
        tags='["测试"]',
        cuisine_type="中餐",
        prep_time=10,
        cook_time=20,
        total_time=30,
        servings=2,
        difficulty="easy",
        calories=300,
        protein=20,
        carbs=30,
        fat=10,
    )
    db_session.add(recipe)
    await db_session.flush()

    db_session.add(RecipeIngredient(
        recipe_id=recipe.id, name="鸡胸肉", amount="200", unit="g",
        category="main", sort_order=0,
    ))
    db_session.add(RecipeIngredient(
        recipe_id=recipe.id, name="盐", amount="", unit="适量",
        category="seasoning", sort_order=1,
    ))
    db_session.add(CookingStep(
        recipe_id=recipe.id, step_number=1,
        instruction="将鸡胸肉洗净切块", duration=5,
    ))

    await db_session.commit()
    await db_session.refresh(recipe)
    return recipe
