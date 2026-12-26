import os

from fastapi import Depends, HTTPException,WebSocket
from jose import jwt,JWTError
from datetime import datetime,timedelta,timezone
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials

#读取环境变量
from dotenv import load_dotenv
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
TOKEN_EXPIRE = os.getenv("TOKEN_EXPIRE")

#生成加密的token,openid为用户唯一标识,对openid加密
#{'openid':"dwafawfawf"}
def create_access_token(data: dict):
    #浅拷贝
    to_encode = data.copy()
    #设计过期时间,设置时区为北京
    expire = datetime.now(timezone.utc)+timedelta(minutes=int(TOKEN_EXPIRE))
    to_encode.update({"exp": expire})
    #生成token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

#解析token,获取用户openid
security = HTTPBearer()
async def get_current_user(credentials: HTTPAuthorizationCredentials= Depends(security)):
    #获取到token
    token = credentials.credentials
    try:
        #解析token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        #这里不能return,必须抛出异常,因为如果用return,只会结束该方法,不能结束请求,请求会继续往下走
        raise HTTPException(status_code=401, detail="token解析错误")
    if not payload:
        raise HTTPException(status_code=401, detail="token解析错误")
    return payload["openid"]

#解析token,Websocket专用
async def get_current_user_ws(websocket: WebSocket):
    token=websocket.headers.get("Authorization")

    if not token:
        await websocket.send_json({'role':'end','content':'token不合法','code':401})
        await websocket.close()
        return '401'
    #取出token
    token = token.replace("Bearer ","")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        await websocket.send_json({'role': 'end', 'content': 'token不合法', 'code': 401})
        await websocket.close()
        return '401'
    return payload["openid"]



