from dashscope import Conversation
from fastapi import APIRouter, Depends,WebSocket,WebSocketDisconnect
from fastapi.encoders import jsonable_encoder
from sqlmodel import Session, select
import uuid

from core.response import response
from database import get_session
from jwt_create import get_current_user_ws, get_current_user
from models.conversations_list import ConversationsList
from schemas.chat import GetConversationValidate, LocationDataValidate
from state_graph import ToolInfo, get_tool_cache, get_tool_cache_hs
from services.chat import main_model, get_conversation_history, get_location

router=APIRouter(prefix="/chat",tags=["和模型对话"])
#和模型对话(为什么要用websocket),保证模型输出太多的话,中途不会断掉
@router.websocket("/send_message")
async def websocket_endpoint(
        websocket: WebSocket,
        session:Session=Depends(get_session),
        tool_info:ToolInfo=Depends(get_tool_cache)
):
    print("建立")
    #建立对话连接
    await websocket.accept()
    #token校验
    user_id=await get_current_user_ws(websocket)
    print(user_id)
    if user_id == "401":
        await websocket.send_json({"role": "end", "code": 401, "content": "登录凭证失效，请重新登录"})
        return
    #前端发来的数据格式
    """
    {"sessionId":"会话id","content":"发送给模型的问题"}
    """

    # 关键：循环阻塞函数，连接才不会自动关闭
    try:
        while True:
            # 等待接收客户端消息，阻塞在这里
            data = await websocket.receive_json()
            print("收到客户端消息：", data)
            #参数校验
            sessionId=data.get("sessionId",'').strip()
            content=data.get("content",'').strip()
            if not sessionId or not content:
                await websocket.send_json({'role': 'end', 'content': 'sessionID和content不能为空', 'code': 422})
                continue
            try:
                async for event in main_model(sessionId,user_id,content,session,tool_info):
                    await websocket.send_json(event)
                await websocket.send_json({'role': 'end', 'content': '模型回复结束', 'code': 200})
            except Exception as e:
                # await websocket.send_json({'role': 'end', 'content': '模型出错', 'code': 500})
                import traceback
                # 打印完整异常堆栈到控制台
                print("====================模型流程异常开始====================")
                traceback.print_exc()
                print("====================模型流程异常结束====================")
                # 把异常信息一并返回前端
                err_msg = f"模型内部异常：{str(e)}"
                await websocket.send_json({'role': 'end', 'content': err_msg, 'code': 500})
    except WebSocketDisconnect as e:
        print("客户端主动断开连接")

#创建会话
@router.get("/create_conversation")
async def create_conversation(user_id=Depends(get_current_user)):
    session_id=str(uuid.uuid4())
    return response(data={"sessionId": session_id})

#获取所有会话列表
@router.get("/all_conversations_list")
async def all_conversations_list(
        user_id=Depends(get_current_user),
        session:Session=Depends(get_session)
):
    query=(select(ConversationsList)
    .where(ConversationsList.user_id == user_id)
    .order_by(
        ConversationsList.id.desc()
        )
    )
    result =session.exec(query).all()
    """
    conv_data = [
    ConversationsList(
        id=3,
        user_id="oYPY33XTgVtfi2qGHIuZwWsqp-Ys",
        thread_id="222",
        title="今天星期几",
        created_at=date(2026, 7, 5)
    ),
    ConversationsList(
        id=1,
        user_id="oYPY33XTgVtfi2qGHIuZwWsqp-Ys",
        thread_id="abc123",
        title="你好",
        created_at=date(2026, 7, 4)
    )
]
    """
    json_data=jsonable_encoder(result)   #转成字典
    return response(data=json_data)


#根据历史记录找相应的会话历史,会话历史已经被langgraph记录在数据库了
@router.post("/get_conversation")
async def get_conversation(
    req:GetConversationValidate,
    user_id=Depends(get_current_user),
    tool_info:ToolInfo=Depends(get_tool_cache_hs),
):
    res=await get_conversation_history(req.sessionId,tool_info)
    return response(data=res)


#获取经纬度数据
@router.post("/location_data")
async def location_data(
    req:LocationDataValidate,
    user_id=Depends(get_current_user),
    tool_info:ToolInfo=Depends(get_tool_cache_hs),
):
    res=await get_location(req.content,tool_info)
    return response(data=res)







