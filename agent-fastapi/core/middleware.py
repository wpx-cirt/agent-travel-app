
from typing import Any

from fastapi import Request

from core.response import response

"""
全局异常中间件
"""
async def global_middleware(request: Request, call_next:Any):
    try:
        # 调用下一个中间件或路由处理函数
       return await call_next(request)
    except Exception as e:
        # 处理异常
        return response(500,str(e),[])

#全局参数校验函数,exc就是参数校验返回的结果
async def validation_exception_handler(request: Request, exc:Any):
    print("全局参数校验")
    print(exc)
    #exc是个对象,通过errors()方法转成列表套字典
    # [{'type': 'missing', 'loc': ('body',), 'msg': 'Field required', 'input': None}]
    first_error=exc.errors()[0]
    msg=first_error['msg']
    if msg in ["Field required"]:
        msg="缺少必传参数"
    return response(422, msg,[])