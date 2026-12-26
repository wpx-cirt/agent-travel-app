<template>
    <view class="chat-message" v-for="(item,index) in pinia.messageList" :key="index">
        <!--用户信息-->
        <view class="user-message" v-if="item.role==='user'">
            <text>{{ item.content }}</text>
        </view>
   
        <!--工具回复的信息-->
        <view class="tool-message" v-if="item.role==='assistant' && item.toolList && item.toolList.length>0">
            <text class="tool-think">{{ item.toolThink?"分析思考中...": "分析思考完毕" }}</text>
            <!--步骤条志-->
            <ToolSteps :tool-list="item.toolList"></ToolSteps>
        </view>
        <!--模型回复的信息-->
        <view class="ai-message" v-if="item.role==='assistant' && item.content!=''">
            <towxml :nodes="appContext.$towxml(item.content,'markdown')"></towxml>
        </view>
        <!--模型回复loading骨架屏加载-->
        <view class="loading-circle" v-if="item.loadingCircle">
            <text></text>
            <text></text>
        </view>
        <!-- 地图数据 v-if="item.role==='assistant' && item.content!=''-->
         <view class="view-map" v-if="item.role==='assistant' && item.content!='' && item.modelSuccess">
            <Map style="width: 100%;height: auto;" :index="index"
            v-if="item.locationData && item.locationData.length>0"
            >
            </Map>
            <view class="map-seek" @click="mapSeek(item.content,index)"
            v-if="!item.locationData && !item.mapLoading"
            >
                <text>查看地图规划</text>
                <text class="map-seek-text">点击查看</text>
            </view>
            <view class="loading-circle" v-if="item.mapLoading">
                <text></text>
                <text></text>
            </view>
         </view>
    </view>
    <!--撑出高度-->
    <view style="height:300rpx"></view>
</template>

<script setup lang="ts">
    import {updateMap} from '@/api/map'
    //步骤条
    import ToolSteps from '@/pages/chat/component/ToolSteps.vue'
    import Map from '@/pages/chat/component/map.vue'
    import {projectStore} from '@/store/index'
    const pinia=projectStore()
    import {getCurrentInstance,ref} from 'vue'
    const instance=getCurrentInstance()
    const appContext=ref<any>(null)
    // 全局所有挂载的东西都在这里
    appContext.value=instance?.appContext.config.globalProperties
    import {GetMapLocationApi} from "@/api/request"
    //请求地图数据  
    const mapSeek=async (content:string,index:number) => {
         const res = pinia.messageList[index]!
         res.mapLoading=true
         const resdata=await GetMapLocationApi({content})
         console.log(resdata)
         res.mapLoading=false
         const mapId=String(Date.now()+Math.floor(Math.random()*1000))
         res.mapId=mapId
         res.locationData=resdata.data
        //更新地图
        updateMap(index,0)
         

    }




</script>

<style scoped>
.chat-message{
    display: flex;
    flex-direction: column;
    margin-top: 0,15px;
}
.user-message{
    margin-top: 30rpx;
    max-width: 70%;
    align-self: flex-end;
}
.user-message text{
    line-height: 1.5;
    background-color: #3a71e8;
    color: #ffffff;
    border-radius: 10rpx;
    padding: 10rpx;
    font-size: 30px;
}
.tool-message{ 
    margin-top: 30rpx;
    background-color: #eeeeee;
    padding: 10rpx;
    border-radius: 10rpx;
    font-size: 30px;
}
.tool-think{
    font-weight: blod;
    color: darkmagenta;
    padding-bottom: 6rpx;
}
.ai-message{ 
    margin-top: 30rpx;
    background-color: #ffffff;
    padding: 10rpx;
    border-radius: 10rpx; 
}
.loading-circle{ 
    background-color: #eeeeee;
    padding: 20rpx;
    border-radius: 10rpx;
    margin-top: 30rpx;
}
.loading-circle text:nth-child(1){ 
    width: 50%;
    background-color: wheat;
    margin-bottom: 20rpx;
}
.loading-circle text:nth-child(2){ 
    background-color: wheat;
}
.loading-circle text{ 
    height: 40rpx;
    border-radius: 10rpx;
    background:linear-gradient(90deg,#f0f0f0 25%,#e0e0e0 50%,#f0f0f0 75%);
    background-size: 300% 100%;
    animation: skeleton-loading 1.5s linear infinite;
}
@keyframes skeleton-loading {
    0%{
        background-position: 150% 0;
    }
    100%{
        background-position: -150% 0;
    }
}

.view-map{ 
    background-color: #8bffff;
    border-radius: 10rpx;
    padding: 20rpx;

}
.map-seek{ 
    display: flex;
    justify-content: space-between;
}
.map-seek-text{ 
    font-size: 25px;
}
</style>