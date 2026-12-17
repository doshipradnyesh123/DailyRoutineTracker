"""Animated, colourful charts for the Progress tab (Chart.js inside st.iframe)."""
import json

import streamlit as st

_PAGE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@700;800&family=Fredoka:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0;font-family:'Fredoka',sans-serif}
body{background:transparent;padding:4px}
.card{height:__H__px;background:linear-gradient(180deg,rgba(255,255,255,.96),rgba(255,244,214,.92));border:3px solid #fff;
 border-radius:24px;padding:12px 14px 10px;box-shadow:0 8px 22px rgba(108,92,231,.2);display:flex;flex-direction:column;
 animation:rise .7s ease both}
h3{font-family:'Baloo 2',sans-serif;font-size:1.3rem;color:#2d2a4a;margin-bottom:2px}
.box{position:relative;flex:1;min-height:0}
.kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:12px;padding:4px}
.tile{border-radius:20px;padding:12px 6px;color:#fff;text-align:center;box-shadow:0 6px 14px rgba(0,0,0,.18);
 animation:pop .7s cubic-bezier(.2,1.4,.4,1) both}
.ti{font-size:1.9rem;display:inline-block;animation:bob 2s ease-in-out infinite}
.tv{font-family:'Baloo 2',sans-serif;font-size:1.9rem;font-weight:800;line-height:1.1}
.tl{font-size:.85rem;opacity:.95}
@keyframes pop{0%{transform:scale(.2);opacity:0}100%{transform:scale(1);opacity:1}}
@keyframes rise{0%{transform:translateY(24px);opacity:0}100%{transform:none;opacity:1}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
</style>
<div id="root"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<script>
const KIND="__KIND__", D=__DATA__, TITLE="__TITLE__";
const root=document.getElementById('root');
if(KIND==='kpi'){
  root.innerHTML='<div class="kpi">'+D.items.map((t,i)=>
   '<div class="tile" style="background:linear-gradient(135deg,'+t.c0+','+t.c1+');animation-delay:'+(i*.1)+'s">'+
   '<div class="ti">'+t.icon+'</div><div class="tv" data-v="'+t.value+'" data-d="'+(t.dec||0)+'" data-s="'+(t.suffix||'')+'">0</div>'+
   '<div class="tl">'+t.label+'</div></div>').join('')+'</div>';
  document.querySelectorAll('.tv').forEach(el=>{
    const v=parseFloat(el.dataset.v),d=parseInt(el.dataset.d),s=el.dataset.s,t0=performance.now();
    (function f(now){const p=Math.min((now-t0)/1500,1),e=1-Math.pow(1-p,3);
      el.textContent=(v*e).toFixed(d)+s; if(p<1)requestAnimationFrame(f)})(t0)});
} else {
  root.innerHTML='<div class="card"><h3>'+TITLE+'</h3><div class="box"><canvas id="c"></canvas></div></div>';
  const ctx=document.getElementById('c').getContext('2d');
  Chart.defaults.font.family="Fredoka, sans-serif"; Chart.defaults.font.size=13; Chart.defaults.color="#4a4770";
  const grad=(a,b)=>c=>{const ch=c.chart;if(!ch.chartArea)return a;
    const g=ch.ctx.createLinearGradient(0,ch.chartArea.top,0,ch.chartArea.bottom);g.addColorStop(0,a);g.addColorStop(1,b);return g};
  const tip={backgroundColor:'rgba(45,42,74,.94)',titleFont:{family:'Baloo 2',size:14},padding:10,cornerRadius:12,boxPadding:6};
  const base={responsive:true,maintainAspectRatio:false};
  if(KIND==='xp'){
    new Chart(ctx,{data:{labels:D.labels,datasets:[
      {type:'bar',label:'XP',data:D.xp,backgroundColor:grad('#ff9f43','#ff5fa2'),borderRadius:14,borderSkipped:false,
       yAxisID:'y',order:2,maxBarThickness:48},
      {type:'line',label:'Completed %',data:D.pct,yAxisID:'y1',order:1,borderColor:'#6c5ce7',borderWidth:4,tension:.4,
       fill:true,backgroundColor:grad('rgba(108,92,231,.30)','rgba(108,92,231,0)'),
       pointRadius:D.pct.map(p=>p>=100?10:5),pointHoverRadius:11,pointStyle:D.pct.map(p=>p>=100?'star':'circle'),
       pointBackgroundColor:D.pct.map(p=>p>=100?'#ffb703':'#fff'),pointBorderColor:D.pct.map(p=>p>=100?'#e59f00':'#6c5ce7'),pointBorderWidth:3}]},
     options:{...base,interaction:{mode:'index',intersect:false},
      animation:{duration:1700,easing:'easeOutBack',delay:c=>c.type==='data'&&c.mode==='default'?c.dataIndex*90:0},
      plugins:{legend:{labels:{usePointStyle:true,boxWidth:10}},tooltip:{...tip,callbacks:{label:c=>c.dataset.label+': '+c.parsed.y+(c.datasetIndex?'%':' XP')}}},
      scales:{y:{beginAtZero:true,title:{display:true,text:'XP'},grid:{color:'rgba(0,0,0,.06)'}},
              y1:{position:'right',min:0,max:100,ticks:{callback:v=>v+'%'},grid:{drawOnChartArea:false}},
              x:{grid:{display:false}}}}});
  } else if(KIND==='radar'){
    new Chart(ctx,{type:'radar',data:{labels:D.labels,datasets:[{label:'Average completed %',data:D.values,
      backgroundColor:'rgba(255,122,89,.35)',borderColor:'#ff7a59',borderWidth:3,pointRadius:8,pointHoverRadius:11,
      pointBackgroundColor:['#ff9f43','#54a0ff','#1dd1a1','#8e7cf3'],pointBorderColor:'#fff',pointBorderWidth:2}]},
     options:{...base,animation:{duration:2000,easing:'easeOutElastic'},plugins:{legend:{display:false},tooltip:{...tip,callbacks:{label:c=>c.parsed.r+'% done'}}},
      scales:{r:{min:0,max:100,ticks:{stepSize:25,backdropColor:'transparent',callback:v=>v+'%'},
        pointLabels:{font:{size:14,weight:'600'}},grid:{color:'rgba(0,0,0,.09)'},angleLines:{color:'rgba(0,0,0,.09)'}}}}});
  } else if(KIND==='mood'){
    const center={id:'center',afterDraw(ch){const a=ch.chartArea,x=(a.left+a.right)/2,y=(a.top+a.bottom)/2,c=ch.ctx;
      c.save();c.textAlign='center';c.fillStyle='#2d2a4a';c.font='800 36px "Baloo 2"';c.fillText(D.total,x,y+8);
      c.font='500 13px Fredoka';c.fillText('days',x,y+28);c.restore()}};
    new Chart(ctx,{type:'doughnut',plugins:[center],data:{labels:D.labels,datasets:[{data:D.values,backgroundColor:D.colors,
      borderColor:'#fff',borderWidth:4,hoverOffset:16}]},
     options:{...base,cutout:'62%',animation:{animateRotate:true,animateScale:true,duration:1800,easing:'easeOutBounce'},
      plugins:{legend:{position:'bottom',labels:{usePointStyle:true,padding:12}},tooltip:{...tip,callbacks:{label:c=>' '+c.parsed+' day(s)'}}}}});
  } else if(KIND==='sleep'){
    new Chart(ctx,{type:'line',data:{labels:D.labels,datasets:[
      {label:'😴 Sleep (hours)',data:D.sleep,borderColor:'#54a0ff',backgroundColor:grad('rgba(84,160,255,.45)','rgba(84,160,255,0)'),
       fill:true,tension:.45,borderWidth:4,pointRadius:6,pointBackgroundColor:'#fff',pointBorderColor:'#54a0ff',pointBorderWidth:3,pointHoverRadius:10},
      {label:'📱 Screen time (hours)',data:D.screen,borderColor:'#ff7a59',backgroundColor:grad('rgba(255,122,89,.40)','rgba(255,122,89,0)'),
       fill:true,tension:.45,borderWidth:4,pointRadius:6,pointBackgroundColor:'#fff',pointBorderColor:'#ff7a59',pointBorderWidth:3,pointHoverRadius:10}]},
     options:{...base,interaction:{mode:'index',intersect:false},
      animation:{duration:1800,easing:'easeInOutQuart',delay:c=>c.type==='data'&&c.mode==='default'?c.dataIndex*80:0},
      plugins:{legend:{labels:{usePointStyle:true,boxWidth:10}},tooltip:{...tip,callbacks:{label:c=>c.dataset.label+': '+c.parsed.y+' h'}}},
      scales:{y:{beginAtZero:true,title:{display:true,text:'hours'},grid:{color:'rgba(0,0,0,.06)'}},x:{grid:{display:false}}}}});
  }
}
</script>
"""


def render(kind, title, data, height=360):
    """kind: kpi | xp | radar | mood | sleep"""
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = (_PAGE.replace("__H__", str(height - 14)).replace("__KIND__", kind)
            .replace("__TITLE__", title.replace('"', "'")).replace("__DATA__", payload))
    if hasattr(st, "iframe"):
        st.iframe(page, height=height)
    else:
        import streamlit.components.v1 as components
        components.html(page, height=height)
