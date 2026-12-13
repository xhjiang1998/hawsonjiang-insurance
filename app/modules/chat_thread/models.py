from uuid import UUID, uuid4

from sqlalchemy import BigInteger, String, Uuid
from sqlalchemy.orm import mapped_column, Mapped

from app.common.models import BaseModel, CreateAtMixin, UpdateAtMixin


class ChatThread(BaseModel, CreateAtMixin, UpdateAtMixin):
    """
        用户对话会话表
        多继承
            继承 BaseModel：告诉 SQLAlchemy “我是一张数据库表模型”。
            继承 CreateAtMixin, UpdateAtMixin：相当于“白嫖”了你公共基类里的 created_at 和 updated_at 两个时间字段，不用每张表重复写一遍。
    """
    __tablename__ = 'chat_threads'
    # SQLAlchemy 2.0 标准写法: 字段名: Mapped[Python里用的类型] = mapped_column(数据库里的列类型, 约束/默认值)
    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),     # Uuid → 数据库的 UUID 类型
        primary_key=True,
        default=uuid4       # uuid4：一个函数，每次调用 uuid4() 都会随机生成一个全新的 UUID。
    )
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    title: Mapped[str] = mapped_column(String(200),default='新对话')