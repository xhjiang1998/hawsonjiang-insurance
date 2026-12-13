from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_thread.exception import ChatThreadNotFound
from app.modules.chat_thread.models import ChatThread
from app.modules.chat_thread.repository import ChatThreadRespository


class ChatThreadService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self._session = session
        self._agent = agent
        self._repository = ChatThreadRespository(session)

async def add(self, user_id: int, title: str):
    # 用上下文管理，开启事务，运行完成，自动commit
    async with self.session.begin():
        # 创建一条会话对象
        chat_thread = ChatThread(user_id = user_id, title = title)
        await self._repository.add(chat_thread)
        return chat_thread

async def list_by_user(self, user_id: int)->ChatThread:
    return await self._repository.list_by_user(user_id)

async def remove(self, user_id: int, chat_id: int):
    async with self.session.begin():
        # 1.先查询是否有该会话
        chat_thread = await self._repository.select(user_id, chat_id)
        await self._repository.remove(chat_thread) if chat_thread else raise ChatThreadNotFound()


async def rename(self, user_id: int, id: str, title: str):
    # 用上下文管理，开启事务，运行完成，自动commit
    async with self.session.begin():
        # 校验当前会话是否属于当前用户
        chat_thread = self._repository.required_owner(user_id, title)
        if not chat_thread:
            raise ChatThreadNotFound()
        title = chat_thread.title


