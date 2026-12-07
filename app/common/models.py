from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import datetime
from sqlalchemy import DateTime, func

# 公共映射表模型
class BaseModel(DeclarativeBase):
    """ sqlAIschema的基类，所有数据库表模型都需要继承"""
    def __repr__(self):
        """ 通用的repr，用于控制台输出对象信息"""
        cls_name = self.__class__.__name__
        attrs= {}
        for key, val in vars(self).items():
            if key.startswith('_'):
                continue
            if isinstance(val, datetime):
                attrs[key]=val.strftime('%Y-%m-%d %H:%M:%S')
            else:
                attrs[key]=val
        return f"{cls_name}({attrs})"

# 通用时间戳混入类，这样其他模型就不用重复定义时间字段
class CreateAtMixin(BaseModel):
    """ func.now（）会让数据库在插入时白动生成服务器时间（如 PostgreSQL 的 NOW（））"""
    created_at : Mapped(datetime) = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),  # 默认值
    )

class UpdateAtMixin(BaseModel):
    """ onupdate = func.now（）会在数据行更新的时候，由SQLAIchemy自动更新该字段"""
    created_at : Mapped(datetime) = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

