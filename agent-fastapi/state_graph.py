import asyncio
from typing import cast, Any
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.postgres import AsyncPostgresStore
from langchain_core.messages.tool import tool_call, ToolMessage
from functools import partial
from tool import client
from langchain_community.chat_models.tongyi import ChatTongyi
import os
from dotenv import load_dotenv
load_dotenv()
QWEN_API= os.getenv("QWEN_API")
DEEP_API = os.getenv("DEEPSEEK_API")
from langchain_deepseek import ChatDeepSeek

#模型参数传递
tongyi=ChatDeepSeek(
    model="deepseek-v4-pro",
    api_key=DEEP_API,
    streaming=True, #开启流式输出

)

#获取经纬度接口专用
tongyi_max=ChatTongyi(
    model="qwen-max",
    api_key=QWEN_API,
)

from typing_extensions import TypedDict,Annotated
from langchain_core.messages import BaseMessage, SystemMessage,AIMessage
from  langgraph.graph import add_messages,StateGraph,START,END
from langchain_core.tools import BaseTool
from langchain_core.runnables import Runnable
from langchain_core.language_models import LanguageModelInput
from fastapi import WebSocket,Request
#工具类型
class ToolInfo(TypedDict):
    tools_by_name:dict[str,BaseTool]  #对应的是main中的tools_by_name
    llm_with_tools:Runnable[LanguageModelInput, BaseMessage]
    all_tools:list[BaseTool]

#获取全局缓存的工具数据:websocket专用
def get_tool_cache(websocket: WebSocket)->ToolInfo:
    # 任何WebSocket连接对象websocket，底层都绑定了当前服务实例：websocket.app = 你定义的全局app = FastAPI(...)
    #getattr是python内置函数,能根据属性名获取到属性值,从全局缓存中获取工具数据
    tool_info=getattr(websocket.app.state, "tool_cache",None)
    if tool_info is None:
        raise RuntimeError("Tool cache not found")
    return tool_info

#获取全局缓存的工具数据:websocket专用
def get_tool_cache_hs(request: Request)->ToolInfo:
    # 任何WebSocket连接对象websocket，底层都绑定了当前服务实例：websocket.app = 你定义的全局app = FastAPI(...)
    #getattr是python内置函数,能根据属性名获取到属性值,从全局缓存中获取工具数据
    tool_info=getattr(request.app.state, "tool_cache",None)
    if tool_info is None:
        raise RuntimeError("Tool cache not found")
    return tool_info




#定义状态
class AgentState(TypedDict):
    #对话的数据类型,用户信息+模型回复+工具+提示词
    # BaseMessage：LangChain消息基类，包含HumanMessage用户消息、AIMessageAI回复、SystemMessage系统提示词等；
    #add_messages,当 Graph 节点返回新消息列表时，不会覆盖原有 messages，而是自动追加合并对话历史，而不是直接替换整个数组。
    messages: Annotated[list[BaseMessage],add_messages]

#定义模型节点
async def call_llm(state: AgentState, prompt: str,tool_info: ToolInfo) :
    #让模型决定是否需要使用工具,并且将结果更新到状态里
    llm_with_tools = tool_info["llm_with_tools"]
    messages=[
        SystemMessage(content=prompt),
    ]+state["messages"]
    reponse=await llm_with_tools.ainvoke(messages)
    return {"messages":[reponse]}

# 定义工具节点
semaphore = asyncio.Semaphore(1)  # 每次只发 1 个请求


async def safe_ainvoke(tool: Any, args: Any):
    async with semaphore:
        return await tool.ainvoke(args)


async def call_tool(state: AgentState, tool_info: ToolInfo) -> Any:
    """
    # 执行工具调用，然后将结果更新到状态里
    tools_by_name = tool_info["tools_by_name"]
    # # 取对话里的最后一条
    last_message = cast(AIMessage, state["messages"][-1])
    # print("执行工具调用=============last_message", last_message)
    tasks = [
        tools_by_name[tool_call["name"]].ainvoke(tool_call["args"])
        for tool_call in last_message.tool_calls
    ]
    # print("执行工具调用=============tasks", tasks)
    # 并发执行所有工具，业就是让模型一次性执行多个工具，
    results = await asyncio.gather(*tasks)
    # print("执行工具调用=============results", results)
    tool_messages = [
        ToolMessage(content=str(result), tool_call_id=tool_call["id"])
        for result, tool_call in zip(results, last_message.tool_calls)
    ]
    return {"messages": tool_messages}
    """
    tools_by_name = tool_info["tools_by_name"]
    last_message = cast(AIMessage, state["messages"][-1])

    tasks = [
        safe_ainvoke(tools_by_name[tool_call["name"]], tool_call["args"])
        for tool_call in last_message.tool_calls
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    tool_messages = []
    for tool_call, result in zip(last_message.tool_calls, results):
        content = (
            f"工具执行失败: {repr(result)}"
            if isinstance(result, Exception)
            else str(result)
        )
        tool_messages.append(ToolMessage(content=content, tool_call_id=tool_call["id"]))
    return {"messages": tool_messages}

#定义结束逻辑
def rout_logic(state:AgentState):
    #根据大模型的回复决定是否需要调用工具
    last_message = cast(AIMessage, state["messages"][-1])
    if last_message.tool_calls:
        return "call_tool"
    else:
        return "end"


#构建并编译代理程序,构建执行顺序
def state_graph(checkpointer:  AsyncPostgresSaver|None, store: AsyncPostgresStore|None,prompt:str,tool_info:ToolInfo):
    #初始化构建器
    builder = StateGraph(AgentState)
    #定义节点
    builder.add_node("call_llm", partial(call_llm, prompt=prompt,tool_info=tool_info))
    builder.add_node("call_tool", partial(call_tool,tool_info=tool_info))
    #定义边,其实就是连接节点
    builder.add_edge(START, 'call_llm')
    #定义条件分支
    builder.add_conditional_edges(
        'call_llm',
        rout_logic,
        {
            "call_tool": "call_tool",  #:后面的"call_tool"是节点名称,会返回到 builder.add_node("call_tool", call_tool)这个节点,去执行工具
            "end": END
        }
    )
    #定义循环边,如果有工具,需要再次交给大模型去处理在返回
    builder.add_edge("call_tool", 'call_llm')
    if store and checkpointer:
        agent_graph = builder.compile(
            checkpointer=checkpointer,
            store=store
        )
        return agent_graph
    #这个是不会操作数据库,而是直接操作langgraph
    agent_graph = builder.compile()
    return agent_graph






