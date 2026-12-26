//登录传递的参数类型
export type UserLoginType = {
    code:string,
    "avatar":string,
    "nickname":string
}

//定义所有http接口的返回类型
export type ApiResponse<T> = {
    code:number,
    message:string,
    data:T
}

//登录接口返回的结果数据类型
export type UserLoginResponse = {
    "avatar":string,
    "nickname":string,
    "token":string
}

//对话历史列表返回的结果数据类型
export type ConversationListType = {
    "title":string,
    "created_at":string,
    "thread_id":string,
}[]

//根据会话id获取会话详情返回的结果数据类型
export type CreateConversationType = {
    sessionId:string,
}

//获取某个会话历史接口返回的数据
export type AiMessageType = {
    role:"user"|"assistant"|"tool"|"end"|"tool_result",
    content:string
    code?:number
}

//用户和模型的对话数据类型
export type MessageListType = {
    role:"user"|"assistant"|"tool"|"end"|"tool_result",
    content:string //用户提问或者模型回复的文字内容
    loadingCircle?:boolean //发送时等待模型回复的loadding
    toolThink?:boolean //工具返回思考开始/结束的标志
    toolList?:string[] //工具返回的列表数据
    modelSuccess?:boolean //模型成功返回的标志(用作地图展示)
    //地图展示
    mapId?:string  //地图id
    longitude?:number
    latitude?:number
    markers?:MarkersType//用于在地图上显示标记的位置
    polyline?:PolylineType //坐标点连线
    includePoints?:IncludePointsType//缩放视野以包含所有给定的坐标点
    mapLoading?:boolean //地图数据是否请求成功
    locationData?:LocationListType //存储地图路线经纬度数据
}

//用于在地图上显示标记的位置
export type MarkersType = {
    id:number
    latitude:number
    longitude:number
    iconPath:string
    width:number
    height:number
    callout:{
        content:string
        color:string
        borderRadius:number
        borderColor:string
        bgColor:string
        padding:number
        display:string
    }
}[]
//坐标点连线
export type PolylineType = {
    points:{
        longitude:number
        latitude:number
    }[]
    color:string
    width:number
}[]
//缩放视野以包含所有给定的坐标点
export type IncludePointsType = {
    longitude:number
    latitude:number
}[]
//存储地图路线经纬度数据
export type LocationListType = {
    day:string,
    location:{
        longitude:number
        latitude:number
        city:string
    }[]
}[]