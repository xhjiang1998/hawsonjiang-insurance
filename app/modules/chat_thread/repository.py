from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_thread.models import ChatThread


class ChatThreadRepository():

    def __init__(self, session: AsyncSession):
        # 注意这里必须是传入的 session，不是 AsyncSession。数据库靠session & chatThread完成增删改查
        self.session = session

    async def required_owner(self, user_id: int , id: UUID) -> ChatThread | None:
        """
        校验指定会话是否属于指定用户
        self.session.scalar(...) 的作用是取第一条记录，所以返回值只有两种可能（就是你写的返回类型 ChatThread | None）：
        :param self:
        :param user_id: 用户id
        :param id: 会话id
        """
        return await self.session.scalar(
            select(ChatThread).where(ChatThread.id == id,
                                     ChatThread.user_id == user_id)
        )

    async def add(self, chat_thread: ChatThread)->ChatThread:
        self.session.add(chat_thread)
        await self.session.flush()  # 1. 先把 INSERT 发给数据库执行（但还不提交事务）
        await self.session.refresh(chat_thread)  # 2. 把数据库自动生成的 created_at / updated_at 读回对象
        return chat_thread

    async def list_by_user (self , user_id: int) -> list[ChatThread]:
        scalar_result = await self.session.scalars(
            select(ChatThread).where(ChatThread.user_id == user_id).order_by(ChatThread.updated_at.desc(),
                                                                             ChatThread.created_at.desc()))
        return list(scalar_result)

    async def remove(self, chat_thread: ChatThread)->None:
        await self.session.delete(chat_thread)