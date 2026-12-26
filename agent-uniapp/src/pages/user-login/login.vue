<template>
    <image
        class="login-image"
        src="/src/static/login-new.jpg"
        mode="scaleToFill"
    /> 
    <text class="login-text">登录开启你的智能旅行</text>
    <view class="login-view">
        <button open-type="chooseAvatar" id="avatar-button" @chooseavatar="chooseavatar">
            <image
                class="avatar"
                :src="userInfo.avatar === ''?'/static/touxiang.png':userInfo.avatar"
            />
        </button>
        <form class="form-submit" @submit="formSubmit">
            <input
                type="nickname"
                placeholder="请输入昵称"
                name="input"
                class="weui-input"
            />
            <button
               form-type="submit"
               class="submit-button"
               :loading="loading"
            >
                登录
            </button>
        </form>
    </view>
</template>

<script lang="ts" setup>
import { reactive,ref } from 'vue'
import { UploadImageApi,UserloginApi,ConversationListApi } from '@/api/request'
import {projectStore} from '@/store/index'
const pinia = projectStore()

//临时存储头像昵称
const userInfo = reactive({
    avatar: '',
    nickname: ''
})
const loading = ref(false)
//获取头像
const chooseavatar = (event:{detail:{avatarUrl:string}}) => {
    userInfo.avatar = event.detail.avatarUrl
}

const formSubmit =async (event:{detail:{value:{input:string}}}) => {

    //如果是登陆中,返回,不执行后面的逻辑
    if(loading.value) return
    // uni.login({success: (code) => {console.log(code); },fail: (err) => {console.log(err);}})
    console.log(event)
    userInfo.nickname = event.detail.value.input
    //参数的校验
    if(userInfo.nickname === '' || userInfo.avatar === ''){
        uni.showToast({
            title: '请完善信息',
            icon: 'error'
        })
        return
    }
    loading.value = true
    try{
    //1.等待头像上传返回,2.等待获取code,3.再来调用登录接口,所以说必须使用await等待\
    const res = await UploadImageApi(userInfo.avatar)
    console.log(res)
    //获取code
    const code = await getCode()
    //调用登录接口
    const loginRes = await UserloginApi({
        // ! 风险警告:此处userInfo.avatar仍是小程序本地临时wxfile路径，需替换为上传后的线上图片地址再传参
       avatar:userInfo.avatar,  
       nickname:userInfo.nickname,
       code:code
    })
    console.log(loginRes)
    //存储到本地缓存 pinia
    pinia.userLogin(loginRes.data)
    //获取会话列表
    const conversationList = await ConversationListApi()
    console.log(conversationList)
    pinia.conversationList=conversationList.data
    //返回到上一个页面
    uni.navigateBack({
        delta: 1
    })
       }catch(err){
        loading.value = false
    }
}

//获取code
const getCode = ():Promise<string> => { 
    return new Promise((resolve, reject) => {
        uni.login({
            success: (res) => {
                resolve(res.code)
            },
            fail: (err) => {
                reject(err)
            }
        })
    })

}
</script>


<style>
    page {
        background-color: #f5f5f5;
    }
    .login-image {
        width: 100%;
        padding-top: 110rpx;
        height: 320rpx; 
    }
    .login-text {
        font-weight: bold;
        /**字体颜色 */
    }
    .login-view {
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    #avatar-button,
    .avatar {
        width: 150rpx;
        height: 150rpx;
        border-radius: 50%;
    }
    .form-submit { 
        width: 100%;
    }
    .weui-input {
        padding: 20rpx;
        margin: 20rpx;
        border-bottom: 1px solid #f2f2f2;

    }
    .submit-button { 
        background-color: #007aff;
        padding: 15rpx 0;
        margin: 55rpx 20rpx 0 20rpx;
    }
</style>
