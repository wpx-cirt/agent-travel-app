"""
用户模型类,+自定义校验
python自带的BaseModel,有参数校验,但是格式不对
所以要自定义校验器
"""
from typing import Any

from pydantic import BaseModel, field_validator

#获取会话id
class GetConversationValidate(BaseModel):
    #会话id:
    sessionId:str
    #自定义参数校验
    # 拿到原始输入值（前端传过来未经处理的值）.先运行你写的field_validator函数 再把你return 的值交给Pydantic做类型强制转换
    @field_validator("sessionId",mode="before")
    @classmethod
    # cls固定写法,v表示当前字段的值,info表示当前字段的信息
    def check(cls, v:Any,info:Any)->Any:
        if not isinstance(v,str) or not v.strip():
            raise ValueError(f"{info.field_name}必填")
        return v

#获取经纬度
class LocationDataValidate(BaseModel):
    #模型回复的内容
    content:str
    #自定义参数校验
    @field_validator("content", mode="before")
    @classmethod
    # cls固定写法,v表示当前字段的值,info表示当前字段的信息
    def check(cls, v: Any, info: Any) -> Any:
        if not isinstance(v, str) or not v.strip():
            raise ValueError(f"{info.field_name}必填")
        return v
