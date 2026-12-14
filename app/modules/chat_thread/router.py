from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from app.modules.chat_thread.schema import (
    ChatThreadCreateRequest,
    ChatThreadRenameRequest,
    ChatThreadResponse,
)
from app.modules.chat_thread.service import ChatThreadService

router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理接口"])

"""
    请求 A (request1) ──┐
                        ├──▶ .app（全局唯一 FastAPI 实例）──▶ .state.agent（同一个 Agent）
    请求 B (request2) ──┘
    
    
    GET：查询（查会话列表）
    POST：新建（创建新会话）
    PUT：整体替换（一般要把对象所有字段都传过来覆盖）
    PATCH：局部修改（只改其中一两个字段）
    DELETE：删除
"""


def get_service(
        request: Request,
        session: AsyncSession = Depends(get_session)
):
    agent = request.app.state.agent
    return ChatThreadService(session, agent)


@router.post("", response_model=ChatThreadResponse)
async def create_chat_thread(
        body: ChatThreadCreateRequest,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service)
):
    return await service.add(user_id, body.title)


@router.get("", response_model= list[ChatThreadResponse])
async def list_chat_thread(
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service)
):
    return await service.list_by_user(user_id)

@router.patch("/{thread_id}", response_model=ChatThreadResponse)
async def rename_chat_thread(
        thread_id: UUID,
        body: ChatThreadRenameRequest,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    return await service.rename(user_id, thread_id, body.title)


@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_thread(
        thread_id: UUID,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    await service.remove(user_id, thread_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)