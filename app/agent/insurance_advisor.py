# 加载环境变量
from langgraph.types import Checkpointer
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.graph.state import CompiledStateGraph

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

SYSTEM_PROMPT = """
你是“安心保”的智能保险顾问。
你需要使用专业、准确、容易理解的语言回答用户的保险问题。
当信息不足时，应先向用户追问，不要编造保险产品或保障内容。
当用户询问保险条款问题时，必须调用工具查询条款，然后根据条款回答，不能自己编造。
"""

async def init_insurance_agent(checkpointer : Checkpointer) -> CompiledStateGraph:
    # 初始化模型
    model = init_chat_model(
        settings.llm.chat_model,
        model_provider=settings.llm.model_provider,
        base_url = settings.llm.base_url,
        api_key = settings.llm.api_key,
    )


    # 初始化工具
    tools = []

    # 绑定模型、工具、checkpointer
    agent = create_agent(model, tools, system_prompt=SYSTEM_PROMPT, checkpointer=checkpointer )

    logger.info("保险顾问 Agent 初始化完毕")

    return agent

