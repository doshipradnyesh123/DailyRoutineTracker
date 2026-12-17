"""Scratch-card widget (HTML canvas) for the Sticker Book."""
import html

import streamlit.components.v1 as components

_TEMPLATE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@700;800&family=Fredoka:wght@400;500&display=swap');
*{box-sizing:border-box;margin:0;font-family:'Fredoka',sans-serif;user-select:none;-webkit-user-select:none}
body{background:transparent}
.card{position:relative;height:__H__px;border-radius:22px;border:3px solid #ffb703;overflow:hidden;
 background:linear-gradient(135deg,#fff8e1,#ffe9a8);text-align:center;box-shadow:0 6px 16px rgba(255,140,0,.25)}
.under{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px;color:#2d2a4a}
.em{font-size:3.4rem;animation:wig 2s ease-in-out infinite}
.nm{font-family:'Baloo 2',sans-serif;font-weight:800;font-size:1.25rem;line-height:1.1}
.how{font-size:.82rem;opacity:.8;margin-top:2px}
canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:crosshair;transition:opacity .6s}
.done canvas{opacity:0;pointer-events:none}
.burst span{position:absolute;left:50%;top:50%;font-size:1.3rem;opacity:0;pointer-events:none}
.done .burst span{animation:fly 1s ease-out forwards}
@keyframes fly{0%{opacity:1;transform:translate(-50%,-50%) scale(.4)}100%{opacity:0;transform:translate(calc(-50% + var(--x)),calc(-50% + var(--y))) scale(1.2)}}
@keyframes wig{0%,100%{transform:rotate(-7deg) scale(1)}50%{transform:rotate(7deg) scale(1.12)}}
</style>
<div class="card" id="card">
  <div class="under"><div class="em">__EMOJI__</div><div class="nm">__NAME__</div><div class="how">__HOW__</div></div>
  <div class="burst" id="burst"></div>
  <canvas id="c"></canvas>
</div>
<script>
const card=document.getElementById('card'),cv=document.getElementById('c'),ctx=cv.getContext('2d');
function size(){const r=card.getBoundingClientRect();cv.width=r.width;cv.height=r.height;paint()}
function paint(){
  const g=ctx.createLinearGradient(0,0,cv.width,cv.height);
  g.addColorStop(0,'#c9ced6');g.addColorStop(.35,'#f4f6f9');g.addColorStop(.6,'#b9c0ca');g.addColorStop(1,'#e8ebf0');
  ctx.globalCompositeOperation='source-over';ctx.fillStyle=g;ctx.fillRect(0,0,cv.width,cv.height);
  for(let i=0;i<260;i++){ctx.fillStyle='rgba(255,255,255,'+(Math.random()*.5)+')';
    ctx.fillRect(Math.random()*cv.width,Math.random()*cv.height,2,2)}
  ctx.fillStyle='#6b7280';ctx.textAlign='center';ctx.font='800 22px "Baloo 2",sans-serif';
  ctx.fillText('\\u2728 Scratch me! \\u2728',cv.width/2,cv.height/2-4);
  ctx.font='500 14px Fredoka,sans-serif';ctx.fillText('Use your finger or mouse',cv.width/2,cv.height/2+20);
}
size();window.addEventListener('resize',size);
let down=false,strokes=0,finished=false;
function scratch(e){
  if(!down||finished)return;const r=cv.getBoundingClientRect();
  const x=(e.clientX-r.left)*(cv.width/r.width),y=(e.clientY-r.top)*(cv.height/r.height);
  ctx.globalCompositeOperation='destination-out';ctx.beginPath();ctx.arc(x,y,24,0,7);ctx.fill();
  if(++strokes%8===0)check();
}
function check(){
  const d=ctx.getImageData(0,0,cv.width,cv.height).data;let c=0,n=0;
  for(let i=3;i<d.length;i+=64){n++;if(d[i]<20)c++}
  if(c/n>.5){finished=true;card.classList.add('done');burst()}
}
function burst(){
  const b=document.getElementById('burst'),em=['\\u2B50','\\u2728','\\uD83C\\uDF89','\\uD83C\\uDF1F','\\uD83C\\uDF88'];
  for(let i=0;i<16;i++){const s=document.createElement('span');s.textContent=em[i%em.length];
    const a=i/16*6.283,r=70+Math.random()*50;
    s.style.setProperty('--x',Math.cos(a)*r+'px');s.style.setProperty('--y',Math.sin(a)*r+'px');b.appendChild(s)}
}
cv.addEventListener('pointerdown',e=>{down=true;cv.setPointerCapture(e.pointerId);scratch(e)});
cv.addEventListener('pointermove',scratch);
cv.addEventListener('pointerup',()=>{down=false;check()});
cv.addEventListener('pointercancel',()=>{down=false});
</script>
"""


def scratch_card(emoji, name, how, height=200):
    page = (_TEMPLATE.replace("__H__", str(height - 6)).replace("__EMOJI__", emoji)
            .replace("__NAME__", html.escape(name)).replace("__HOW__", html.escape(how)))
    components.html(page, height=height)
