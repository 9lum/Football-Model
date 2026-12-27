'use client';
import {useEffect,useRef} from 'react';
const SEMANTIC_COLORS=new Set(['#22c55e','#ef4444','#39cda5','#ef8a82','#63dca1','#ff9c9c','#10b981','#f43f5e','#16a34a','#dc2626','#34d399','#fb7185']);
export default function Chart({option,label,height=300}:{option:any,label:string,height?:number}){
 const ref=useRef<HTMLDivElement>(null);
 useEffect(()=>{
  let chart:any,disposed=false;let observer:ResizeObserver,appearance:MutationObserver;
  import('echarts').then(echarts=>{
   if(disposed||!ref.current)return;
   chart=echarts.init(ref.current,'dark',{renderer:'canvas'});
   const apply=()=>{
    if(disposed||!ref.current)return;
    const mode=document.documentElement.dataset.appearance,light=mode==='white',redFan=mode==='ember',themed=light||redFan;
    const fontFamily=getComputedStyle(ref.current).fontFamily,ink=light?'#344f5a':redFan?'#E9CAEF':'#c1cddd',line=light?'#cbd9dc':redFan?'#573044':'#344156',grid=light?'#dce7e8':redFan?'#321526':'#273244';
    const axis=(value:any):any=>Array.isArray(value)?value.map(axis):value?{...value,axisLabel:{...value.axisLabel,color:themed?ink:value.axisLabel?.color||ink},nameTextStyle:{...value.nameTextStyle,color:ink},axisLine:{...value.axisLine,lineStyle:{...value.axisLine?.lineStyle,color:themed?line:value.axisLine?.lineStyle?.color||line}},splitLine:{...value.splitLine,lineStyle:{...value.splitLine?.lineStyle,color:themed?grid:value.splitLine?.lineStyle?.color||grid}}}:value;
    const tooltip=option.tooltip&&!Array.isArray(option.tooltip)?{...option.tooltip,backgroundColor:light?'rgba(255,255,255,.96)':redFan?'rgba(28,12,21,.97)':'rgba(20,30,45,.96)',borderColor:line,textStyle:{...option.tooltip.textStyle,fontFamily,color:ink}}:option.tooltip;
    const palette=light?['#087f75','#657984','#715b94','#a1642d']:['#E9CAEF','#9D3ECD','#d76a6f','#B22A26'];
    const series=themed?(option.series||[]).map((s:any,i:number)=>{
     const original=s.itemStyle?.color??s.lineStyle?.color;
     // Keep outcome colors and per-point probability callbacks meaningful.
     const preserve=redFan&&(typeof original==='function'||(original&&typeof original==='object')||SEMANTIC_COLORS.has(String(original).toLowerCase()));
     const color=preserve?original:palette[i%palette.length];
     const lineColor=typeof color==='function'?(s.lineStyle?.color||palette[i%palette.length]):color;
     return {...s,itemStyle:{...s.itemStyle,color},lineStyle:{...s.lineStyle,color:lineColor},...(s.areaStyle?{areaStyle:{...s.areaStyle,color:lineColor,opacity:.07}}:{})};
    }):option.series;
    chart.setOption({backgroundColor:'transparent',...option,...(themed?{color:palette}:{}),textStyle:{...option.textStyle,fontFamily,color:ink},xAxis:axis(option.xAxis),yAxis:axis(option.yAxis),legend:option.legend?{...option.legend,textStyle:{...option.legend.textStyle,color:ink,fontFamily}}:undefined,...(tooltip?{tooltip}:{}),series},true);
   };
   apply();observer=new ResizeObserver(()=>chart?.resize());observer.observe(ref.current);
   appearance=new MutationObserver(apply);appearance.observe(document.documentElement,{attributes:true,attributeFilter:['data-appearance']});
  });
  return()=>{disposed=true;observer?.disconnect();appearance?.disconnect();chart?.dispose()};
 },[option]);
 return <div ref={ref} role="img" aria-label={label} style={{height:height===300?'var(--chart-height, 300px)':height,width:'100%'}}/>;
}
