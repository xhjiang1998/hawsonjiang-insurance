from typing import List
from uuid import UUID

from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_thread.exception import ChatThreadNotFound
from app.modules.chat_thread.models import ChatThread
from app.modules.chat_thread.repository import ChatThreadRepository


class ChatThreadService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.session = session
        self.agent = agent
        self.repository = ChatThreadRepository(session)

    async def add(self, user_id: int, title: str):
        # 用上下文管理，开启事务，运行完成，自动commit
        async with self.session.begin():
            # 创建一条会话对象
            chat_thread = ChatThread(user_id = user_id, title = title)
            await self.repository.add(chat_thread)
            return chat_thread

    async def list_by_user(self, user_id: int)-> list[ChatThread]:
        return await self.repository.list_by_user(user_id)

    async def remove(self, user_id: int, chat_id: UUID):
        async with self.session.begin():
            # 1.先查询是否有该会话
            chat_thread = await self.repository.required_owner(user_id, chat_id)
            # 2.查询出来，没有抛异常
            if not chat_thread:
                raise ChatThreadNotFound()
            # 3.有直接直接删除
            await self.repository.remove(chat_thread)



    async def rename(self, user_id: int, id: UUID, title: str):
        # 用上下文管理，开启事务，运行完成，自动commit
        async with self.session.begin():
            # 校验当前会话是否属于当前用户
            chat_thread = await self.repository.required_owner(user_id, id)
            if not chat_thread:
                raise ChatThreadNotFound()
            chat_thread.title = title
            # 把 SQL 发给数据库执行（不提交）
            await self.session.flush()
            # 从数据库把最新值重新读回内存对象 chat_thread 并返回
            await self.session.refresh(chat_thread)
            return chat_thread

