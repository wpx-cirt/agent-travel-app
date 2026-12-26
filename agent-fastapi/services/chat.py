import asyncio
import json
from typing import AsyncGenerator

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.postgres import AsyncPostgresStore
from sqlmodel import Session,select

from models.conversations_list import ConversationsList
from state_graph import ToolInfo, state_graph, tongyi_max
import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessageChunk, ToolMessage, AIMessage
from model_prompt import prompt, map_prompt
from tool_list import TOOL_LIST

from langchain.agents import create_agent


load_dotenv()

DB_URL=os.getenv("DB_URL")
"""
和模型对话
thread_id:会话id   根据会话id,查询历史记录
user_id:用户id openid ,根据用户的所有对话
content:用户的问题
session:会话 数据库中的会话数据
tool_info:工具数据 ,将工具数据返回到state_graph进行调用
"""


async def main_model(thread_id:str,user_id:str,content:str,session:Session,tool_info:ToolInfo)->AsyncGenerator[dict[str,object],None]:
    print("1111")
    #存储会话,当用户发起会话的时候,就将会话存储起来
    await storage_conversion(thread_id,user_id,content,session)


    # Saver：存每轮对话的Graph运行状态（聊天上下文记忆）
    # Store：额外提供一个Postgres KV库，用来存业务长期数据。
    #数据库连接,建表
    async with(
        AsyncPostgresStore.from_conn_string(DB_URL) as store,
        AsyncPostgresSaver.from_conn_string(DB_URL) as checkpointer
    ):
        await store.setup()
        await checkpointer.setup()
        #连接图形的api构建器
        state_state_graph=state_graph(checkpointer,store,prompt,tool_info)
        #创建会话id
        config={
            "configurable":{
                "thread_id":thread_id,
            }
        }

        #创建问题
        #messages=[HumanMessage(content=content)]
        #openai兼容:
        messages= {"messages": [{"role": "user", "content": content}]}

        #开始流式输出
        #(AIMessageChunk(content="你好"), {"langgraph_node": "llm_node", "run_id": "xxx"}),这是固定的返回格式
        #必须要进行解包成item, metadata代表AIMessageChunk,metadata是元数据
        async for item,metadata in state_state_graph.astream(messages,stream_mode="messages",config=config):
            print(item,"+++++++")
            if isinstance(item,AIMessageChunk) and item.tool_calls:
                for tool_call in item.tool_calls:
                    #获取工具名称
                    tool_name=tool_call["name"]
                    tool_description=TOOL_LIST.get(tool_name,"未知工具")
                    if tool_description=="未知工具":
                        continue
                    # 函数里只要出现yield，这个函数就变成生成器（generator），不再是普通返回函数。
                    # yield = 产出一个值，暂停函数，保存现场，下次从暂停处继续执行。
                    yield {
                    #     LLM一段一段返回AIMessageChunk；
                    # 每识别到一次工具调用，yield 一条消息推给前端 / 上层；函数不会中断，继续等待下一个分片；
                    # 如果换成return，第一次产出后直接断开流，后面所有分片全部丢失。
                            "role": "tool",
                            "content": tool_description,
                    }
            elif isinstance(item,ToolMessage):
                yield {
                    "role": "tool_result",
                    "content": {
                        item.name: item.content
                    }
                }
            #模型回复
            elif isinstance(item,AIMessageChunk):
                yield {
                    "role": "assistant",
                    "content": item.content
                }

#存储会话
async def storage_conversion(thread_id:str,user_id:str,content:str,session:Session):
    #查询是否存在会话
    conversation_list=select(ConversationsList).where(
        ConversationsList.thread_id==thread_id,
        ConversationsList.user_id==user_id
    )
    conversation_res=session.exec(conversation_list).first()
    if not conversation_res:
        conversation_storage=ConversationsList(
            thread_id=thread_id,
            user_id=user_id,
            title=content
        )
        session.add(conversation_storage)
        session.commit()

#根据历史记录找相应的会话历史,会话历史已经被langgraph记录在数据库了
async def get_conversation_history(thread_id:str,tool_info:ToolInfo):
    async with(
        AsyncPostgresStore.from_conn_string(DB_URL) as store,
        AsyncPostgresSaver.from_conn_string(DB_URL) as checkpointer
    ):
        await store.setup()
        await checkpointer.setup()
        # 连接图形的api构建器
        state_state_graph = state_graph(checkpointer, store, prompt, tool_info)
        # 创建会话id
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }
        #存储会话历史
        history=[]
        # 获取会话历史
        async for snap in state_state_graph.aget_state_history(config):
            #print(snap)
            history.append(snap)
        if not history:
            return []
        #获取message里面的数据
        #StateSnapshot(values={'messages': [HumanMessage(content='你好', additional_kwargs={}, response_metadata={}, id='a9528d52-49c0-47bb-859d-8aa288771ed7'), AIMessage(content='你好！有什么可以帮你的吗？😊', additional_kwargs={}, response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'stop', 'request_id': '3baef07e-97c6-9ab5-aa2d-02213b892ed2', 'token_usage': {'input_tokens': 5963, 'output_tokens': 9, 'prompt_tokens_details': {'cached_tokens': 0}, 'total_tokens': 5972}}, id='lc_run--019f1217-4487-7292-a952-d06051f053a7-0', tool_calls=[], invalid_tool_calls=[]), HumanMessage(content='你好', additional_kwargs={}, response_metadata={}, id='0e9dde14-b786-4206-84f3-d08c490f9ba2'), AIMessage(content='你好呀！有什么旅行计划需要帮忙规划吗？🌍✈️', additional_kwargs={}, response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'stop', 'request_id': '6e39c54d-7f88-9232-b538-8d33857e64b0', 'token_usage': {'input_tokens': 5983, 'output_tokens': 14, 'prompt_tokens_details': {'cached_tokens': 0}, 'total_tokens': 5997}}, id='lc_run--019f121a-a2ef-7f92-b263-26b8f506b11f-0', tool_calls=[], invalid_tool_calls=[]), HumanMessage(content='北京明天的天气怎么样', additional_kwargs={}, response_metadata={}, id='b073056d-d68d-4f88-948a-63e52ca3d924'), AIMessage(content='', additional_kwargs={'tool_calls': [{'function': {'arguments': '{"city": "北京"}', 'name': 'maps_weather'}, 'id': 'call_197e3b69eab344438ec96bde', 'index': 0, 'type': 'function'}]}, response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'tool_calls', 'request_id': 'bc867363-b08d-94d0-b314-144fc77a493f', 'token_usage': {'input_tokens': 6012, 'output_tokens': 22, 'prompt_tokens_details': {'cached_tokens': 5888}, 'total_tokens': 6034}}, id='lc_run--019f121b-5dd7-7c80-93e9-c708ef0bbe18-0', tool_calls=[{'name': 'maps_weather', 'args': {'city': '北京'}, 'id': 'call_197e3b69eab344438ec96bde', 'type': 'tool_call'}], invalid_tool_calls=[]), ToolMessage(content="[{'type': 'text', 'text': 'API 调用失败：USER_DAILY_QUERY_OVER_LIMIT', 'id': 'lc_e2e2ce47-ec08-4fbe-bbc8-e248622ee575'}]", id='9050df86-b3b9-4baf-8cc5-042c9a45311e', tool_call_id='call_197e3b69eab344438ec96bde')]}, next=(), config={'configurable': {'thread_id': '222', 'checkpoint_ns': '', 'checkpoint_id': '1f173856-22a1-6721-8009-a28556fc5fcf'}}, metadata={'step': 9, 'source': 'loop', 'parents': {}}, created_at='2026-06-29T06:40:13.996610+00:00', parent_config={'configurable': {'thread_id': '222', 'checkpoint_ns': '', 'checkpoint_id': '1f173856-1c60-6c34-8008-42f7c943754c'}}, tasks=(), interrupts=())
        #StateSnapshot(values={'messages': [HumanMessage(content='你好', additional_kwargs={}, response_metadata={}, id='a9528d52-49c0-47bb-859d-8aa288771ed7'), AIMessage(content='你好！有什么可以帮你的吗？😊', additional_kwargs={}, response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'stop', 'request_id': '3baef07e-97c6-9ab5-aa2d-02213b892ed2', 'token_usage': {'input_tokens': 5963, 'output_tokens': 9, 'prompt_tokens_details': {'cached_tokens': 0}, 'total_tokens': 5972}}, id='lc_run--019f1217-4487-7292-a952-d06051f053a7-0', tool_calls=[], invalid_tool_calls=[]), HumanMessage(content='你好', additional_kwargs={}, response_metadata={}, id='0e9dde14-b786-4206-84f3-d08c490f9ba2'), AIMessage(content='你好呀！有什么旅行计划需要帮忙规划吗？🌍✈️', additional_kwargs={}, response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'stop', 'request_id': '6e39c54d-7f88-9232-b538-8d33857e64b0', 'token_usage': {'input_tokens': 5983, 'output_tokens': 14, 'prompt_tokens_details': {'cached_tokens': 0}, 'total_tokens': 5997}}, id='lc_run--019f121a-a2ef-7f92-b263-26b8f506b11f-0', tool_calls=[], invalid_tool_calls=[]), HumanMessage(content='北京明天的天气怎么样', additional_kwargs={}, response_metadata={}, id='b073056d-d68d-4f88-948a-63e52ca3d924'), AIMessage(content='', additional_kwargs={'tool_calls': [{'function': {'arguments': '{"city": "北京"}', 'name': 'maps_weather'}, 'id': 'call_197e3b69eab344438ec96bde', 'index': 0, 'type': 'function'}]}, response_metadata={'model_name': 'qwen3-max', 'finish_reason': 'tool_calls', 'request_id': 'bc867363-b08d-94d0-b314-144fc77a493f', 'token_usage': {'input_tokens': 6012, 'output_tokens': 22, 'prompt_tokens_details': {'cached_tokens': 5888}, 'total_tokens': 6034}}, id='lc_run--019f121b-5dd7-7c80-93e9-c708ef0bbe18-0', tool_calls=[{'name': 'maps_weather', 'args': {'city': '北京'}, 'id': 'call_197e3b69eab344438ec96bde', 'type': 'tool_call'}], invalid_tool_calls=[])]}, next=('call_tool',), config={'configurable': {'thread_id': '222', 'checkpoint_ns': '', 'checkpoint_id': '1f173856-1c60-6c34-8008-42f7c943754c'}}, metadata={'step': 8, 'source': 'loop', 'parents': {}}, created_at='2026-06-29T06:40:13.340971+00:00', parent_config={'configurable': {'thread_id': '222', 'checkpoint_ns': '', 'checkpoint_id': '1f173856-082c-6858-8007-342fe3f1a46f'}}, tasks=(PregelTask(id='83dbf16e-54d5-f7a2-13a5-0502865c8ece', name='call_tool', path=('__pregel_pull', 'call_tool'), error=None, interrupts=(), state=None, result={'messages': [ToolMessage(content="[{'type': 'text', 'text': 'API 调用失败：USER_DAILY_QUERY_OVER_LIMIT', 'id': 'lc_e2e2ce47-ec08-4fbe-bbc8-e248622ee575'}]", id='9050df86-b3b9-4baf-8cc5-042c9a45311e', tool_call_id='call_197e3b69eab344438ec96bde')]}),), interrupts=())

        valid_snaps=[snap for snap in history if snap.values.get("messages")]
        if not valid_snaps:
            return []
        #排序,把最近的对话取到后面展示
        #langgraph的历史信息中会靠step来排序,step越大越靠后
        latest=max(valid_snaps,key=lambda snap:snap.metadata.get("step",-1))
        last_msg=latest.values.get("messages")
        #print(last_msg)
        #构建返回格式,返回前端
        formatted=[]
        for item in last_msg:
            if isinstance(item,HumanMessage):
                formatted.append({"role": "user", "content": item.content})
            elif isinstance(item,AIMessage):
                if item.content:
                    formatted.append({"role": "assistant", "content": item.content})
                #获取工具名称, 因为工具数据存放在AImessage中
                if getattr(item, "tool_calls", None):
                    #因为可能调用很多的工具
                    for call in item.tool_calls:
                        tool_name=call.get("name")
                        formatted.append(
                            {"role": "tool","content": TOOL_LIST.get(tool_name,tool_name)}
                        )
            #获取工具结果,不在AImessage中
            elif isinstance(item,ToolMessage):
                    formatted.append({"role": "tool_result", "content": {item.name: item.content}})
        return formatted

#获取经纬度数据
async def get_location(content:str,tool_info:ToolInfo):
    messages={"messages": [{"role": "user", "content": content}]}
    try:
        agent = create_agent(
            model=tongyi_max,
            system_prompt=map_prompt,
            tools=tool_info["all_tools"],
        )
        response = await agent.ainvoke(messages)
        # print(response)
        last_ai_msg = next(
            (m for m in reversed(response["messages"]) if isinstance(m, AIMessage)), None
        )
        print(last_ai_msg)
        if last_ai_msg:
            data = json.loads(last_ai_msg.content)
            print(data)
            return data
        else:
            return []
    except Exception as e:
        return []


