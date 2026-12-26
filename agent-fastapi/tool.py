#连接第三方mcp工具
import os

from langchain_mcp_adapters.client import McpHttpClientFactory, MultiServerMCPClient

#读取环境变量
from dotenv import load_dotenv

load_dotenv()
QWEN_API=os.getenv("QWEN_API")
MOTAI_API=os.getenv("MOTAI_API")



client=MultiServerMCPClient({
    #联网是搜索
    "WebSearch":{
        "url": "https://dashscope.aliyuncs.com/api/v1/mcps/WebSearch/mcp",
        "headers": {
            "Authorization": f"Bearer {QWEN_API}"
        },
        "transport":"streamable-http"
    },
    #高德地图
    "AMap":{
        "url": "https://dashscope.aliyuncs.com/api/v1/mcps/amap-maps/mcp",
        "headers": {
            "Authorization": f"Bearer {QWEN_API}"
        },
        "transport":"streamable-http"
    },
    # #12306
    # "12306":{
    #     "url": "https://mcp.api-inference.modelscope.net/53739bf3c8484e/sse",
    #     "headers": {
    #         "Authorization": f"Bearer {MOTAI_API}",
    #     },
    #     "transport":"sse"
    # }


})
