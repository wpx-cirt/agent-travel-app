<template>
    <view class="map-view">
        <text class="map-title">路线地图</text>
        <map class="map-style"
        :id="pinia.messageList[index]?.mapId"
        :longitude="pinia.messageList[index]?.longitude"
        :latitude="pinia.messageList[index]?.latitude"
        :markers="pinia.messageList[index]?.markers"
        :polyline="pinia.messageList[index]?.polyline"  
        :include-points="pinia.messageList[index]?.includePoints"
        >
        </map>
         <!--切换天数-->
        <view class="item-day" v-if="(pinia.messageList[index]?.locationData?.length??0)> 0">
        <text  v-for="(item,dayIndex) in pinia.messageList[index]?.locationData" 
        :key="dayIndex"
        :class="{'select-day':dayIndex==selectIndex}"
        @click="changeDay(dayIndex)"
        >
            {{item.day}}
        </text>
    </view>
    </view>

</template>
<script setup lang="ts">
import {projectStore} from "@/store/index"
import {updateMap} from '@/api/map'
import {ref} from "vue"
const pinia=projectStore()
//父级下标
const prop = defineProps<{
    index:number
}>()
const selectIndex=ref(0)
//切换天数
const changeDay=(childrenIndex:number)=>{
    selectIndex.value=childrenIndex
    updateMap(prop.index,childrenIndex)
}

</script>

<style scoped>
.map-view{
    border-radius: 20rpx;
}
.map-title{
    font-size: 30rpx;
    padding-bottom: 20rpx;
    font-weight: bold;
}
.map-style{
    width: 100%;
    height: 450rpx;
}
.item-day{
    display: flex;
    align-items: center;
    background-color: magenta;
    border-radius: 20rpx;
    margin-top: 20rpx;
    color: white;
}
.item-day text{
    padding: 7rpx 15rpx;
    font-size: 27rpx;
    border-right: 10rpx;
    margin:10rpx;
    background:none;
}
.select-day{
    background-color: white !important;
    color: black !important;
}
</style>