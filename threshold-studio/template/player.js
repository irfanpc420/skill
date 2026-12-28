const $=selector=>document.querySelector(selector);
const config=JSON.parse($('#project').textContent);
const {stops,mode}=config;
const stage=$('#stage'), canvas=$('canvas'), ctx=canvas.getContext('2d');
const dialog=$('dialog'), content=$('#body'), nav=$('nav');
const motion=matchMedia('(prefers-reduced-motion: reduce)');
const clamp=(n,a=0,b=1)=>Math.max(a,Math.min(b,n));
const number=n=>String(n).padStart(2,'0');
const saved=new Set();
const storeKey='threshold:'+location.pathname+':'+config.brand;
try{
  for(const id of JSON.parse(localStorage.getItem(storeKey)||'[]')){
    if(stops.some(s=>s.id===id))saved.add(id);
  }
}catch{}
function node(tag,text,handler){
  const el=document.createElement(tag);
  el.textContent=text;
  if(handler)el.onclick=handler;
  return el;
}
let current=-1, yaw=0, progress=0, target=0, frame=0, manual=false, last=0;
let still=()=>motion.matches||manual||navigator.connection?.saveData;
const maxScroll=()=>Math.max(1,document.documentElement.scrollHeight-innerHeight);
const closest=p=>stops.reduce((a,s,i)=>Math.abs(s.at-p)<Math.abs(stops[a].at-p)?i:a,0);
function jump(i){
  dialog.close();
  i=clamp(i,0,stops.length-1);
  window.scrollTo({top:Math.round(stops[i].at*maxScroll()),behavior:still()?'instant':'smooth'});
}
function panel(title,...children){
  $('#heading').textContent=title;
  content.replaceChildren(...children);
  if(!dialog.open)dialog.showModal();
  $('#close').focus();
}
function details(){
  const s=stops[current];
  const toggle=node('button','',()=>{
    if(saved.has(s.id))saved.delete(s.id);else saved.add(s.id);
    try{localStorage.setItem(storeKey,JSON.stringify([...saved]));}catch{}
    updateList();
    toggle.textContent=saved.has(s.id)?'Remove from list':'Save this stop';
  });
  toggle.className='action';
  toggle.textContent=saved.has(s.id)?'Remove from list':'Save this stop';
  const links=(s.paths||[]).map(id=>{
    const i=stops.findIndex(row=>row.id===id);
    return node('button','Go to '+stops[i].title+' →',()=>jump(i));
  });
  panel(s.spot,node('p',s.detail),toggle,node('button','View saved stops',showList),...links);
}
function updateList(){
  $('#list').textContent=config.action+(saved.size?' · '+saved.size:'');
}
function showList(){
  const items=stops.filter(s=>saved.has(s.id));
  const nodes=items.map(s=>node('button',s.title+'  →',()=>jump(stops.indexOf(s))));
  if(!items.length)nodes.push(node('p','Open a + marker to save stops here.'));
  if(config.sample)nodes.push(node('p','Illustrated concept tour. No reservations are made.'));
  if(items.length){
    nodes.push(node('button','Download your list ↓',()=>{
      const a=node('a','');
      const text=[config.brand,...items.map(s=>s.title+'\n'+s.detail+'\n'+location.href.split('#')[0]+'#'+s.id)].join('\n\n');
      a.href=URL.createObjectURL(new Blob([text],{type:'text/plain'}));
      a.download='my-tour.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
    }));
  }
  if(config.url){
    const a=node('a',config.action+' ↗');a.href=config.url;a.className='action';nodes.push(a);
  }
  panel('Saved stops',...nodes);
}
function guide(){
  panel('Text guide',...stops.flatMap(s=>[node('h3',s.title),node('p',s.copy),node('p',s.detail)]),
    node('button',config.action,showList));
}
function showIndex(){
  const rows=stops.map((s,i)=>node('button',number(i+1)+'     '+s.title,()=>jump(i)));
  if(!motion.matches&&!navigator.connection?.saveData){
    rows.push(node('button',manual?'Restore motion':'Reduce motion',()=>{
      manual=!manual;dialog.close();request();
    }));
  }
  if(mode==='panorama'){
    rows.push(node('button','Rotate panorama left',()=>turn(-35)),node('button','Rotate panorama right',()=>turn(35)));
  }
  panel('Tour index',...rows,node('button','Read text guide',guide));
}
function activate(i){
  current=i;
  const s=stops[i];
  yaw=s.yaw||0;
  $('#chapter').textContent=config.label+'   /   '+number(i+1);
  $('h1').textContent=s.title;$('#copy').textContent=s.copy;
  $('#spot b').textContent=s.spot;
  $('#spot').setAttribute('aria-label',s.spot);
  $('#prev').disabled=!i;
  $('#next').disabled=i===stops.length-1;
  $('#go').textContent=$('#next').disabled?config.action:!i?'Begin the tour':'Next stop';
  $('#scroll').textContent=$('#next').disabled?'↑   Back to start':'↓   Scroll to explore';
  [...nav.children].forEach((el,k)=>{
    if(k===i)el.setAttribute('aria-current','step');else el.removeAttribute('aria-current');
  });
  try{history.replaceState(null,'','#'+s.id);}catch{}
  stage.dataset.stop=s.id;
}

// Decode only nearby stills. A late load never replaces a newer request.
let wanted='', projected=null, pixels=null, imageKey='';
const cache=new Map(), broken=new Set(), pending=new Set();
let queue=[];
function pump(){
  while(queue.length&&pending.size<3){
    const key=queue.shift();
    if(pending.has(key)||broken.has(key)||cache.has(key))continue;
    pending.add(key);
    const img=new Image();
    img.onload=()=>{
      pending.delete(key);cache.set(key,img);
      const cap=mode==='panorama'?2:innerWidth<820?7:11;
      while(cache.size>cap){
        const old=[...cache.keys()].find(k=>k!==wanted);
        cache.delete(old);
      }
      if(key===wanted)request();
      pump();
    };
    img.onerror=()=>{
      pending.delete(key);broken.add(key);
      if(key===wanted)request();
      pump();
    };
    img.src=key;
  }
}
function spherical(img,key,w,h){
  // Project a rectilinear camera into the equirectangular map. Reuse lookups on yaw changes.
  if(!projected||projected.width!==w||projected.height!==h){
    projected=ctx.createImageData(w,h);
    const uv=projected.uv=new Float32Array(w*h*2);
    const f=Math.max(w,h)*.53;
    for(let i=0;i<w*h;i++){
      const x=(i%w-w/2)/f,y=(Math.floor(i/w)-h/2)/f;
      uv[2*i]=Math.atan(x)/(2*Math.PI)+.5;
      uv[2*i+1]=Math.atan2(y,Math.hypot(x,1))/Math.PI+.5;
    }
  }
  if(imageKey!==key){
    const c=document.createElement('canvas');
    c.width=img.naturalWidth;c.height=img.naturalHeight;
    const g=c.getContext('2d');
    g.drawImage(img,0,0);pixels=g.getImageData(0,0,c.width,c.height);imageKey=key;
  }
  const src=new Uint32Array(pixels.data.buffer), dest=new Uint32Array(projected.data.buffer);
  const uv=projected.uv,shift=(yaw/360)%1+1;
  for(let i=0;i<dest.length;i++){
    const x=Math.floor((uv[2*i]+shift)%1*pixels.width);
    dest[i]=src[x+Math.floor(uv[2*i+1]*pixels.height)*pixels.width];
  }
  ctx.putImageData(projected,0,0);
}
function filmTime(p){
  const curve=config.curve||[[0,0],[1,1]];
  const i=curve.findIndex(point=>point[0]>=p);
  if(i<=0)return i===0?0:1;
  const [a,x]=curve[i-1], [b,y]=curve[i];
  return x+(y-x)*(p-a)/(b-a);
}
function paint(p){
  const w=canvas.width,h=canvas.height;
  if(mode!=='film'&&mode!=='panorama')return drawWorld(ctx,w,h,p,mode);
  if(mode==='film'){
    const max=(config.count||96)-1, n=Math.round(filmTime(p)*max);
    const width=innerWidth<820||still()?768:1440;
    const url=i=>width+'-'+i+'.webp';
    wanted=url(n);
    queue=(still()?[0]:[0,1,-1,2,-2]).map(i=>url(clamp(n+i,0,max)));
  }else{
    wanted='pano-'+current+'.webp';queue=[wanted];
  }
  pump();
  const img=cache.get(wanted);
  if(!img){
    if(!canvas.dataset.frame||broken.has(wanted)){
      ctx.fillStyle='#252835';ctx.fillRect(0,0,w,h);delete canvas.dataset.frame;
    }
    $('#status').textContent=broken.has(wanted)?'View unavailable · use the text guide':'Loading view…';
    return;
  }
  cache.delete(wanted);cache.set(wanted,img);
  if(mode==='film'){
    const scale=Math.max(w/img.naturalWidth,h/img.naturalHeight);
    const W=img.naturalWidth*scale,H=img.naturalHeight*scale;
    ctx.drawImage(img,(w-W)*(config.focus??.5),(h-H)/2,W,H);
  }else spherical(img,wanted,w,h);
  canvas.dataset.frame=wanted;
  $('#status').textContent=mode==='panorama'?'Drag sideways or use A / D to look around':'';
}
function request(){if(!frame)frame=requestAnimationFrame(tick);}
function tick(now){
  frame=0;
  target=clamp(scrollY/maxScroll());
  const speed=1-Math.exp(-Math.min(80,now-last)/58);last=now;
  progress=still()?stops[closest(target)].at:progress+(target-progress)*speed;
  if(Math.abs(progress-target)<.0004)progress=target;
  const i=closest(progress);
  if(i!==current)activate(i);
  try{paint(progress);}catch{
    $('#status').textContent='Preview unavailable · use the text guide';
  }
  if(!still()&&Math.abs(progress-target)>.0001)request();
}
function layout(){
  const ratio=Math.min(devicePixelRatio,2,(mode==='panorama'?1024:1920)/Math.max(innerWidth,innerHeight));
  canvas.width=Math.round(innerWidth*ratio);canvas.height=Math.round(innerHeight*ratio);
  delete canvas.dataset.frame;
  document.body.style.height=(100+120*(stops.length-1))+'vh';
  request();
}
function turn(degrees){dialog.close();yaw+=degrees;request();}
let drag;
canvas.style.touchAction='pan-y pinch-zoom';
canvas.onpointerdown=e=>{drag=[e.clientX,yaw,scrollY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
  if(!drag)return;
  const change=(e.clientX-drag[0])/innerWidth;
  if(mode==='panorama'){yaw=drag[1]-change*145;request();}
  else window.scrollTo(0,drag[2]-change*innerHeight*1.8);
};
canvas.onlostpointercapture=()=>{drag=null;};
function init(){
  if("scrollRestoration" in history)history.scrollRestoration="manual";
  const first=stops.findIndex(s=>'#'+s.id===location.hash);
  stops.forEach((s,i)=>{
    const b=node('button','',()=>jump(i));b.setAttribute('aria-label',s.title);
    b.append(node('span',number(i+1)));nav.append(b);
  });
  $('#index').onclick=showIndex;$('#index').setAttribute('aria-label','Tour index');
  $('.skip').onclick=e=>{e.preventDefault();guide();};
  $('#list').onclick=showList;$('#spot').onclick=details;
  $('#close').onclick=()=>dialog.close();
  $('#go').onclick=()=>current===stops.length-1?showList():jump(current+1);
  $('#next').onclick=()=>jump(current+1);$('#prev').onclick=()=>jump(current-1);
  $('#scroll').onclick=()=>jump(current===stops.length-1?0:current+1);
  $('#wordmark').onclick=e=>{e.preventDefault();jump(0);};
  addEventListener('keydown',e=>{
    if(dialog.open||e.metaKey||e.altKey||e.ctrlKey)return;
    if(mode==='panorama'&&['a','d'].includes(e.key))turn(e.key==='a'?-20:20);
    if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
      e.preventDefault();jump(current+(e.key==='ArrowRight'?1:-1));
    }
  });
  addEventListener('hashchange',()=>{
    const i=stops.findIndex(s=>'#'+s.id===location.hash);
    if(i>=0){progress=stops[i].at;window.scrollTo(0,progress*maxScroll());request();}
  });
  updateList();motion.addEventListener('change',request);
  addEventListener('scroll',request,{passive:true});
  addEventListener('resize',layout);
  stage.dataset.mode=mode;stage.hidden=false;$('#guide').hidden=true;
  layout();
  if(first>=0)window.scrollTo(0,stops[first].at*maxScroll());
  progress=clamp(scrollY/maxScroll());
}
if(ctx&&dialog.showModal)init();
