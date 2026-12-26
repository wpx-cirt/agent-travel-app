import uuid

from fastapi import APIRouter, Depends, UploadFile, security
from core.response import response
from database import get_session
from schemas.user import UserLoginValidate
import os
import httpx
from sqlmodel import select, Session
from models.user import User
from jwt_create import create_access_token, get_current_user


#读取环境变量
from dotenv import load_dotenv
router=APIRouter(prefix="/user",tags=["用户相关接口"])

load_dotenv()
APPID=os.getenv("APPID")
SECRET=os.getenv("SECRET")
#登录请求地址
code2Session="https://api.weixin.qq.com/sns/jscode2session"



# 用户登录
@router.post("/user_login")
async def login(req: UserLoginValidate,db:Session=Depends(get_session)):
    params={
        "appid":APPID,
        "secret":SECRET,
        "js_code":req.code,
        "grant_type":"authorization_code"
    }
    async with httpx.AsyncClient() as client:
        r=await client.get(code2Session,params=params)
        print(r.json())
        data=r.json()
        if "errcode" in data:
            return response(400,data,[])
        openid:str=data.get("openid")
        #查询用户,是否存在
        statement=select(User).where(User.openid==openid)
        userinfo=db.exec(statement).first()
        #如果用户不存在,加入数据库
        if not userinfo:
            userinfo=User(avatar=req.avatar,
                          nickname=req.nickname,
                          openid=openid)
        #先放入会话里
        db.add(userinfo)
        #提交事务
        db.commit()
        #同步数据
        db.refresh(userinfo)

        #生成token
        usertoken=create_access_token({"openid":openid})
        #返回前端
        return response(200,"登录成功",{"avatar":req.avatar,"nickname":req.nickname,"token":usertoken})



@router.post("/upload_image")
async def upload_image(file:UploadFile):
    #文件大小
    MAX_FILE_SIZE=10*1024*1024
    #文件类型
    ALLOWED_FILE_TYPES={"image/jpeg","image/png","image/webp"}
    if file.content_type not in ALLOWED_FILE_TYPES:
        return response(400,"文件类型不允许",[])
    if file.size is not None and file.size > MAX_FILE_SIZE:
        return response(400,"文件大小超出限制",[])


    #重命名文件
    original_ext=os.path.splitext(file.filename)[1]
    new_filename=f"{uuid.uuid4()}{original_ext} "
    save_folder=os.path.join(os.getcwd(),'image')
    file_path=os.path.join(save_folder,new_filename)
    with open(file_path,"wb") as f:
        #异步读取前端传过来的整张图片二进制内容，存到变量 content 里，之后写入本地磁盘
        content=await file.read()
        f.write(content)
    return response(data={"upload_image": f"http://127.0.0.1:8000/image/{new_filename}"})


# #测试解析token
# @router.get("/test_token")
# async def test_token(user_id:str=Depends(get_current_user)):
#     print(user_id)






