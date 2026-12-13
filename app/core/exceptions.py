class ApplicationError(Exception):
    """项目业务异常基类"""

    status_code: int = 500
    code: str = "INTERNAL_ERROR"
    message: str = "服务器内部错误"

    def __init__(self, message: str | None = None) -> None:
        # 允许抛出时临时覆盖默认提示，比如 raise ChatThreadNotFound("会话已删除")
        if message is not None:
            self.message = message
        super().__init__(self.message)