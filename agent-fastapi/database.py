#连接数据库
import os
from sqlmodel import SQLModel,create_engine,Session

#读取环境变量
from dotenv import load_dotenv

load_dotenv()
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

#创建连接地址
DATABASE_URL=f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"


#创建连接引擎
engine = create_engine(DATABASE_URL)
#创建会话工厂
def get_session():
    with Session(engine) as session:
        yield session

#初始化数据库
def init_db():
    #创建所有表, # Base.metadata.create_all 只会创建不存在的表
    # metadata：我知道要建什么表；
    # engine：我负责把建表语句发给数据库执行。
    SQLModel.metadata.create_all(engine)

