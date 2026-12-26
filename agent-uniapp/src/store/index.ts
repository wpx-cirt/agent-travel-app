import {defineStore} from 'pinia'
import type{UserLoginResponse,ConversationListType,MessageListType,AiMessageType} from '@/types/index'
const requestUrl = 'ws://127.0.0.1:8000'

//pinia的数据只是临时存储,刷新页面之后就会丢失,所以需要使用持久化插件来保存数据
export const projectStore = defineStore('app', {
    state: () => ({
            //用户信息
            userInfo:null as UserLoginResponse|null,
            //会话列表
            conversationList:[] as ConversationListType,
            sessionIndex:-1,  //历史会话下标
            switchChat:false, //对话和对话历史切换
            messageList:[] as MessageListType[], //用户和模型的对话列表
            sessionId:"", //当前会话的id
            socketTask:null as any,//websocket实例
            disabledStatus:false,//模型是否成功返回
    }),
    actions: {
        //登录之后,保存用户信息
        userLogin(userInfo:UserLoginResponse){
            this.userInfo = userInfo
            uni.setStorageSync('userInfo',JSON.stringify(userInfo))
        },
        //用户打开小程序后需要首先执行这个方法,初始化
        async initUserFromStorage(){ 
            //获取用户信息
            const userInfo:string|null = uni.getStorageSync('userInfo')
            console.log(userInfo)
            if(userInfo){
                this.userInfo = JSON.parse(userInfo)
                //登录成功后,来与websocket建立连接
                this.socketTask=await wx.connectSocket({
                    url:requestUrl+'/chat/send_message',
                    header:{
                         Authorization:"Bearer "+this.userInfo?.token
                    },
                    method:"GET",
                })
                //连接成功
                this.socketTask.onOpen(()=>{
                    console.log("websocket连接成功")
                })
                //收到消息
                this.socketTask.onMessage((res:any)=>{
                    console.log("收到消息")
                    console.log(res)
                    const modelobj=JSON.parse(res.data) as AiMessageType
                    console.log(modelobj)
                    //去对话的最后一项,
                    const aiMessageobj=this.messageList[this.messageList.length-1]!
                    //如果是工具返回,
                    if(modelobj.role==="tool"){
                        //收到模型回复,把loading去掉
                        aiMessageobj.toolThink=false
                        aiMessageobj.toolList?.push(modelobj.content)
                    }
                    //如果是模型返回
                    if(modelobj.role==="assistant"){
                        //收到模型回复,把loading去掉
                        aiMessageobj.toolThink=false
                        aiMessageobj.loadingCircle=false
                        aiMessageobj.content+=modelobj.content
                        console.log(aiMessageobj.content)
                    }
                        //如果模型回复完毕,或者回复出错
                    if(modelobj.role==='end'){
                            aiMessageobj.toolThink=false
                            aiMessageobj.loadingCircle=false
                            this.disabledStatus=false
                            aiMessageobj.modelSuccess=true //每一组对话回复完毕
                             //判断状态
                             const status=modelobj.code
                             switch (status) {
                                case 200:
                                    console.log("模型彻底回复成功")
                                    break;
                                case 401:
                                    //用户未登录
                                    uni.navigateTo({
                                        url: '/pages/user-login/login'
                                    })
                                    aiMessageobj.content="登录后我在回复你"
                                    break;
                                case 400:
                                case 422:
                                    uni.showToast({
                                        title: '请求参数不对',
                                        icon: 'none',
                                    })
                                    aiMessageobj.content="请求参数不对"
                                    break;
                                case 500:
                                    //服务器错误
                                    uni.showToast({
                                        title: '服务器错误',
                                        icon: 'none',
                                    })
                                    aiMessageobj.content="服务器错误"
                                    break;
                                default:
                             }
                        }
                    
                })
                //连接关闭
                this.socketTask.onClose(()=>{
                    console.log("websocket连接关闭")
                })
                //连接错误
                this.socketTask.onError(()=>{
                    console.log("websocket连接错误")
                })
            }
        }
    },
})