from contextlib import asynccontextmanager
import uvicorn
from starlette.responses import JSONResponse
from fastapi import FastAPI, Request

from app.agent.insurance_advisor import init_insurance_agent
from app.core.config import settings
from app.modules.chat.router import router as chat_router
from app.modules.chat_thread.router import router as chat_thread_router
from app.core.exceptions import ApplicationError
from app.core.logging import configure_logging, get_logger

# 1. 给整个项目的日志系统做全局初始化设置
configure_logging(settings.logging.level)
# 2. 拿到一个属于当前这个 .py 文件的日志记录器对象
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"【{settings.app.name}】应用启动中...")
    from app.infra.database import check_database, close_database
    from app.infra.checkpointer import init_checkpointer, close_checkpointer

    try:
        # 1.初始化数据库连接池
        await check_database()
        # 2.初始化Checkpointer
        checkpointer = await init_checkpointer()
        # 3.初始化Agent,并将其保存在FastAPI的全局State中，一切进入FastAPI的请求都共享这个State
        app.state.agent = await init_insurance_agent(checkpointer)
        yield
    finally:
        logger.info("应用关闭中... ")
        # 5.关闭数据库连接池
        await close_database()
        # 6.关闭Checkpointer连接池
        await close_checkpointer()


# 初始化FastAPI
app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan
)

app.include_router(chat_router)
app.include_router(chat_thread_router)

@app.exception_handler(ApplicationError)
async def application_error(request:Request, exc: ApplicationError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )

if __name__ == "__main__":
    uvicorn.run(app, host=settings.app.host, port=settings.app.port)
