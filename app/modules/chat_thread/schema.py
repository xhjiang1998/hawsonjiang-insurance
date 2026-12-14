
"""
chat_thread（会话管理）= 网页左侧的“对话列表”
chat（AI 对话）= 网页右侧的“聊天输入框”
"""
from datetime import datetime
from uuid import UUID

from pydantic import Field, BaseModel

from app.common.schemas import BaseSchema


class ChatThreadCreateRequest(BaseModel):
    """ 创建会话请求（title可选，不传默认新对话）"""
    title: str = Field(default = "新对话", min_length=1, max_length=100)

class ChatThreadRenameRequest(BaseModel):
    """ 重命名会话请求 """
    title: str = Field(min_length=1, max_length=100)

class ChatThreadResponse(BaseSchema):
    """ 对应的是 chat_threads 表（会话目录），只描述这个会话窗口本身的元信息（ID、所属用户、标题、时间）不返回大模型响应内容 """
    id: UUID
    user_id: int
    title: str
    created_at: datetime
    updated_at: datetime