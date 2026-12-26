//公共域名
export const requestUrl = 'http://127.0.0.1:8000'
import type{UserLoginType,ApiResponse,UserLoginResponse,ConversationListType,CreateConversationType,AiMessageType,LocationListType} from '@/types/index'
import {projectStore} from '@/store/index'
const pinia = projectStore()

//图片上传
export const UploadImageApi = (url:string):Promise<string> => {
  return new Promise((resolve, reject) => {
      uni.uploadFile({
        url: `${requestUrl}/user/upload_image`,
        filePath: url,
        name: 'file',
        success: (res) => {
            resolve((JSON.parse(res.data) as any).data.upload_image)
        },
        fail: (err) => {
            reject(err)
        }
    })
  })
}

//公用的网络请求
export const request = <T>(url:string,method:"GET"|"POST"|"PUT"|"DELETE",data?:any):Promise<T>=>{
    return new Promise((resolve,reject)=>{
        uni.request({
            url:requestUrl+url,
            method:method,
            data:data,
            header:{
                Authorization:"Bearer "+pinia.userInfo?.token
            },
            success:(res)=>{
 // res 完整结构
//   {
//     statusCode: number, // HTTP状态码 200/401/404/500
//     data: string | object, // 后端接口返回的业务JSON
//     header: Record<string, string>, // 响应头
//     cookies: string[],
//     errMsg: string
//   }
                const statusCode = res.statusCode
                switch (statusCode) {
                    case 200:
                        resolve(res.data as T)
                        break;
                    case 404:  //请求路径错误
                        console.error('404')
                        reject('404')
                        break;
                    case 401: //未登录,权限错误
                        console.error('401')
                        reject('401')
                        //跳转到登录页面,登录之后能够返回到当前页面
                        uni.navigateTo({
                            url: '/pages/user-login/login'
                        })
                        break;
                    case 400://请求参数错误
                    case 422://请求参数错误
                        console.error(res.data)
                        reject('400|422错误')
                        uni.showToast({
                            title: '请求参数错误',
                            icon: 'none'
                        })
                        break;  
                    case 500:
                    case 501:
                    case 502:
                    case 503:
                        console.error("服务器错误")
                        reject('500|501|502|503错误')
                        uni.showToast({
                            title: '服务器错误',
                            icon: 'none'
                        })
                        break;                  }
            },
            fail:(err)=>{
                uni.showToast({
                    title: '出现异常',
                    icon: 'none'
                })
            }
        })
    })
}

//登录接口

export const UserloginApi = (params:UserLoginType):Promise<ApiResponse<UserLoginResponse>>=>{
    // return request<ApiResponse<UserLoginResponse>>("/user/user_login","POST",params)
    return request("/user/user_login","POST",params)
}

//获取对话历史
export const ConversationListApi = ():Promise<ApiResponse<ConversationListType>>=>{
    return request("/chat/all_conversations_list","GET")
}

//根据会话id获取会话详情
export const GetConversationApi = (params:CreateConversationType):Promise<ApiResponse<AiMessageType[]>>=>{
    return request("/chat/get_conversation","POST",params)
}
    
//创建会话获取会话id
export const CreateConversationApi = ():Promise<ApiResponse<CreateConversationType>>=>{
    return request("/chat/create_conversation","GET")
}

//获取地图经纬度数据
export const GetMapLocationApi = (params:{content:string}):Promise<ApiResponse<LocationListType>>=>{
    return request("/chat/location_data","POST",params)
}