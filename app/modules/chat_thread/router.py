from typing import Annotated

from fastapi import Request, Depends, Header

from fastapi import APIRouter

from app.modules.chat_thread.service import ChatThreadService

router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理接口"])

def get_service(
        request: Request,
        session: AsyncSession = Depends(get_session)
):
    agent = request.state.agent
    return ChatThreadService(session, agent)

@router.post("", response_model= ChatThreadResponse)
async def create_chat_thread(
        request: Request,
        user_id: Annotated[int, Header(alias = "x-user-id")],
        service: ChatThreadService = Depends(get_service)
):
