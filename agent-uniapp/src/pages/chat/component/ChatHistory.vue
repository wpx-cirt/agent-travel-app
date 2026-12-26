<template>
    <view class="modal-backdrop" @click="pinia.switchChat=false">
       <view class="personal-center">
          <view class="user-info">
            <image
                :src="pinia.userInfo?.avatar"
                mode="aspectFill"
            />
            <text>{{ pinia.userInfo?.nickname }}</text>
          </view>
          <text class="new-chat" @click="newChat">开启新对话</text>
          <text class="chat-history">对话历史</text>
          <!--消息列表 -->
          <scroll-view class="scroll-height" scroll-y type="list" enhanced enable-passive>       
            <view class="history-list" v-for="(item,index) in pinia.conversationList" :key="index"
            :class="{sessionStyle:index===pinia.sessionIndex}"
            @click="getItemSession(index,item.thread_id)"
            > 
                <text class="text-show">{{ item.title }}  </text>
            </view>
          </scroll-view>
       </view>
    </view>
</template>

<script setup lang="ts">
import {ref} from 'vue'
import {buttonPosition} from '@/api/component-api';
const {but_bottom}=buttonPosition();
import type{ MessageListType } from '@/types/index';
import {projectStore} from '@/store/index';
const pinia = projectStore();
import {ConversationListApi,GetConversationApi} from '@/api/request';
import {onLoad} from "@dcloudio/uni-app";
import {CreateConversationApi} from "@/api/request"

//获取会话列表
onLoad(async()=>{

    const res=await ConversationListApi();
    if(res.code==200){
        pinia.conversationList=res.data;
    }

});

//根据会话id获取会话详情
const newSessionData=ref<MessageListType[]>([]);
//临时存储工具名称
const toolList=ref<string[]>([]);
const getItemSession=async(index:number,thread_id:string)=>{
    pinia.sessionIndex=index;
    const res=await GetConversationApi({
       sessionId:thread_id
   })
   //console.log(res);
   res.data.forEach((item)=>{
       //如果是用户的信息
       if(item.role==="user"){
           newSessionData.value.push(item)
       }
       //如果是工具名称
       if(item.role==="tool"){
            toolList.value.push(item.content) 
       }
       //如果是模型消息
       if(item.role==="assistant"){
           newSessionData.value.push(item)
           if(toolList.value.length>0){
            const obj=newSessionData.value[newSessionData.value.length-1]
            if(obj){
                obj.toolList=toolList.value
                //清空工具列表,不然下载再次点击对话历史,会重复list的时候会重复添加
                toolList.value=[]
            }
           }
       }
    })
    console.log(newSessionData.value)
    pinia.messageList=newSessionData.value;
    toolList.value=[]
    newSessionData.value=[]
    pinia.sessionId=thread_id;
    pinia.switchChat=false;
};   
const newChat=()=>{
    pinia.switchChat=false;
    pinia.messageList=[];
    pinia.sessionId='';
    pinia.sessionIndex=-1;
}

</script>

<style scoped>
.modal-backdrop{
    position: fixed;
    top: v-bind("but_bottom");
    left: 0;
    right: 0;
    bottom: 0;
    background:rgba(0,0,0,0.8);
    z-index: 99;
}
.personal-center{
    background-color: #f8f8f8;
    position: fixed; /*只要写了fixed,都是固定屏幕,top 和 left 值都是相对于屏幕的的 */
    left: 0;
    top: v-bind("but_bottom");  /*距离父盒子的顶部的距离 */
    bottom: 0;
    width: 80%;  /*占整个父盒子的80% */
    z-index: 99;
    animation: slideIn 0.5s forwards; /*forwards 动画结束后，保留最后一帧的样式，不会回弹回初始状态。 */
}
/*动画效果 */
@keyframes slideIn{
    from{  /*开始的时候,移动-80,隐藏*/
        left: -80%;
    }
    to{
        left: 0;
    }
}
.user-info{ 
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    padding: 30rpx 0;
}
.user-info image{
    width: 90rpx; 
    height: 90rpx;
    border-radius: 50%;
}
.user-info text{
    font-size: 35rpx;
    font-weight: bold;
    padding-top: 10rpx;
}
.new-chat{
    margin: 45rpx 20rpx;
}
.chat-history{
    margin: 30rpx 20rpx;
    /*border-bottom是底边线 */
    border-bottom: 2rpx solid rgba(218,218,218,0.6);
    padding-bottom: 20rpx;
}
.scroll-height{
    height: 800rpx;
}
.history-list{
    background-color: white;
    border-radius: 10rpx;
    margin:20rpx;
    padding: 20rpx;
}
.sessionStyle{ 
    background-color:#5a66fc;
    color: white;
}
</style>