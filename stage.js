// Daily-sample stage: every frame is a pure function of t. Data comes from build/<id>.js (window.D).
(function(){
const D=window.D, st=document.getElementById('stage');
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), sg=(t,a,b)=>cl((t-a)/(b-a)), out=k=>1-Math.pow(1-k,3), lerp=(a,b,k)=>a+(b-a)*k;
const spr=k=>k<=0?0:1-Math.exp(-6*k)*Math.cos(1.7*Math.PI*k);
const K='assets/', PH='assets/photos/';
// ---- people: head at (300,270); viewBox 600x900
const P={
 owner:{skin:'#8A5534',hair:'wrap',hc:'#1d1412',wrap:'#C8402F',top:'#0E7A5A',netela:1,ear:1},
 cashier:{skin:'#6F4229',hair:'short',hc:'#17100e',top:'#F5B700',apron:'#0B5B43',male:1},
 customer:{skin:'#9A623D',hair:'afro',hc:'#22140f',top:'#E4572E',ear:1},
 seller:{skin:'#7A4A2E',hair:'short',hc:'#17100e',top:'#33658A',beard:'#1d1412',male:1},
 baker:{skin:'#875232',hair:'cap',hc:'#1d1412',top:'#D9774A',apron:'#FFFFFF',ear:1},
 husband:{skin:'#6B3F27',hair:'short',hc:'#17100e',top:'#5B4B8A',flour:1,male:1},
 caller:{skin:'#7F4D30',hair:'flat',hc:'#17100e',top:'#C8402F',mega:1,male:1},
 elder:{skin:'#74462C',hair:'old',hc:'#E9E6DF',top:'#FFFFFF',gabi:1,beard:'#E9E6DF',male:1,bless:1},
 shopkeeper:{skin:'#925B38',hair:'braids',hc:'#1b1210',top:'#0E7A5A',ear:1,apron:'#F5B700'},
 mother:{skin:'#80502F',hair:'veil',hc:'#6d655f',top:'#8E3B46',netela:1,ear:1},
 son:{skin:'#80502F',hair:'flat',hc:'#17100e',top:'#33658A',male:1}};
const dark=(c,f=.8)=>'#'+[1,3,5].map(i=>Math.round(parseInt(c.substr(i,2),16)*f).toString(16).padStart(2,'0')).join('');
function person(id,o){const p=P[id],s=p.skin,d=dark(s),{mouth=0,blink=0,mood='happy',tilt=0,arm=0}=o;
 let back='',front='',body='';
 const h=p.hc;
 if(p.hair==='afro') back=`<path d="M300 60C170 50 105 160 118 270C95 350 150 420 215 425L385 425C450 420 505 350 482 270C495 160 430 50 300 60Z" fill="${h}"/>`;
 if(p.hair==='braids') back=`<path d="M170 230C150 340 160 450 175 520L230 520L225 300L375 300L370 520L425 520C440 450 450 340 430 230Z" fill="${h}"/>`;
 if(p.hair==='wrap') back=`<ellipse cx="300" cy="105" rx="92" ry="66" fill="${dark(p.wrap,.85)}"/>`;
 if(p.hair==='veil') back=`<path d="M300 85C165 85 145 230 150 330C140 460 90 520 70 620L530 620C510 520 460 460 450 330C455 230 435 85 300 85Z" fill="#FBF7EC"/>`;
 // body
 body=`<path d="M70 900C70 640 130 540 235 510L365 510C470 540 530 640 530 900Z" fill="${p.top}"/><path d="M235 510Q300 585 365 510L350 470H250Z" fill="${d}"/><path d="M250 380H350V505Q300 555 250 505Z" fill="${d}"/>`;
 if(p.apron) body+=`<path d="M195 620H405L430 900H170Z" fill="${p.apron}"/><path d="M200 622L245 512M400 622L355 512" stroke="${p.apron}" stroke-width="20"/>`;
 if(p.netela) body+=`<path d="M60 900C70 660 120 560 225 512L275 560C220 660 230 780 330 900Z" fill="#FBF7EC"/><path d="M225 512L275 560C220 660 230 780 330 900" fill="none" stroke="#C8402F" stroke-width="13"/><path d="M212 520L258 568C206 660 214 790 306 900" fill="none" stroke="#F5B700" stroke-width="7"/><path d="M200 527L243 575C192 665 200 790 284 900" fill="none" stroke="#0E7A5A" stroke-width="7"/>`;
 if(p.gabi) body+=`<path d="M40 900C45 640 120 530 230 495C250 560 350 560 370 495C480 530 555 640 560 900Z" fill="#FBF7EC"/><path d="M370 495C390 600 330 700 150 760" fill="none" stroke="#E2DAC4" stroke-width="10"/><path d="M400 512C420 640 340 740 130 800" fill="none" stroke="#0E7A5A" stroke-width="12"/><path d="M412 520C434 650 350 760 126 822" fill="none" stroke="#F5B700" stroke-width="8"/>`;
 body=`<rect x="${p.gabi?42:71}" y="895" width="${p.gabi?516:458}" height="600" fill="${p.gabi?'#FBF7EC':p.top}"/>`+body;
 // face
 let face=`<ellipse cx="178" cy="285" rx="22" ry="34" fill="${d}"/><ellipse cx="422" cy="285" rx="22" ry="34" fill="${d}"/><path d="M180 240C180 130 420 130 420 240C425 340 385 430 300 432C215 430 175 340 180 240Z" fill="${s}"/>`;
 if(p.ear) face+=`<circle cx="176" cy="330" r="13" fill="#F5B700"/><circle cx="424" cy="330" r="13" fill="#F5B700"/>`;
 if(p.beard) face+=`<path d="${id==='elder'?'M180 285C178 520 260 545 300 545C340 545 422 520 420 285C414 350 392 372 356 356C330 342 270 342 244 356C208 372 186 350 180 285Z':'M181 290C190 450 410 450 419 290C405 345 360 340 300 338C240 340 195 345 181 290Z'}" fill="${p.beard}"/>`;
 const ey=275, eh=lerp(17,1.5,blink);
 const br={stern:[14,-6],worry:[-14,4],shy:[-10,2],happy:[0,-6]}[mood]||[0,0];
 const bw=p.male?12:8, bc=id==='elder'?'#E9E6DF':'#1d1412';
 [[245,1],[355,-1]].forEach(([x,g])=>{face+=`<ellipse cx="${x}" cy="${ey}" rx="21" ry="${eh}" fill="#fff"/>`+(eh>6?`<circle cx="${x+(o.look||0)*7}" cy="${ey+1}" r="11.5" fill="#1a0f0b"/><circle cx="${x+(o.look||0)*7+4}" cy="${ey-4}" r="3.6" fill="#fff"/>`:'')+
  (p.male?'':`<path d="M${x-23*g} ${ey-10}q${23*g} -17 ${46*g} 3" stroke="#1a0f0b" stroke-width="5" fill="none"/>`)+
  `<path d="M${x-28*g} ${ey-38+br[1]-br[0]*.6}Q${x} ${ey-52+br[1]} ${x+26*g} ${ey-38+br[1]+br[0]}" stroke="${bc}" stroke-width="${bw}" stroke-linecap="round" fill="none"/>`});
 face+=`<path d="M297 285q-20 40 -8 48q12 7 26 0" stroke="${dark(s,.68)}" stroke-width="6" fill="none" stroke-linecap="round"/><ellipse cx="222" cy="330" rx="24" ry="14" fill="#D9603A" opacity=".18"/><ellipse cx="378" cy="330" rx="24" ry="14" fill="#D9603A" opacity=".18"/>`;
 if(p.flour) face+=`<g fill="#fff" opacity=".95"><ellipse cx="300" cy="350" rx="58" ry="10"/><circle cx="250" cy="352" r="13"/><circle cx="348" cy="352" r="12"/><circle cx="366" cy="322" r="9"/><circle cx="292" cy="318" r="9"/><circle cx="332" cy="412" r="8"/></g>`;
 const m=cl(mouth), up=mood==='happy'?14:mood==='worry'||mood==='stern'?-7:3, mw=36+4*(1-m), my=378;
 face+=m>.08?`<path d="M${300-mw} ${my-up*.4}Q300 ${my-6} ${300+mw} ${my-up*.4}Q${300+mw*.7} ${my+12+38*m} 300 ${my+14+40*m}Q${300-mw*.7} ${my+12+38*m} ${300-mw} ${my-up*.4}Z" fill="#4a1512"/><path d="M${300-mw*.78} ${my-up*.2}Q300 ${my-3} ${300+mw*.78} ${my-up*.2}L${300+mw*.66} ${my+9}H${300-mw*.66}Z" fill="#fff"/>`+(m>.45?`<ellipse cx="300" cy="${my+8+34*m}" rx="${mw*.45}" ry="${8*m}" fill="#c4544a"/>`:''):`<path d="M${300-mw} ${my-up*.4}Q300 ${my+up} ${300+mw} ${my-up*.4}" stroke="#4a1512" stroke-width="8" stroke-linecap="round" fill="none"/>`;
 if(p.hair==='short') front=`<path d="M174 250C160 120 230 95 300 95C370 95 440 120 426 250C412 200 395 180 300 178C205 180 188 200 174 250Z" fill="${h}"/>`;
 if(p.hair==='flat') front=`<path d="M176 245C165 170 178 70 205 72C260 60 340 60 395 72C422 70 435 170 424 245C410 195 395 176 300 174C205 176 190 195 176 245Z" fill="${h}"/>`;
 if(p.hair==='old') front=`<path d="M176 255C160 190 175 150 200 150C190 180 188 210 176 255ZM424 255C440 190 425 150 400 150C410 180 412 210 424 255Z" fill="${h}"/><path d="M182 205C175 95 425 95 418 205C380 165 220 165 182 205Z" fill="#FBF7EC"/><path d="M186 196C230 150 370 150 414 196" stroke="#0E7A5A" stroke-width="9" fill="none"/>`;
 if(p.hair==='afro') front=`<path d="M174 262C165 150 230 118 300 120C370 118 435 150 426 262C408 205 380 182 300 184C220 182 192 205 174 262Z" fill="${h}"/>`;
 if(p.hair==='braids') front=`<path d="M172 265C160 130 230 98 300 98C370 98 440 130 428 265C415 205 370 175 300 150C230 175 185 205 172 265Z" fill="${h}"/>`+[-70,-35,0,35,70].map(x=>`<path d="M${300+x*.35} 100Q${300+x} 125 ${300+x*1.25} ${165+Math.abs(x)*.35}" stroke="#4a342b" stroke-width="4" fill="none"/>`).join('');
 if(p.hair==='wrap') front=`<path d="M172 235C158 110 225 88 300 88C375 88 442 110 428 235C400 178 360 168 300 168C240 168 200 178 172 235Z" fill="${p.wrap}"/><path d="M178 205C220 140 380 140 422 205" stroke="#F5B700" stroke-width="10" fill="none"/><path d="M190 175C230 115 370 115 410 175" stroke="${dark(p.wrap,.8)}" stroke-width="7" fill="none"/>`;
 if(p.hair==='cap') front=`<path d="M176 215C140 190 150 95 215 100C235 50 365 50 385 100C450 95 460 190 424 215C370 180 230 180 176 215Z" fill="#fff"/><path d="M178 215C230 178 370 178 422 215L420 240C370 203 230 203 180 240Z" fill="#E8E2D2"/>`;
 if(p.hair==='veil') front=`<path d="M178 245C172 150 230 130 300 130C370 130 428 150 422 245C405 195 360 175 300 172C240 175 195 195 178 245Z" fill="${h}"/><path d="M150 330C145 180 190 92 300 92C410 92 455 180 450 330C440 220 420 140 300 138C180 140 160 220 150 330Z" fill="#FBF7EC"/><path d="M160 300C165 190 195 128 300 126C405 128 435 190 440 300" stroke="#C8402F" stroke-width="8" fill="none"/>`;
 let hand='';
 const hx=x=>x;
 if(p.bless||arm>0){const a=p.bless?1:arm, y=lerp(900,560,a);hand+=`<path d="M470 900C${520} 820 540 ${y+140} 520 ${y+40}" stroke="${p.gabi?'#FBF7EC':p.top}" stroke-width="84" stroke-linecap="round" fill="none"/><g transform="translate(520 ${y}) rotate(${8+4*Math.sin((o.t||0)*5)})"><ellipse rx="40" ry="46" fill="${s}"/>${[-27,-9,9,27].map((x,i)=>`<rect x="${x-8}" y="${-94+Math.abs(x)*.5}" width="16" height="66" rx="8" fill="${s}"/>`).join('')}<rect x="-58" y="-28" width="17" height="54" rx="8" transform="rotate(-30 -50 0)" fill="${s}"/></g>`;}
 if(p.mega) hand+=`<path d="M100 900C70 800 110 640 175 520" stroke="${p.top}" stroke-width="80" stroke-linecap="round" fill="none"/><g transform="translate(205 415) rotate(${-8+3*Math.sin((o.t||0)*9)})"><path d="M30 -24L-120 -92V92L30 24Z" fill="#F5B700"/><ellipse cx="-120" cy="0" rx="24" ry="92" fill="#C98F00"/><rect x="24" y="-26" width="34" height="52" rx="10" fill="#06301F"/><circle cx="-8" cy="52" r="36" fill="${s}"/></g>`;
 return `<svg viewBox="0 0 600 900" width="600" height="900" style="overflow:visible"><g transform="rotate(${tilt} 300 520)">${p.hair==='veil'?back:''}</g>${body}<g transform="rotate(${tilt} 300 470)">${p.hair==='veil'?'':back}${face}${front}</g>${hand}</svg>`;}
// ---- static DOM
const bgs={shelf:null};
let bg='';
if(D.bg==='shelf'){const it=['berbere','coffee','oil','pasta','soap','rice','honey','biscuits','milk','sugar','lentils','water','flour','eggs','cookies','tomatoes'];bg='<div style="position:absolute;inset:0;background:#7a4d2b"></div>';for(let r=0;r<5;r++){for(let c=0;c<4;c++)bg+=`<div style="position:absolute;left:${24+c*262}px;top:${120+r*300}px;width:246px;height:236px;border-radius:14px;background:url(${PH+it[(r*4+c)%16]}.jpg) center/cover"></div>`;bg+=`<div style="position:absolute;left:0;top:${364+r*300}px;width:1080px;height:34px;background:linear-gradient(#b67a48,#8a5630)"></div>`;}bg+='<div style="position:absolute;inset:0;background:rgba(40,18,4,.30)"></div>';}
else bg=`<img src="assets/photos/${D.bg}_bg.jpg" style="position:absolute;width:1240px;height:2204px;left:-80px;top:-142px" id="bgi"><div style="position:absolute;inset:0;background:linear-gradient(rgba(30,14,4,.28),rgba(30,14,4,.08) 45%,rgba(30,14,4,.35))"></div>`;
st.innerHTML=`<div id="bg" class="a">${bg}</div><div id="crowd" class="a"></div><div id="cast" class="a"></div><div id="prop" class="a"></div><div id="ov" class="a"></div>
<div id="bub"><div id="tail"></div><span></span></div>
<div id="tag"><img src="${K}app_icon.png"><b>አባከስ</b></div>`;
const $=i=>document.getElementById(i);
const PR={till:`<div class="counter"></div><svg style="position:absolute;left:390px;top:1420px" width="300" height="260" viewBox="0 0 300 260"><rect x="70" y="0" width="160" height="84" rx="12" fill="#06301F"/><text x="150" y="58" font-size="46" font-weight="800" fill="#F5B700" text-anchor="middle" font-family="PJ">1,280</text><path d="M40 100H260L290 200H10Z" fill="#DADFD8"/>${[0,1,2].map(r=>[0,1,2,3,4].map(c=>`<rect x="${66+c*36-r*4}" y="${112+r*27}" width="28" height="18" rx="4" fill="${c==4?'#C8402F':'#fff'}"/>`).join('')).join('')}<rect x="0" y="200" width="300" height="60" rx="8" fill="#A9B2A8"/><rect x="125" y="220" width="50" height="12" rx="6" fill="#5c665b"/></svg>`,
 rack:`<div class="counter"></div>`,table:`<div class="counter"></div>`};
$('prop').innerHTML=PR[D.prop];
const line=t=>{let i=0;D.lines.forEach((l,k)=>{if(t>=l.shot)i=k});return i;};
const mid=(l,t)=>{const k=Math.round((t-l.a)*30);return k>=0&&k<l.env.length?l.env[k]:0;};
const fit=(s,max,w,rows)=>Math.min(max,Math.sqrt(w*rows*165/(Math.max(1,s.length)*0.74)));
function words(l,t){const w=l.text.split(' '),n=w.reduce((a,x)=>a+x.length+1,0);let c=0;return w.map(x=>{const a=l.a+(l.b-l.a)*c/n;c+=x.length+1;const k=out(sg(t,a-.08,a+.12));return `<i style="opacity:${lerp(.22,1,k).toFixed(3)}">${x}</i>`}).join(' ');}
window.__meta={dur:D.dur};
window.__seek=async t=>{
 const i=line(t),l=D.lines[i],s=l.s,k=t-l.shot,prev=D.lines[i-1];
 const same=prev&&prev.s.kind===s.kind&&(s.kind!=='phone'||prev.s.screen===s.screen);
 const inn=same?1:spr(sg(k,0,.75));
 const b=$('bgi'); if(b) b.style.transform=`scale(${1+.05*t/D.dur}) translateX(${(8*Math.sin(t*.25)).toFixed(2)}px)`;
 $('tag').style.display=s.kind==='end'?'none':'flex';
 let c='',cr='',ov='';
 const isC=s.kind==='cast'; $('prop').style.display=isC?'block':'none';
 if(isC){const n=s.cast.length;
  s.cast.forEach((id,j)=>{const sp=l.who===id||(l.who==='crowd'&&id==='shopkeeper');const E=sp?mid(l,t):0;
   const isNew=!prev||prev.s.kind!=='cast'||!prev.s.cast.includes(id), e=isNew?spr(sg(k,j*.1,.8+j*.1)):1;
   const pw=prev&&prev.who===id?1:0, act=lerp(pw,sp?1:0,out(sg(k,0,.25)));
   const sc=n===1?1.32:lerp(.98,1.12,act), x=n===1?540:(j?752:290), y=(n===1?895:850)+620*(1-e)+6*Math.sin(t*2+j*2)-10*E;
   const bl=(t*.31+j*.37)%1; const blink=bl>.965?1-Math.abs(bl-.9825)/.0175:0;
   const flip=n>1&&j===0?1:n>1?-1:1; let mood=s.mood; if(!sp&&(mood==='worry'||mood==='shy'))mood='stern'; if(!sp&&s.mood==='stern')mood='worry';
   let ex=''; if(s.hold&&s.hold.who===id)ex=`<img src="${PH+s.hold.photo}.jpg" style="position:absolute;left:140px;top:505px;width:300px;height:230px;object-fit:cover;border-radius:24px;border:8px solid #fff;transform:rotate(${(4*Math.sin(t*4)).toFixed(2)}deg)">${s.hold.tag?`<b class="xl">${s.hold.tag}</b>`:''}`;
   if(s.phone&&s.phone.who===id)ex=`<div style="position:absolute;left:330px;top:${lerp(760,520,out(sg(k,.1,.5)))}px;width:190px;height:360px;border-radius:26px;border:10px solid #0b1a14;overflow:hidden;transform:rotate(8deg);background:#fff"><img src="${K}screens/${s.phone.screen}.jpg" style="width:170px"></div>`;
   c+=`<div style="position:absolute;left:${x-300}px;top:${y}px;width:600px;height:900px;transform-origin:50% 70%;transform:scale(${sc.toFixed(4)});filter:none;opacity:1"><div style="transform:scaleX(1)">${person(id,{mouth:E,blink,mood,look:n>1?(j?-1:1)*.8:0,tilt:(sp?3.2*Math.sin(t*6.5)*(.3+E):1.2*Math.sin(t*1.7+j)),arm:sp&&P[id].male&&!P[id].mega&&!P[id].bless?out(sg(k,.05,.35)):0,t})}</div>${ex}</div>`;});
  if(s.crowd){const jump=Math.abs(Math.sin(k*9))*26*(1-sg(k,.5,1.1));['cashier','customer','seller','son'].forEach((id,j)=>{const e=spr(sg(k,j*.04,.45+j*.04));cr+=`<div style="position:absolute;left:${-30+j*265}px;top:${lerp(1200,690,e)-jump*(j%2?1:.6)}px;transform:scale(.62);transform-origin:50% 0;width:300px"><div style="margin-left:-150px">${person(id,{mouth:mid(l,t),mood:'happy',arm:1,t})}</div></div>`});}
 }
 if(s.kind==='phone'){const pz=same?prev.s.zoom:s.hold?s.zoom:1, pf=same?prev.s.focus:s.focus, wide=r=>r[0]&&r[0][2]-r[0][0]>800, z0=wide(s.rings)?1:s.zoom, z=lerp(same&&wide(prev.s.rings)?1:pz,z0,out(sg(k,.15,.9))), f=lerp(pf,s.focus,out(sg(k,.15,.9)));
  const W=760,H=1010,q=W/1080*z, rx=s.rings[0]; const cx=rx?(s.mid?540:(rx[0]+rx[2])/2):540; let tx=W/2-lerp(540,cx,cl((z-1)*1.6))*q, ty=H/2-f*q; tx=cl(tx,W-1080*q,0); ty=cl(ty,H-2209*q,0);
  let rg=''; s.rings.forEach((r,j)=>{const a=out(sg(k,.75+j*.45,1.05+j*.45)),pl=1+.012*Math.sin(t*7);rg+=`<div style="position:absolute;left:${tx+r[0]*q-6}px;top:${ty+r[1]*q-6}px;width:${(r[2]-r[0])*q}px;height:${(r[3]-r[1])*q}px;border:8px solid ${r[4]==='r'?'#E5484D':'#F5B700'};border-radius:22px;opacity:${a};transform:scale(${lerp(1.25,pl,a)})"></div>`});
  ov=`<div class="ph" style="top:${775+900*(1-inn)}px"><div class="scr"><img src="${K}screens/${s.screen}.jpg" style="position:absolute;left:${tx}px;top:${ty}px;width:${1080*q}px">${rg}</div></div>`;}
 // Telegram: what the Abacus bot really writes under a channel post (backend render.py) and in its chat (texts.py)
 const fm=x=>x.replace(/\*([^*]+)\*/g,'<b>$1</b>').replace(/\n/g,'<br>'), press=(at,x='50%')=>{const q=sg(t,at-.35,at),r=sg(t,at,at+.45);return q>0&&r<1?`<u style="left:${x};opacity:${q*(1-r)};transform:translate(-50%,-50%) scale(${lerp(1.5,.8,q)+r*1.3})"></u>`:''};
 if(s.kind==='tg'||s.kind==='chat'){const tap=s.tap?l.a+(l.b-l.a)*s.tap:1e9; let h='';
  if(s.kind==='tg'){const at=s.to?l.a+(l.b-l.a)*.55:1e9, n=t>=at?s.to:s, fl=s.to?sg(t,at,at+.12)*(1-sg(t,at+.5,at+1.1)):0;
   h=`<div class="tp"><img src="${PH+s.photo}.jpg" style="object-position:50% ${s.pos??40}%"><h5>${s.title}</h5><div class="tf" style="box-shadow:0 0 0 ${10*fl}px #F5B700;background:rgba(245,183,0,${.3*fl})"><em></em>${n.foot.map(x=>`<p>${fm(x)}</p>`).join('')}</div></div><div class="tb" style="filter:brightness(${1-.25*sg(t,tap-.05,tap)*(1-sg(t,tap+.15,tap+.3))})">${n.btn}${press(tap)}</div>`;}
  else h=s.msgs.map((m,j)=>{const at=l.a+(l.b-l.a)*j/s.msgs.length*.85,a=spr(sg(t,at,at+.45)),done=m[3]&&t>=tap;return a<=0?'':`<div class="m ${m[0]}" style="opacity:${cl(a*3)};transform:translateY(${60*(1-a)}px)"><div class="mt">${fm(m[1]+(done?'\n\n'+m[3]:''))}</div>${m[2]&&!done?`<div class="mb">${m[2].map((b,z)=>`<div>${b}${m[3]&&!z?press(tap):''}</div>`).join('')}</div>`:''}</div>`}).join('');
  ov=`<div class="ph" style="top:${775+900*(1-inn)}px"><div class="scr tg"><div class="th"><img src="${s.kind==='tg'?PH+'boutique_bg.jpg':K+'app_icon.png'}"><div><b>${s.kind==='tg'?'Meron Boutique':'Abacus'}</b><small>${s.kind==='tg'?'የቴሌግራም ቻናል':'bot'} · ማሳያ ምሳሌ</small></div></div>${h}</div></div>`;}
 if(s.kind==='proverb'){const long=Math.max(...s.lines.map(x=>x.replace(/\*/g,'').length)); ov=`<div class="pv" style="transform:scale(${lerp(.8,1,inn)}) rotate(-1.5deg)"><h4>የአበው ምሳሌ</h4>${s.lines.map(x=>`<p style="font-size:${Math.min(92,1290/long)}px">${x.replace(/\*([^*]+)\*/g,'<em>$1</em>')}</p>`).join('')}</div>`;}
 if(s.kind==='card'){let ic='';const r=k*1.9;
  if(s.icon==='clock')ic=`<svg width="560" height="560" viewBox="-140 -140 280 280"><circle r="128" fill="#fff" stroke="#06301F" stroke-width="14"/>${[...Array(12)].map((_,j)=>`<rect x="-4" y="-112" width="8" height="20" rx="4" fill="#06301F" transform="rotate(${j*30})"/>`).join('')}<path d="M0 0V-92A92 92 0 0 1 ${92*Math.sin(cl(r/2.6)*Math.PI/3)} ${-92*Math.cos(cl(r/2.6)*Math.PI/3)}Z" fill="#E5484D" opacity=".85"/><rect x="-6" y="-96" width="12" height="104" rx="6" fill="#C8402F" transform="rotate(${cl(r/2.6)*60})"/><circle r="13" fill="#06301F"/></svg>`;
  if(s.icon==='lock')ic=`<div style="position:relative;width:640px;height:640px"><img src="${PH}denim_jacket.jpg" style="width:640px;height:640px;object-fit:cover;border-radius:50px;border:14px solid #fff"><svg style="position:absolute;left:350px;top:330px;transform:scale(${spr(sg(k,.5,1.2))})" width="330" height="340" viewBox="0 0 220 230"><path d="M55 110V75a55 55 0 0 1 110 0V110" stroke="#06301F" stroke-width="24" fill="none"/><rect x="25" y="100" width="170" height="125" rx="24" fill="#F5B700"/><text x="110" y="182" text-anchor="middle" font-size="56" font-weight="800" font-family="NSE" fill="#06301F">ብር</text></svg></div>`;
  if(s.icon==='steps')ic=`<div style="width:860px">${s.items.map((x,j)=>{const at=l.a+(l.b-l.a)*(s.at?s.at[j]:j/s.items.length),a=spr(sg(t,at,at+.6));return `<div class="stp" style="opacity:${cl(a*2)};transform:translateX(${240*(1-a)}px)"><b>${j+1}</b>${x}</div>`}).join('')}</div>`;
  ov=`<div class="cd" style="transform:scale(${lerp(.7,1,inn)})">${ic}</div>`;}
 if(s.kind==='dead') ov=`<div class="ph" style="top:${800+900*(1-inn)}px;height:800px"><div class="scr" style="background:#F7F7F5;height:760px;padding:56px 40px;color:#17211c"><h3>የቀፈ ዕቃ</h3><p style="font-size:35px;color:#5d6963;margin:14px 0 36px">ባለፉት 60 ቀናት ባልተሸጠ ዕቃ ውስጥ የታሰረ ገንዘብ</p>${[['denim_jacket','Denim Jacket','74'],['sweater','Sweater','66']].map((r,j)=>`<div class="rw" style="${j?'':'box-shadow:0 0 0 '+8*out(sg(k,.8,1.1))+'px #F5B700'}"><img src="${PH+r[0]}.jpg"><div><b>${r[1]}</b><br><span>${r[2]} ቀናት በመደርደሪያ ላይ</span></div></div>`).join('')}<p style="font-size:27px;color:#7b8781;margin-top:26px">ማሳያ ምሳሌ</p></div></div>`;
 if(s.kind==='ledger'){const from=s.from||0,m=s.rows.length-from,rows=s.rows.map((r,j)=>{const at=j<from?-9:l.a+(l.b-l.a)*(j-from)/m,a=spr(sg(t,at,at+.5));return `<div class="lr${r[2]==='?'?' q':''}" style="opacity:${cl(a*2)};transform:translateX(${200*(1-a)}px)"><span>${r[0]} <small>${r[1]}</small></span><b>${r[2]}</b></div>`}).join('');
  ov=`<img src="assets/photos/${s.photo}.jpg" class="bg1" style="transform:scale(${1+.02*Math.sin(t)}) rotate(-2deg)">${s.price?`<div class="price">${s.price}</div>`:''}<div class="lg">${rows}${s.note?`<p class="est">${s.note}</p>`:''}</div>`;}
 if(s.kind==='end'){const a=spr(sg(k,0,.7)),bb=spr(sg(k,.35,1)),cc=spr(sg(k,.75,1.4));
  ov=`<div class="end" style="opacity:${sg(k,0,.18)}"><img src="${K}app_icon.png" style="width:330px;border-radius:78px;transform:scale(${a});box-shadow:0 24px 60px rgba(0,0,0,.35)"><h1 style="transform:scale(${a})">አባከስ</h1><h2 style="opacity:${cl(bb)};transform:translateY(${50*(1-bb)}px)">ንግድዎ በእጅዎ።</h2><img src="${K}play_badge_am.png" style="width:560px;margin-top:80px;opacity:${cl(cc)};transform:translateY(${60*(1-cc)}px)"><div class="cr">${D.credit||''}</div></div>`;}
 $('cast').innerHTML=c;$('crowd').innerHTML=cr;$('ov').innerHTML=ov;
 // words on screen
 const B=$('bub'),nar=!isC; const show=s.kind!=='proverb'&&s.kind!=='end'&&s.icon!=='steps'; B.style.display=show?'block':'none';
 if(show){const e=spr(sg(k,.02,.5)); const f=fit(l.text,nar?82:l.text.length>38?76:96,860,3)*(nar&&l.text.length>38?.88:1); B.className=nar?'nar':''; B.querySelector('span').innerHTML=words(l,t); B.style.fontSize=f+'px'; B.style.transform=`scale(${lerp(.75,1,e)})`; B.style.opacity=cl(e*3);
  const j=isC?s.cast.indexOf(l.who):-1; B.style.transformOrigin=(j===0?'25%':j===1?'75%':'50%')+' 100%';
  $('tail').style.display=isC?'block':'none'; $('tail').style.left=(s.cast&&s.cast.length===1?450:l.who==='crowd'?450:j===1?680:200)+'px';}
};
window.__ready=(async()=>{await document.fonts.ready;const im=new Set();const h=[...D.lines].flatMap(l=>[l.s.screen&&K+'screens/'+l.s.screen+'.jpg']).filter(Boolean).concat([K+'app_icon.png',K+'play_badge_am.png',...D.lines.flatMap(l=>[l.s.hold&&l.s.hold.photo,l.s.photo].filter(Boolean).map(x=>PH+x+'.jpg')),PH+'denim_jacket.jpg',PH+'sweater.jpg']);
 window._im=h.map(u=>{const i=new Image();i.src=u;return i});await Promise.all(window._im.map(i=>i.decode().catch(()=>0)));await Promise.all(['500','600','700'].map(w=>document.fonts.load(w+' 40px NSE','አ')));await document.fonts.load('800 40px PJ');await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)));await window.__seek(0);})();
if(location.search.includes('play')){const a=new Audio('build/'+D.id+'.wav');document.onclick=()=>{a.play();(function f(){__seek(a.currentTime);requestAnimationFrame(f)})()}}
})();
