from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_thread.models import ChatThread


class ChatThreadRepository():

    def __init__(self, session: AsyncSession):
        # 注意这里必须是传入的 session，不是 AsyncSession
        self.session = session

    async def required_owner(self, user_id: int , id: UUID) -> ChatThread | None:
        """
        校验指定会话是否属于指定用户
        self.session.scalar(...) 的作用是取第一条记录，所以返回值只有两种可能（就是你写的返回类型 ChatThread | None）：
        :param self:
        :param user_id: 用户id
        :param id: 会话id
        :return:
        """
        return await self.session.scalar(
            select(ChatThread).where(ChatThread.id == id,
                                     ChatThread.user_id == user_id)
        )