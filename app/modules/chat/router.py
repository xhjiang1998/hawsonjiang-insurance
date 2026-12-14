from typing import Annotated

from fastapi import APIRouter, Depends, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import StreamingResponse

from app.infra.database import get_session
from app.modules.chat.service import ChatService
from .schema import ChatRequest

router = APIRouter(prefix="/api/v1/chat", tags=["AI对话接口"])


def get_chat_service(
        http_request: Request,
        session: AsyncSession = Depends(get_session)
):
    # 创建ChatService，任何地方可以复用获取聊天的service
    agent = http_request.app.state.agent
    return ChatService(session, agent)

@router.post("",)
async def chat(request: ChatRequest,
               user_id: Annotated[int,Header(alias=('x-user-id'))],
               service: ChatService = Depends(get_chat_service)):
    # 0.在开启流之前先做归属校验，失败可直接返回 400 JSON
    await service.validate(user_id, request)
    return StreamingResponse(service.chat_stream(user_id, request),
                             media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache",
                                      "X-Accel-Buffering": "no",},
                             )