from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine, create_async_engine
from app.core.config import settings
from app.core.logging import get_logger
from sqlalchemy import text
# 注意：必须先导入模型类，BaseModel.metadata 才能扫描到它们
from app.common.models import BaseModel
from app.modules.chat_thread.models import ChatThread  # noqa: F401
from app.modules.product.models import Product  # noqa: F401


logger = get_logger(__name__)

# 1. 数据库连接地址
if not settings.db or not settings.db.url:
    raise RuntimeError("db.url未配置，初始化数据库失败！")
DATABASE_URL = settings.db.url

# 2. 创建异步数据库引擎
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=settings.db.echo,                  # 是否打印SQL语句
    pool_size=settings.db.pool_size,        # 连接池中长期保留的连接数
    max_overflow=settings.db.max_overflow,  # 连接池满后，允许临时创建的额外连接数
    pool_timeout=settings.db.pool_timeout,  # 获取连接的最长等待时间，单位：秒
    pool_recycle=settings.db.pool_recycle,  # 连接存活超过该时间后，在下次取出时重新创建
    pool_pre_ping=True,                     # 从连接池取出连接时，先检查连接是否有效
)
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """ 为每个 FastAPI 请求创建独立的 AsyncSession，适用于依赖注入。"""
    async with AsyncSession(engine, expire_on_commit = False) as session:
        # return session：把东西交出去，函数立刻结束。yield session：把东西暂时“借”出去用，函数在这里暂停；等外面用完了，再回到 yield 后面继续做收尾清理。
        yield session


async def check_database() -> None:
    """应用启动时检查数据库连通性"""
    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))
        # 自动创建继承了BaseModel的model表
        await conn.run_sync(BaseModel.metadata.create_all)
    logger.info("数据库连接检查成功")


async def close_database() -> None:
    """应用关闭时释放数据库连接池"""
    await engine.dispose()
    logger.info("数据库连接池已关闭")