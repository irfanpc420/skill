// Perspective projection for a colonnade, an orbital pass and a vertical dive.
function drawWorld(ctx,w,h,p,kind) {
  const tau=Math.PI*2, u=Math.min(w,h), narrow=w<h, cx=w*(narrow?.52:.64), cy=h*(narrow?.405:.54);
  const {sin,cos,pow,abs}=Math;
  let seed=241;
  function random(){seed=(seed*16807)%2147483647;return seed/2147483647}
  function fill(color,x=0,y=0,W=w,H=h){ctx.fillStyle=color;ctx.fillRect(x,y,W,H)}
  function gradient(y,H,colors){
    const g=ctx.createLinearGradient(0,y,0,y+H);
    colors.forEach((c,i)=>g.addColorStop(i/(colors.length-1),c));return g;
  }
  function disk(x,y,r,c){
    ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fillStyle=c;ctx.fill();
  }
  function glow(x,y,r,color){
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');fill(g,x-r,y-r,r*2,r*2);
  }
  function poly(points,color){
    ctx.beginPath();points.forEach(([x,y])=>ctx.lineTo(x,y));ctx.closePath();
    ctx.fillStyle=color;ctx.fill();
  }
  function line(x,y,X,Y,color,size=1){
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(X,Y);ctx.strokeStyle=color;ctx.lineWidth=size;ctx.stroke();
  }
  if(kind==='orbit'){
    fill(gradient(0,h,['#040a19','#15132b','#111f3c']));
    glow(cx,cy,u*.9,'#87406188');
    for(let i=0;i<1200;i++){
      const z=random(),x=(random()*w+w-u*p*z*.48)%w,y=random()*h;
      disk(x,y,z*z*1.35,'#dae8ffaa');
    }
    const r=u*(.288+.6*p), x=cx+u*(.074-.22*p),y=cy+u*(.7*p-.06);
    ctx.save();ctx.translate(x,y);ctx.rotate(-.33);
    function rings(front){
      for(let i=0;i<135;i++){
        if(i>72&&i<81)continue;
        const a=r*(1.21+i*.007);
        ctx.beginPath();ctx.ellipse(0,0,a,a*(.19-.105*p),0,front?0:Math.PI,front?Math.PI:tau);
        ctx.lineWidth=r*.005;ctx.strokeStyle='rgba(255,220,169,'+(.16+random()*.58)+')';ctx.stroke();
      }
    }
    rings(false);glow(0,0,r*1.22,'#ed8857');disk(0,0,r+2,'#ffeac5');
    ctx.save();ctx.clip();
    fill(gradient(-r,2*r,['#ffe0a6','#ca734b','#ee9960','#912f28','#ffb864']),-r,-r,2*r,2*r);
    for(let i=0;i<240;i++){
      let y=(random()*2-1)*r;
      ctx.beginPath();ctx.moveTo(-r,y);ctx.bezierCurveTo(-.35*r,y+r*.09,.56*r,y+r*.22,r,y);
      ctx.lineWidth=random()**4*r*.05;ctx.strokeStyle=random()>.55?'#7d231729':'#ffebb329';ctx.stroke();
    }
    const shade=ctx.createRadialGradient(-r*.57,r*.28,r*.36,-r*.46,r*.23,r*1.45);
    ['#060921','#0e0920e6','#4920334d','#ffcd8b66'].forEach((c,i)=>shade.addColorStop(i/3,c));
    fill(shade,-r,-r,2*r,2*r);ctx.restore();rings(true);ctx.restore();
    glow(x+r*.68,y-r*.72,u*.17,'#ffc386aa');
    return;
  }
  if(kind==='reef'){
    fill(gradient(-p*h,h*2,['#1b99a5','#064960','#022039','#010c26','#060822']));
    glow(cx,0,u*.88,'#70ffe54d');
    for(let i=0;i<24;i++){
      const x=w*random();
      poly([[x,0],[x+w*random()*.065,0],[x-u*.58,h]],'#adfff509');
    }
    for(let i=0;i<680;i++){
      const z=random();disk(random()*w,(random()*h+h*(3-p*(z+1)))%h,z*z*2,'#cafeff6b');
    }
    for(let i=0;i<15;i++){
      const x=i?w*random():cx+.04*u*sin(8*p),y=i?(random()*h+h*(3-p*1.42))%h:cy-.03*u+.1*u*sin(10*p);
      const r=i?(.016+random()*.054)*u:.197*u;
      ctx.save();ctx.translate(x,y);ctx.rotate(.25*sin(i*4+p*8)-.19);glow(0,0,r*1.65,'#89fff457');
      for(let j=0;j<32;j++){
        const k=random()*1.5-.75;
        ctx.beginPath();ctx.moveTo(k*r,0);
        for(let n=1;n<=42;n++){
          const a=n/42;ctx.lineTo(r*(k*(1-a*.6)+sin(a*10+p*15+k*2)*a*.3),r*a*(2.1+sin(j)*.64));
        }
        ctx.lineWidth=r*(j%5?.004:.028);ctx.strokeStyle=j%5?'#97feff8c':'#99fff549';ctx.stroke();
      }
      ctx.beginPath();ctx.ellipse(0,0,r,r*(.82+sin(15*p+i)*.08),0,Math.PI,tau);
      ctx.bezierCurveTo(r*.57,-r*.15,-r*.62,r*.35,-r,0);
      ctx.fillStyle=gradient(-r,r*1.15,['#e0fff5','#8afceac9','#53dcec78','#d8fff6e8']);ctx.fill();
      for(let j=-12;j<=12;j++){
        ctx.beginPath();ctx.moveTo(0,-r*(.82+sin(15*p+i)*.08));
        ctx.quadraticCurveTo(j*r*.08,-r*.62,j*r*.08,0);
        ctx.strokeStyle='#d5ffff62';ctx.lineWidth=r*.006;ctx.stroke();
      }
      ctx.restore();
    }
    return;
  }
  // Far landscape and the reflected column of sunlight.
  const sx=cx+u*(.014+p*.07),sy=cy-u*(.078-.022*p);
  fill(gradient(0,cy,['#76535a','#d98b5c','#ffd995']));
  glow(sx,sy,.42*u,'#ffe395');disk(sx,sy,u*.041,'#fff8cd');
  for(let i=0;i<5;i++){
    const pts=[[0,cy]];
    for(let j=0;j<=420;j++){
      let a=j/420,b=(a*w-sx)/u+i*1.8+p*.026;
      pts.push([a*w,cy-u*((.052+.16*abs(a*w-sx)/u)*(1-i*.16)+.023*sin(11*b)+
        .009*sin(31*b)+.005*sin(74*b)+.002*random())]);
    }
    pts.push([w,cy]);
    poly(pts,['#db905a77','#c17948aa','#b26540cc','#824335','#512d29'][i]);
  }
  fill(gradient(cy,h-cy,['#f7b668','#874731','#281c21']),0,cy);
  for(let i=0;i<950;i++){
    const y=random(),x=sx+(random()-.5)*u*(.035+y*.34);
    fill('#ffe7a540',x,cy+y*(h-cy),random()*u*.048,random()*2);
  }
  for(let j=0;j<8;j++){
    const x=cx+(.02*j-.084)*u,y=sy-u*(.081+.035*sin(j*6.8)+.012*cos(j*3));
    let a=u*(.002+.003*random());
    line(x-a,y-a*.35,x,y,'#653920',1.25);line(x,y,x+a,y-a*.5,'#653920',1.25);
  }
  const focal=u*(narrow?1.17:1.06), eye=1.68, camera=p*19.6;
  const far=23.6-camera, edge=cy+focal*eye/far;
  fill(gradient(edge,h-edge,['#f9bf7d','#a4613c','#462522','#170f15']),0,edge);
  for(let i=-22;i<=22;i++){
    const slope=(i*1.45-.45)/eye;
    line(cx+slope*(edge-cy),edge,cx+slope*(h-cy),h,'#2919196b',1.3);
  }
  for(let i=24;i>camera+.1;i-=1.6){
    const y=cy+eye*focal/(i-camera);
    if(y<h)line(0,y,w,y,'#512c1e8a',1.4);
  }
  glow(sx,edge,.31*u,'#ffdb8566');
  // Nested stone arches. All edges use the same eye height and focal length.
  for(let j=5;j>=0;j--){
    const z=3.2+j*3.5-camera;
    if(z<.25)continue;
    const f=focal/z,r=f*3.12,bottom=cy+eye*f,top=cy-1.32*f;
    const shift=(.27*sin(p*5)-.12)*f,x=cx+shift;
    if(x-r<0&&x+r>w&&top<0)continue;
    const depth=j/5;
    poly([[x+r,bottom],[x+r+9*f,bottom],[x+r+10*f,bottom+3*f],[x-r,bottom+3*f]],'#31151ab0');
    for(let i=0;i<44;i++){
      const y=bottom+random()*f*1.2;
      fill('#ffe2a124',x+(random()-.5)*f*1.7,y,random()*f*.3,1.3);
    }
    function arch(radius,base){
      ctx.beginPath();ctx.moveTo(-w,base);ctx.lineTo(x-radius,base);
      ctx.arc(x,top,radius,Math.PI,tau);ctx.lineTo(x+radius,base);
      ctx.lineTo(2*w,base);ctx.lineTo(2*w,-h);ctx.lineTo(-w,-h);ctx.closePath();
    }
    const slope=ctx.createLinearGradient(x-5*f,0,x+5*f,0);
    const colors=['#211518','#422324','#a6532d','#431f1b','#160f13','#39201e','#bd6833','#593224','#2b1919'];
    colors.forEach((c,i)=>slope.addColorStop([0,.122,.19,.205,.45,.78,.81,.82,1][i],c));
    arch(r,bottom);ctx.fillStyle=slope;ctx.fill();
    ctx.save();ctx.clip();
    fill('rgba(255,162,81,'+depth*.21+')');
    for(let i=0;i<28;i++){
      const y=bottom-i*f*.65;
      line(0,y,w,y,'#18080729',1.1);
      line(0,y+1,w,y+1,'#ffd59d18');
    }
    for(let i=0;i<8;i++){
      const rr=r+f*(.025+i*.046);
      arch(rr,bottom);ctx.strokeStyle=i===0?'#ffcf88ad':i%2?'#190e1366':'#ec874d47';
      ctx.lineWidth=f*(i===0?.017:.028);ctx.stroke();
    }
    for(const sign of [-1,1]){
      const px=x+sign*4.04*f, y=cy-f*.32;
      if(px<-.5*f||px>w+.5*f)continue;
      fill('#231311',px-.09*f,y-.49*f,.18*f,1.02*f);
      glow(px,y,f*1.25,'#ff9b3877');
      fill('#ffbd5f',px-.043*f,y-.42*f,.086*f,.84*f);
      fill('#fff2b1',px-.016*f,y-.42*f,.032*f,.84*f);
    }
    ctx.restore();
  }
  glow(sx,sy,.27*u,'#ffbd534f');
}
