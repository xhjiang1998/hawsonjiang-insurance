import json
from collections.abc import AsyncGenerator

from langchain_core.messages import HumanMessage, AIMessageChunk
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat.schema import ChatRequest
from app.modules.chat_thread.exception import ChatThreadNotFound
from app.modules.chat_thread.repository import ChatThreadRepository

"""
    定义时必须写 self：只要它是类的实例方法，定义时第一个参数必须写 self。
    调用时不用管，会自动传入：你写 chat_service.chat_stream(user_id, req, agent) 时，Python 会自动把 chat_service 这个实例作为第一个参数传给 self。
    不能不写 self 直接用 repository：Python 里没有 Java / JS 那种隐式的 this，不写 self. 直接写 repository 会直接报错。
    
    只有两种特殊装饰器的方法不写 self，但它们都不能直接访问实例属性 self.repository：
        @classmethod（类方法）：第一个参数写 cls，代表类本身而不是实例，只能访问类属性（cls.xxx）。
        @staticmethod（静态方法）：不写 self 也不写 cls，本质上就是借放在类里的普通工具函数，既拿不到实例属性也拿不到类属性。
"""
class ChatService:
    def __init__(self, session: AsyncSession, agent: CompiledStateGraph) -> None:
        self.session = session
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def validate(self, user_id: int, req: ChatRequest) -> None:
        chat_thread = await self.repository.required_owner(user_id, req.thread_id)

        # Python 的真值判断（Truthiness）机制——if 后面不一定非要是 True / False：
        # 在 Python 里：None、0、""、[]、False 都会被当成假（False）；
        # 正常的对象实例（比如查出来的 ChatThread 对象）都会被当成真（True）。
        if not chat_thread:
            raise ChatThreadNotFound()

    async def chat_invoke(self, user_id: int, request: ChatRequest):
        # 0.在开启流之前先做归属校验，失败可直接返回 400 JSON
        await self.validate(user_id, request)

        # 1.组织消息
        _input = {"messages": [HumanMessage(request.message)]}

        # 2.组织config，实现会话记忆
        config = {"configurable": {"thread_id": str(request.thread_id)}}

        # 3. 等待回答
        response = await self.agent.ainvoke(_input, config)

        return response["messages"][-1].content

    async def chat_stream(self, user_id: int, request: ChatRequest)-> AsyncGenerator[str, None]:

        # 1.组织消息
        _input = {"messages": [HumanMessage(request.message)]}

        # 2.组织config，实现会话记忆
        config = {"configurable": {"thread_id": str(request.thread_id)}}

        # 3. 等待回答
        async for chunk, _metadata in self.agent.astream(
            _input,
            config=config,
            stream_mode="messages",
        ):
            if isinstance(chunk, AIMessageChunk) and chunk.content:
                payload = json.dumps({"content": chunk.content},ensure_ascii=False)
                yield f"data: {payload}\n\n"

        yield "data: [DONE]\n\n"



"""
    函数顶格写，直接 import 函数调用；方法写在类里，import 类并创建实例后，用 实例.方法() 调用。
"""
# def chat_stream(self, user_id: int, request: ChatRequest, agent: CompiledStateGraph):
#     """
#     实现流式对话函数
#     :param request: ChatRequest类型，用于组装消息
#     :param agent: 由router传递进来的全局共享agent
#     :return:
#     """
#     self.repository.required_owner(user_id, request.thread_id)
#     return None


