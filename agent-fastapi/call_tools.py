#定义工具节点
async def call_tool(state: AgentState,tool_info: ToolInfo) :
    #执行调用工具,然后将结果更新到状态里,为什么要tool_info["tools_by_name"],因为AgentState(TypedDict)
    tools_by_name = tool_info["tools_by_name"]
    #取对话里的最后一条,将最后一个消息转换为AIMessage

    """
    完整的state["messages"]的数据
    state["messages"] = [
    # 第0条：系统提示词
    SystemMessage(content="你是行程助手..."),
    # 第1条：用户第一轮提问
    HumanMessage(content="查大理到丽江高铁"),
    # 第2条：AI输出工具调用
    AIMessage(tool_calls=[{"name":"12306","args":...,"id":"call01"}], content=""),
    # 第3条：12306工具返回结果
    ToolMessage(content="票价120", tool_call_id="call01"),
    # 第4条：AI整合结果给出回答
    AIMessage(content="大理到丽江高铁票价120元", tool_calls=[])
]
    """
    """
    state["messages"][-1]的数据
    AIMessage(
    content="",
    tool_calls=[
        {
            "name": "12306",
            "args": {"start_city": "大理", "end_city": "丽江", "date": "2026-06-29"},
            "id": "call-001"
        }
    ],
    type="ai",
    id="msg-abc123",
    response_metadata={
        "model_name": "qwen3-max",
        "token_usage": {"input_tokens": 156, "output_tokens": 42}
    },
    additional_kwargs={...原始大模型返回完整json...},
    invalid_tool_calls=[]
)
    """
    last_message = cast(AIMessage, state["messages"][-1])
    #last_message.tool_calls模型回复的字段,tool_call是大模型回复的字段
    """
    tool_call = {
    "name": "WebSearch",  # 工具名称，和你MCP工具定义的name完全对应
    "args": {"query": "大理到丽江高铁票"}, # 调用工具需要传入的参数
    "id": "xxxx"
    }
    """
    #tools_by_name[tool_call["name"]]拿到了这个名为name的工具了
    tasks=[
       tools_by_name[tool_call["name"]].ainvoke(tool_call["args"]) for tool_call in last_message.tool_calls
    ]
    #并发主席那个所有工具,也就是让大模型一次性执行多个工具
    results=await asyncio.gather(*tasks)
    """
    tool_calls = [
    {"id": "call1", "name": "12306", "args": {...}},
    {"id": "call2", "name": "Weather", "args": {...}}
    ]
    results = ["高铁数据", "丽江天气"]

    # zip配对后
    list(zip(results, tool_calls))
    # [("高铁数据", {"id":"call1",...}), ("丽江天气", {"id":"call2",...})]
    """
    tool_messages=[
        ToolMessage(content=str(result), tool_call_id=tool_call['id'])
        for result,tool_call in zip(results,last_message.tool_calls)
    ]
    return {"messages":tool_messages}
"""
ToolMessage(content="西安今日晴，气温22~30℃", tool_call_id="tc_001")
ToolMessage(content="30", tool_call_id="tc_002")
"""