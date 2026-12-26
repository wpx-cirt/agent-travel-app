from typing import Any

from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from fastapi.responses import JSONResponse

class ResponseModel(BaseModel):
    code: int
    message: Any='Success'
    data: Any=None


def response(
        code: int=200,
        message: Any='Success',
        data: Any=None,
        )->JSONResponse:
    if data is None:
        data=[]
    #jsonable_encoder将Pydantic模型转换为可序列化为JSON的格式,把任何的FastAPI,Pydantic,ORM对象,都要正常响应+code,message,data
    #传递的data是一个字典,然后经过.model_dump()剥掉ResponseModel()这一层,变成了一个字典
    #jsonable_encoder因为里面已经变成了字典,所以这个处理的效果是一样的,
    payload=jsonable_encoder(ResponseModel(code=code, message=message, data=data).model_dump())
    #status_code不是上方的code,也就是不是返回给前端的code
    return JSONResponse(content=payload, status_code=code)
