from sqlmodel import SQLModel,Field
from datetime import date

#根据用户id和会话id查询会话列表
class ConversationsList(SQLModel,table=True):
    id: int = Field(default=None,primary_key=True,index=True)
    #用户id
    user_id: str = Field(index=True)
    #会话id
    thread_id: str = Field(index=True)
    #title是用户的第一个问题
    title: str = Field()
    created_at:date=Field(default_factory=date.today)