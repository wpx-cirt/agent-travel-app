import os

from fastapi import FastAPI
from starlette.staticfiles import StaticFiles

from core.middleware import global_middleware, validation_exception_handler
from controllers.user import router as user_router
from controllers.chat import router as chat_router
from  fastapi.exceptions import RequestValidationError
from database import init_db
from contextlib import asynccontextmanager

#引入mcp工具
from state_graph import client,tongyi


#声明周期管理
@asynccontextmanager
async def lifespan(app:FastAPI):
    #应用启动时,初始化数据库,尝试和数据库建立连接
    init_db()
    #读取mcp工具
    all_tools=await client.get_tools()
    print("执行工具读取--------",all_tools)
    #把所有 MCP 工具注入大模型，让模型具备工具调用能力
    llm_with_tools=tongyi.bind_tools(all_tools)
    print("模型读取mcp工具",llm_with_tools)
    #获取工具名字和工具的字典
    tools_by_name={tool.name:tool for tool in  all_tools}
    #全局缓存,用户请求的时候,直接从缓存从找,不需要在去请求原来的mcp
    app.state.tool_cache={
        'tools_by_name':tools_by_name,
        "llm_with_tools":llm_with_tools,
        "all_tools":all_tools
    }

    print("应用启动")
    yield
    print("应用关闭")




app = FastAPI(lifespan=lifespan)
#全局注册异常处理中间件
app.middleware("http")(global_middleware)
#注册全局参数校验器
app.add_exception_handler(RequestValidationError,validation_exception_handler)

#配置静态文件访问
image_folder=os.path.join(os.getcwd(), "image")
os.makedirs(image_folder, exist_ok=True)
#找到image文件夹的路径,将其转成http的访问路径,/image是路由前缀
# 只要请求路径是 /image/xxx，就去本地 image 文件夹读文件。
# 协议（http/https）、域名、端口它完全不参与、不转译。
app.mount("/image",StaticFiles(directory=image_folder))




# 引入路由
app.include_router(user_router)
app.include_router(chat_router)






#自定义启动方式
# if __name__ == '__main__':
#     import uvicorn
#     .run(app, host="0.0.0.0", port=8000,reload=True)
