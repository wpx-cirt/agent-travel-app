<template>
    <!--顶部按钮,换出对话历史-->
    <view class="menu-view">
        <view class="button-top"></view>
        <view class="menu-style">
            <image
                src="/src/static/chat-list.png"
                mode="widthFix"
                @click="openDrawer"
            />
        </view>
    </view>
    <!--顶部占位符-->
    <view class="ment-view-height"></view>
    <!--聊天界面-->
    <ChatWelcome v-if="pinia.sessionId==''"/> 
    <ChatInput/>
    <ChatWindow/>
    <!--历史记录-->
    <ChatHistory v-show="pinia.switchChat"/>
</template>

<script setup lang="ts">
import { buttonPosition } from '@/api/component-api'
const {but_height,but_top,but_bottom}= buttonPosition()
import {projectStore} from '@/store/index'
const pinia = projectStore()
import ChatWelcome from '@/pages/chat/component/ChatWelcome.vue'
import ChatInput from '@/pages/chat/component/ChatInput.vue'
import ChatWindow from '@/pages/chat/component/ChatWindow.vue'
import ChatHistory from '@/pages/chat/component/ChatHistory.vue'

//打开对话历史页面
const openDrawer = () => {
    if(pinia.disabledStatus)return
    pinia.switchChat = true
}

</script>

<style>
page{
    background-color: #dedfff;
}
.menu-view{
    height: v-bind("but_height");
    background:linear-gradient(
        #e7ebff,#dedfff
    );
    position: fixed;
    top:0;
    left:0;
    right:0;
    z-index: 9999;
}

.button-top{
    height: v-bind("but_top");
}
.menu-style image{
    width: 40rpx;
}
.ment-view-height{
    height: v-bind("but_bottom");
}

</style>