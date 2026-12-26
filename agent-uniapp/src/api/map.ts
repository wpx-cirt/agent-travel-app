
import {projectStore} from "@/store/index"
const pinia=projectStore()
import type{PolylineType} from "@/types/index"
import logpng from "@/static/xingzou.png"
//parentIndex:第几组对话的下标
//childIndex:第几天的数据
export const updateMap=async (parentIndex:number,childIndex:number)=>{
    const messageObj=pinia.messageList[parentIndex]!
    const res=messageObj.locationData!
    messageObj.latitude=res[childIndex].location[0]?.latitude!
    messageObj.longitude=res[childIndex].location[0]?.longitude!
    messageObj.includePoints=[]
    messageObj.markers=[]
    messageObj.polyline=[]
    //在push之前,要将之前的信息清空
    const points:PolylineType[number]["points"]=[]

    res[childIndex]?.location.forEach((item,index)=>{ 
        messageObj.includePoints?.push({
            longitude:item.longitude,
            latitude:item.latitude
        })
        messageObj.markers?.push({
            id:Number(Math.floor(Math.random()*1000))+index,
            latitude:item.latitude,
            longitude:item.longitude,
            iconPath:logpng,
            width:30,
            height:30,
            callout:{
                content:item.city,
                color:"#ffffff",
                borderRadius:3,
                borderColor:"#ff00bf",
                bgColor:"#ff00bf",
                display:"ALWAYS",
                padding:3
            }
        })
        points.push({
            longitude:item.longitude,
            latitude:item.latitude
        })
        messageObj.polyline=[
            {
            points:points,
            color:"#ff00bf",
            width:2
            }
        ]
    })

}