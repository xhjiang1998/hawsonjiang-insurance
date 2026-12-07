from unittest import async_case

import uvicorn

from app.core.config import settings

from fastapi import FastAPI



# 日志记录
# configure_logging

# 获取日志记录器

# 初始化FastAPI
app = FastAPI()

@app.get("/healthy")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host = settings.app.host , port  = settings.app.port)