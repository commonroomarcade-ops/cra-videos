// Shared drawing kit. Everything is a pure function of time t, so any frame can be drawn on its own.
const c=document.getElementById('c'),g=c.getContext('2d'),W=1080,H=1920,TAU=Math.PI*2;
let B={},V=null,IMG={};
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,p)=>a+(b-a)*p,inv=(a,b,x)=>clamp((x-a)/(b-a));
const ease=p=>{p=clamp(p);return p*p*(3-2*p)},out=p=>1-Math.pow(1-clamp(p),3),pop=p=>{p=clamp(p);const s=1.70158;return p<=0?0:1+(s+1)*Math.pow(p-1,3)+s*Math.pow(p-1,2)};
const bounce=p=>{p=clamp(p);const n=7.5625,d=2.75;if(p<1/d)return n*p*p;if(p<2/d)return n*(p-=1.5/d)*p+.75;if(p<2.5/d)return n*(p-=2.25/d)*p+.9375;return n*(p-=2.625/d)*p+.984375};
const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const S=id=>B[id][0],E=id=>B[id][1];                     // start and end of a spoken line
let FAM='Noto';
const F=(s,w=700,f)=>g.font=`${w} ${s}px ${f||FAM}`;
function rr(x,y,w,h,r,f,s,lw){g.beginPath();g.roundRect(x,y,w,h,r);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=lw||4;g.stroke()}}
function circ(x,y,r,f,s,lw){g.beginPath();g.arc(x,y,Math.max(0,r),0,TAU);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=lw||4;g.stroke()}}
function ell(x,y,a,b,r,f){g.beginPath();g.ellipse(x,y,Math.max(0,a),Math.max(0,b),r,0,TAU);g.fillStyle=f;g.fill()}
function line(pts,col,w,cap='round'){g.beginPath();pts.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.strokeStyle=col;g.lineWidth=w;g.lineCap=cap;g.lineJoin='round';g.stroke()}
function poly(pts,f){g.beginPath();pts.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.closePath();g.fillStyle=f;g.fill()}
function glow(x,y,r,a,col='255,190,90'){if(a<=0)return;const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${col},${a})`);q.addColorStop(1,`rgba(${col},0)`);g.fillStyle=q;g.fillRect(x-r,y-r,2*r,2*r)}
function text(s,x,y,size,col='#fff',al='center',w=700,f){F(size,w,f);g.textAlign=al;g.textBaseline='alphabetic';g.fillStyle=col;g.fillText(s,x,y)}
function at(x,y,s,fn,rot=0){if(s<=0)return;g.save();g.translate(x,y);if(rot)g.rotate(rot);g.scale(s,s);fn();g.restore()}
function shadow(fn,b=26,y=12,col='rgba(0,0,0,.32)'){g.save();g.shadowColor=col;g.shadowBlur=b;g.shadowOffsetY=y;fn();g.restore()}
const grad=(y0,y1,...s)=>{const q=g.createLinearGradient(0,y0,0,y1);s.forEach((k,i)=>q.addColorStop(i/(s.length-1),k));return q};

// Headline: always the point being made right now. Shrinks to fit, so it can never run off the frame.
function fit(s,max,size,w=700,f){F(size,w,f);const m=g.measureText(s).width;return m>max?size*max/m:size}
function headline(t,st){
  let cur=null,start=0;for(const l of V.lines){if(l.head&&(t>=S(l.id)-.06||!cur)){cur=l;start=S(l.id)-.06}}
  if(cur===V.lines.find(l=>l.head))start=-9;                      // the first one is fully there on frame one
  const p=pop((t-start)/.26),L=cur.head,y0=st.y||300;
  g.save();g.translate(W/2,y0);g.scale(.86+.14*p,.86+.14*p);g.globalAlpha=clamp((t-start)/.1);
  L.forEach((s,i)=>{const big=L.length==1||i==L.length-1,sz=fit(s,900,big?st.big||88:st.small||62),y=L.length==1?30:(i-(L.length-1))*(st.gap||98)+66;
    F(sz);g.textAlign='center';g.lineJoin='round';if(st.stroke){g.strokeStyle=st.stroke;g.lineWidth=16;g.strokeText(s,0,y)}
    g.fillStyle=big?(cur.col||st.bigCol):st.col;g.fillText(s,0,y)});
  g.restore();g.globalAlpha=1}
function badge(s,x,y,r,col,txt='#fff',sc=1){at(x,y,sc,()=>{shadow(()=>circ(0,0,r,col),14,6);text(s,0,r*.36,r*1.05,txt)})}
// Shrinking ring while the viewer decides
function timer(t,a,b,x,y,r,col,back){if(t<a||t>b)return;const p=inv(a,b,t),n=Math.ceil((b-t)/((b-a)/3));circ(x,y,r,back);g.beginPath();g.arc(x,y,r-9,-Math.PI/2,-Math.PI/2+TAU*(1-p));g.strokeStyle=col;g.lineWidth=14;g.lineCap='round';g.stroke();text(String(clamp(n,1,3)),x,y+r*.36,r*1.05,col)}
function tick(x,y,s,col){at(x,y,s,()=>line([[-22,2],[-6,20],[26,-20]],col,13))}
function cross(x,y,s,col){at(x,y,s,()=>{line([[-18,-18],[18,18]],col,13);line([[18,-18],[-18,18]],col,13)})}
function burst(t,t0,x,y,n=18,cols=['#ffce77','#87e6ca','#ff8fb8'],R=230){const p=(t-t0)/.8;if(p<=0||p>=1)return;for(let i=0;i<n;i++){const a=i/n*TAU+rnd(i)*.4,d=out(p)*(R*.6+rnd(i+9)*R*.6);circ(x+Math.cos(a)*d,y+Math.sin(a)*d+p*p*90,(1-p)*13,cols[i%cols.length])}}
const env=(who,t)=>{const e=B.env&&B.env[who];if(!e)return 0;return e[Math.max(0,Math.min(e.length-1,Math.floor(t*30)))]||0};
function pathLen(P){let L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));return L}
function along(P,L,d){d=clamp(d,0,L[L.length-1]);let i=1;while(i<L.length-1&&L[i]<d)i++;const k=(d-L[i-1])/((L[i]-L[i-1])||1);return[lerp(P[i-1][0],P[i][0],k),lerp(P[i-1][1],P[i][1],k),Math.atan2(P[i][1]-P[i-1][1],P[i][0]-P[i-1][0])]}
function partial(P,L,d,col,w){const o=[];for(let i=0;i<P.length&&L[i]<=d;i++)o.push(P[i]);const q=along(P,L,d);o.push([q[0],q[1]]);if(o.length>1)line(o,col,w)}
function spline(K,n=40){const o=[];for(let i=0;i<K.length-1;i++){const a=K[i-1]||K[i],b=K[i],c2=K[i+1],d=K[i+2]||c2;for(let j=0;j<n;j++){const u=j/n,q=k=>.5*(2*b[k]+(c2[k]-a[k])*u+(2*a[k]-5*b[k]+4*c2[k]-d[k])*u*u+(3*b[k]-a[k]-3*c2[k]+d[k])*u*u*u);o.push([q(0),q(1)])}}o.push(K[K.length-1]);return o}

const VIDEOS={};
let first=null;
window.load=async(id,b)=>{B=b||{};V=VIDEOS[id];FAM=V.fam;first=null;if(V.init)await V.init();return 1};
window.meta=id=>({id,lines:VIDEOS[id].lines,music:VIDEOS[id].music,tail:VIDEOS[id].tail||1.6});
window.sfx=()=>V.sfx?V.sfx():[];
window.draw=t=>{
  const D=B.total,k=inv(D-.32,D-.02,t);V.draw(t);
  if(k>0){if(!first){const o=document.createElement('canvas');o.width=W;o.height=H;const keep=document.createElement('canvas');keep.width=W;keep.height=H;keep.getContext('2d').drawImage(c,0,0);V.draw(0);o.getContext('2d').drawImage(c,0,0);first=o;g.drawImage(keep,0,0)}
    g.save();g.globalAlpha=ease(k);g.drawImage(first,0,0);g.restore()}            // ends on its own first frame, so it loops
};
window.loadImg=(k,src)=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>{IMG[k]=i;ok()};i.onerror=()=>no(new Error(src));i.src=src});
