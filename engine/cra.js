// Common Room Arcade: seven 2D "predict it" puzzles with Pinky and friends. Flat, bright, one colour world each.
{
const INK='#2a1238',PINK='#ff5fa8',HOT='#d6186f',CREAM='#fff8ec',NAVY='#1d2a63',GOLD='#ffc23d',TEAL='#19a893';
const P=(who,id,say,head,gap=.25,col,extra)=>({id,who,say,head,gap,col,...extra});
const body=new Path2D('M117 376c7-43 42-91 54-125 5-14 5-23 4-34-12 6-26 22-43 27-21 7-47-7-55-25-9-20 4-34 16-46l45-42 11-37-3-45c-.7-8 7-12 13-6l34 35 25 2 22-44c4-8 12-7 14 2l10 54c23 14 40 37 46 66 10 39 2 66-8 93-10 25-13 55-3 82l14 42c-3 26-195 23-193 1z');
const mane=new Path2D('M253 99c44 16 67 50 65 94-2 46-34 82-24 139 3 16 9 33 16 45l-36 10c-20-43-21-81-9-117 12-32 27-52 26-88 0-32-11-57-38-83z');
const blink=(t,k=0)=>((t+k+.8)%3.3)<.13;
function eye(x,y,r,t,look=0,k=0,brow=0,sad){if(blink(t,k)){line([[x-r,y],[x+r,y]],INK,r*.28)}else{ell(x,y,r,r*1.2,0,'#fff');circ(x+look*r*.35,y+r*.1,r*.56,INK);circ(x+look*r*.35+r*.2,y-r*.2,r*.2,'#fff')}if(brow!=null)line([[x-r*.95,y-r*1.75+brow*r*.5*(sad?-1:1)],[x+r*.95,y-r*1.75-brow*r*.5*(sad?-1:1)]],INK,r*.3)}
function mouth(x,y,w,o,col='#8c1f45'){if(o<.08){g.beginPath();g.arc(x,y-w*.5,w*.75,.25*Math.PI,.75*Math.PI);g.strokeStyle=INK;g.lineWidth=w*.2;g.lineCap='round';g.stroke()}else ell(x,y,w*(.55+.15*o),w*(.12+.6*o),0,col)}
const joyHop=(t,J)=>{let h=0;for(const j of J||[]){const p=(t-j)/.5;if(p>0&&p<1)h=Math.max(h,Math.sin(p*Math.PI))}return h};
function pinky(t,x,y,s,J,flip){const m=env('pinky',t),h=joyHop(t,J),b=Math.sin(t*3.1)*4;g.save();g.translate(x,y-h*60);g.scale(flip?-s:s,s*(1+.02*Math.sin(t*3.1)+.04*h));g.rotate(m*.02);g.translate(-215,-430);
  ell(215,452,150,20,0,'rgba(42,18,56,.22)');rr(88,378,254,52,22,'#c4417f');rr(76,414,278,38,18,HOT);rr(84,374,262,16,8,GOLD);
  g.fillStyle='#ff83bc';g.fill(body);g.save();g.clip(body);g.fillStyle='rgba(255,255,255,.22)';g.beginPath();g.ellipse(120,120,90,190,.35,0,TAU);g.fill();g.fillStyle='rgba(196,30,110,.16)';g.fillRect(250,60,160,360);g.restore();g.fillStyle='#d6458e';g.fill(mane);
  eye(196,146,25,t,-.6,0,.25);circ(178,196,15,'rgba(214,24,111,.28)');circ(92,206,5,'#a82b66');mouth(112,236,22,m);g.restore()}
function crumbs(t,x,y,s,J,toast=0){const m=env('crumbs',t),h=joyHop(t,J);at(x,y-h*40,s,()=>{ell(0,140,170,18,0,'rgba(42,18,56,.22)');const ty=-120-70*toast;for(const k of[-52,52])if(toast>0)rr(k-40,ty,80,100,18,'#e0a050','#a8672a',7);
  g.fillStyle=grad(-130,130,'#8fd0e8','#4a94c4');g.beginPath();g.roundRect(-160,-120,320,250,[70,70,34,34]);g.fill();rr(-104,-112,92,18,9,INK);rr(12,-112,92,18,9,INK);rr(-160,96,320,36,16,'#2f5f8f');rr(158,-50,26,64,10,INK);
  eye(-56,-20,27,t,.5,1.1,.7);eye(56,-20,27,t,.5,1.1,-.7);mouth(0,58,30,m)})}
function duck(t,x,y,s,J,hat=1){const m=env('admiral',t),h=joyHop(t,J);at(x,y-h*40,s,()=>{ell(0,140,160,18,0,'rgba(42,18,56,.22)');ell(20,62,150,82,0,'#ffd23f');g.beginPath();g.moveTo(140,40);g.quadraticCurveTo(210,-10,196,-50);g.quadraticCurveTo(150,-20,120,0);g.fillStyle='#ffd23f';g.fill();ell(56,62,74,44,.15,'#f2b92a');circ(-50,-50,86,'#ffd23f');
  g.save();g.translate(-124,-40);ell(0,-4-8*m,48,15,.1,'#ff8a2b');ell(4,10+14*m,38,12,.1,'#e86f14');g.restore();eye(-66,-72,21,t,-.6,2,.3);if(hat){g.beginPath();g.moveTo(-160,-112);g.quadraticCurveTo(-50,-236,62,-112);g.quadraticCurveTo(-50,-150,-160,-112);g.fillStyle=NAVY;g.fill();line([[-152,-116],[-50,-146],[54,-116]],GOLD,9);circ(-50,-166,15,GOLD)}})}
function kettle(t,x,y,s,J,tilt=0){const m=env('steam',t),h=joyHop(t,J);at(x,y-h*30,s,()=>{for(let i=0;i<3;i++){const u=(t*.5+i/3)%1;circ(-196-u*30,-70-u*120,14+u*24,`rgba(255,255,255,${.7*(1-u)})`)}
  g.beginPath();g.arc(0,-70,104,Math.PI*1.05,-.05*Math.PI);g.strokeStyle='#4b2a72';g.lineWidth=22;g.stroke();g.beginPath();g.moveTo(-96,30);g.quadraticCurveTo(-160,10,-196,-62);g.lineTo(-166,-76);g.quadraticCurveTo(-130,-24,-86,-32);g.closePath();g.fillStyle='#8552c4';g.fill();
  g.beginPath();g.moveTo(-126,120);g.quadraticCurveTo(-150,-70,0,-78);g.quadraticCurveTo(150,-70,126,120);g.closePath();g.fillStyle='#9d68dd';g.fill();ell(0,-78,64,16,0,'#8552c4');circ(0,-98,17,GOLD);rr(-134,106,268,28,14,'#6a3fa3');eye(-42,4,24,t,-.4,.7,.3);eye(42,4,24,t,-.4,.7,-.3);mouth(0,66,24,m)},tilt)}
function king(t,x,y,s,J){const m=env('king',t),h=joyHop(t,J);at(x,y-h*40,s,()=>{ell(0,140,130,16,0,'rgba(42,18,56,.22)');rr(-118,96,236,42,18,'#6d7391');rr(-96,60,192,44,18,'#8d93b2');poly([[-58,66],[58,66],[44,-60],[-44,-60]],'#a7adc9');rr(-74,-78,148,26,13,'#8d93b2');g.beginPath();g.moveTo(-70,-76);g.lineTo(-86,-186);g.lineTo(-44,-150);g.lineTo(0,-208);g.lineTo(44,-150);g.lineTo(86,-186);g.lineTo(70,-76);g.closePath();g.fillStyle='#bcc2dc';g.fill();circ(0,-214,13,GOLD);eye(-26,-112,16,t,-.4,.4,.6);eye(26,-112,16,t,-.4,.4,-.6);mouth(0,-22,20,m)})}
function clockface(x,y,r,h,rim,t,faceCol='#fff'){circ(x,y,r+16,rim);circ(x,y,r,faceCol);for(let i=0;i<12;i++){const a=i/12*TAU,l=i%3?.88:.8;line([[x+Math.sin(a)*r*l,y-Math.cos(a)*r*l],[x+Math.sin(a)*r*.94,y-Math.cos(a)*r*.94]],INK,i%3?5:9)}const a=(h%12)/12*TAU,b=(h%1)*TAU;line([[x,y],[x+Math.sin(a)*r*.5,y-Math.cos(a)*r*.5]],INK,15);line([[x,y],[x+Math.sin(b)*r*.76,y-Math.cos(b)*r*.76]],HOT,9);circ(x,y,12,INK)}
function tock(t,x,y,s,J){const m=env('tock',t),h=joyHop(t,J);at(x,y-h*50,s,()=>{ell(0,140,120,16,0,'rgba(42,18,56,.22)');line([[-70,86],[-96,132]],'#8a2330',20);line([[70,86],[96,132]],'#8a2330',20);const rg=Math.sin(t*40)*4*(m>.1?1:0);circ(-72+rg,-112,42,GOLD);circ(72+rg,-112,42,GOLD);circ(0,0,124,'#e23d4e');circ(0,0,100,'#fff');for(let i=0;i<12;i++){const a=i/12*TAU;circ(Math.sin(a)*86,-Math.cos(a)*86,i%3?4:7,INK)}eye(-34,-14,22,t,-.4,1.7,.4,1);eye(34,-14,22,t,-.4,1.7,-.4,1);mouth(0,42,22,m)})}

function world(t,a,b,dot){g.fillStyle=grad(0,H,a,b);g.fillRect(0,0,W,H);g.save();g.translate(W/2,860);g.rotate(t*.02);g.fillStyle=dot;for(let i=0;i<16;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,1500,i/16*TAU,(i+.5)/16*TAU);g.fill()}g.restore()}
function floor(col){g.fillStyle=col;g.beginPath();g.moveTo(0,1500);g.quadraticCurveTo(W/2,1450,W,1500);g.lineTo(W,H);g.lineTo(0,H);g.fill()}
const ST={y:290,col:INK,bigCol:HOT,big:108,small:70,gap:114,stroke:'rgba(255,255,255,.95)'};
function brand(){text('COMMON ROOM ARCADE',W/2,140,34,INK)}
function pill(t,t0){const p=pop((t-t0)/.35);if(p>0)at(640,1408,p*.92,()=>{shadow(()=>rr(-330,-46,660,92,46,INK));text('commonroomarcade.com',0,16,50,'#fff')})}
function finish(t){headline(t,ST);brand()}
const std=o=>({fam:'Atk',...o});
const ticks=(o,a,n,d=.45)=>{for(let i=0;i<n;i++)o.push([a+i*d,'tick'])};
const cake=(x,y,s)=>at(x,y,s,()=>{ell(0,52,92,16,0,'#dfe6f2');rr(-68,-20,136,70,14,'#ffd9a0');rr(-68,6,136,14,2,PINK);g.beginPath();g.moveTo(-74,-14);g.quadraticCurveTo(-74,-50,0,-50);g.quadraticCurveTo(74,-50,74,-14);for(let i=0;i<4;i++)g.quadraticCurveTo(56-i*37,16,37-i*37,-14);g.fillStyle='#fff';g.fill();circ(0,-60,15,'#e23d4e')});
const crown=(x,y,s,t=0)=>at(x,y,s,()=>{glow(0,0,90,.5,'255,205,80');poly([[-50,34],[-58,-28],[-26,0],[0,-44],[26,0],[58,-28],[50,34]],GOLD);rr(-52,28,104,18,7,'#e39a14');circ(0,-46,8,HOT);circ(-58,-30,7,HOT);circ(58,-30,7,HOT)});

/* 1. Tangled strings ------------------------------------------------------------- */
{const mk=(sx,mid,ex)=>{const k=[[sx,560],[sx,620],...mid,[ex,1120],[ex,1180]];const p=spline(k,36);return{p,L:pathLen(p)}};
 const R1=[mk(200,[[360,740],[820,790],[700,920],[420,860],[330,1000]],540),mk(540,[[260,700],[180,850],[560,960],[860,1010]],880),mk(880,[[600,690],[480,800],[760,900],[380,980]],200)];
 const R2=[mk(170,[[420,690],[760,740],[900,900],[560,1000]],420),mk(417,[[200,720],[330,850],[700,860],[760,1010]],910),mk(663,[[900,700],[620,820],[260,900],[480,1020]],660),mk(910,[[620,680],[380,780],[560,930],[300,1010]],170)];
 const ends1=['cake','sock','fish'],E1=[[200,'cake'],[540,'sock'],[880,'bell']],E2=[[170,'sock'],[420,'bell'],[660,'fish'],[910,'cake']];
 const item=(k,x,y,s=1)=>k=='cake'?cake(x,y+20,s):at(x,y,s,()=>{if(k=='sock'){g.beginPath();g.moveTo(-28,-40);g.lineTo(18,-40);g.lineTo(18,22);g.quadraticCurveTo(70,30,64,56);g.quadraticCurveTo(58,70,30,68);g.lineTo(-10,66);g.quadraticCurveTo(-32,56,-28,30);g.closePath();g.fillStyle='#4a94c4';g.fill();rr(-34,-52,58,22,8,'#fff')}if(k=='bell'){g.beginPath();g.moveTo(-54,44);g.quadraticCurveTo(-40,30,-36,-6);g.quadraticCurveTo(-30,-46,0,-48);g.quadraticCurveTo(30,-46,36,-6);g.quadraticCurveTo(40,30,54,44);g.closePath();g.fillStyle=GOLD;g.fill();circ(0,54,13,'#c98a14')}if(k=='fish'){ell(-6,14,58,32,0,TEAL);poly([[44,14],[84,-14],[84,42]],TEAL);circ(-34,6,6,INK)}});
 VIDEOS['cra-01-strings']=std({music:0,lines:[
  P('pinky','q','One string is tied to the cake. Which one do I pull?',['One string holds the cake.','A, B or C?'],1.7),
  P('pinky','go','Pulling!',['Follow your string…'],2.9),
  P('crumbs','a','It was C. And that was my cake.',['It was C!'],.35,TEAL),
  P('pinky','q2','Again. Four strings now. Be quick.',['Round two. Faster!','A, B, C or D?'],1.9),
  P('pinky','go2','Go!',['Follow it…'],2.2),
  P('crumbs','a2','B! Stop stealing my cake.',['It was B!'],.4,TEAL),
  P('pinky','end','Did you get both? Be honest.',['Did you get both?'],1.3)],
  sfx(){const o=[];ticks(o,E('q')+.15,3,.48);o.push([S('go')+.1,'whoosh'],[S('a'),'ding']);ticks(o,E('q2')+.1,4,.42);o.push([S('go2')+.1,'whoosh'],[S('a2'),'ding'],[S('end')+.1,'pop']);return o},
  draw(t){world(t,'#ffe08a','#ffc46b','rgba(255,255,255,.16)');floor('#f0a24a');const two=t>S('q2')-.1&&t<S('end')-.1,R=two?R2:R1,EN=two?E2:E1,t0=two?S('go2'):S('go'),t1=two?S('a2'):S('a'),n=R.length,fin=t>=t1&&t<(two?S('end')-.1:S('q2')-.1);
   R.forEach(r=>{line(r.p,'rgba(42,18,56,.16)',30)});R.forEach((r,i)=>{line(r.p,'#fff4dc',26);line(r.p,'#7a4a9c',14)});
   const u=clamp((t-t0-.1)/(t1-t0-.15));if(t>t0&&(two?t<S('end')-.1:t<S('q2')-.1))R.forEach((r,i)=>{const L=r.L[r.L.length-1],d=L*ease(u)*.999,win=i==(two?1:2);g.globalAlpha=fin&&!win?.25:1;partial(r.p,r.L,d,['#ff7a45','#19a893',HOT,'#3a78e0'][i],16);const q=along(r.p,r.L,d);if(u<1){glow(q[0],q[1],70,.8,'255,255,255');circ(q[0],q[1],19,['#ff7a45','#19a893',HOT,'#3a78e0'][i],'#fff',6)}g.globalAlpha=1});
   EN.forEach(([x,k],i)=>{const w=k=='cake';item(k,x,1235,w&&fin?1.25+.06*Math.sin(t*14):1)});
   R.forEach((r,i)=>badge('ABCD'[i],r.p[0][0],560,48,['#ff7a45','#19a893',HOT,'#3a78e0'][i],'#fff',1+.05*Math.sin(t*5+i)));
   if(fin)burst(t,t1,two?910:200,1220,22,[HOT,TEAL,'#fff']);
   pinky(t,240,1700,.78,[S('a'),S('a2')]);crumbs(t,760,1610,.8,[],ease(inv(S('a'),S('a')+.2,t))*(t<S('q2')?1:0));
   timer(t,E('q')+.1,S('go')-.05,540,1480,60,HOT,'#fff');timer(t,E('q2')+.1,S('go2')-.05,540,1480,60,HOT,'#fff');
   if(t>S('end')-.1)pill(t,S('end')+.2);finish(t)}});
}

/* 2. Which cup fills first? -------------------------------------------------------- */
{const TR=[[540,610],[540,700]],PI=[ // pipes in the order water meets them
  {p:[[540,700],[200,700],[200,1120]],c:0,plug:[[330,700],1]},{p:[[540,700],[540,860]],c:-1},{p:[[540,860],[415,860],[415,1120]],c:1,plug:[[415,1000],0]},{p:[[540,860],[665,860]],c:-1},{p:[[665,860],[665,1120]],c:2,plug:[[665,960],0]},{p:[[665,860],[880,860],[880,1120]],c:3}];
 PI.forEach(q=>q.L=pathLen(q.p));const CX=[200,415,665,880],V0=430;
 const cutAt=(q)=>{if(!q.plug)return 1e9;let d=0;for(let i=1;i<q.p.length;i++){const a=q.p[i-1],b=q.p[i],pl=q.plug[0];const on=(a[0]==b[0]&&a[0]==pl[0]&&pl[1]>=Math.min(a[1],b[1])&&pl[1]<=Math.max(a[1],b[1]))||(a[1]==b[1]&&a[1]==pl[1]&&pl[0]>=Math.min(a[0],b[0])&&pl[0]<=Math.max(a[0],b[0]));if(on)return d+Math.hypot(pl[0]-a[0],pl[1]-a[1])-12;d+=Math.hypot(b[0]-a[0],b[1]-a[1])}return 1e9};
 VIDEOS['cra-02-tea']=std({music:3,lines:[
  P('steam','q','One kettle. Four cups. Which cup fills first?',['One kettle. Four cups.','Which fills first?'],1.8),
  P('steam','go','Pouring, darling.',['Watch the pipes…'],2.7),
  P('pinky','a','Cup four! The other three are blocked.',['Cup 4! The rest are blocked'],.4,TEAL),
  P('steam','q2','Then I shall pull out one plug. Which cup wins now?',['One plug comes out.','Which fills first now?'],1.6),
  P('steam','go2','And pour.',['Watch again…'],2.3),
  P('pinky','a2','Cup two. It is closer.',['Cup 2! Shorter path'],.4,TEAL),
  P('steam','end','I saw that coming, of course.',['Did you spot the plugs?'],1.3)],
  sfx(){const o=[];ticks(o,E('q')+.15,3,.5);o.push([S('go')+.3,'pour'],[S('go')+1.3,'pour'],[S('a'),'ding'],[S('q2')+1.6,'pop']);ticks(o,E('q2')+.1,3,.48);o.push([S('go2')+.1,'pour'],[S('go2')+1.1,'pour'],[S('a2'),'ding'],[S('end')+.1,'pop']);return o},
  draw(t){world(t,'#c7f3e2','#8fdcc6','rgba(255,255,255,.18)');floor('#56b79c');const two=t>S('q2')-.1&&t<S('end')-.1,t0=two?S('go2'):S('go'),t1=two?S('a2'):S('a'),out2=two&&t>S('q2')+1.6;
   const lenWin=two?90+160+125+260:90+160+125+215+260,sp=lenWin/(t1-t0-.95),flow=t>t0?(t-t0-.15)*sp:0;
   for(const q of[{p:TR},...PI])line(q.p,'#2a1238',64,'butt');for(const q of[{p:TR},...PI])q.p.forEach(p=>circ(p[0],p[1],32,INK));
   for(const q of[{p:TR},...PI]){line(q.p,'#e9fbff',48,'butt');q.p.forEach(p=>circ(p[0],p[1],24,'#e9fbff'))}
   const fills=[0,0,0,0];if(flow>0&&t<(two?S('end')-.1:S('q2')-.1)){const start={};partial(TR,pathLen(TR),flow,'#b9692c',44);const d0=[90,90,250,250,375,375];PI.forEach((q,i)=>{const open=out2&&i==2;const lim=q.plug&&!open?cutAt(q):q.L[q.L.length-1],f=flow-d0[i];if(f>0){partial(q.p,q.L,Math.min(f,lim),'#b9692c',44);if(q.c>=0&&f>q.L[q.L.length-1]&&(!q.plug||open))fills[q.c]=clamp((f-q.L[q.L.length-1])/(sp*.8))}})}
   PI.forEach((q,i)=>{if(!q.plug)return;const[pt,vert]=q.plug,gone=i==2&&two?ease((t-S('q2')-1.6)/.4):0;if(gone>=1)return;g.globalAlpha=1-gone;at(pt[0]+gone*90,pt[1],1,()=>{shadow(()=>rr(vert?-13:-34,vert?-34:-13,vert?26:68,vert?68:26,8,'#e23d4e'),8,4)});g.globalAlpha=1});
   CX.forEach((x,i)=>{const w=fills[i]>=1||(t>t1&&fills[i]>.9),b=w?1.08:1;at(x,1230,b,()=>{g.beginPath();g.arc(72,0,34,-1.2,1.6);g.strokeStyle='#fff';g.lineWidth=18;g.stroke();g.beginPath();g.moveTo(-78,-66);g.lineTo(78,-66);g.quadraticCurveTo(74,66,34,74);g.lineTo(-34,74);g.quadraticCurveTo(-74,66,-78,-66);g.closePath();g.fillStyle='#fff';g.fill();if(fills[i]>0){g.save();g.clip();g.fillStyle='#b9692c';g.fillRect(-90,70-128*fills[i],180,200);g.restore()}text(i+1,0,30,66,fills[i]>.6?'#fff':INK)})});
   rr(400,560,280,40,14,INK);poly([[420,600],[660,600],[580,640],[500,640]],INK);
   if(t>t1&&t<(two?S('end')-.1:S('q2')-.1))burst(t,t1,CX[two?1:3],1160,22,[HOT,'#fff',GOLD]);
   if(t>t0&&t<(two?S('end')-.1:S('q2')-.1)&&flow>0){if(t<t1+.3){g.beginPath();g.moveTo(674,512);g.quadraticCurveTo(596,516,574,572);g.strokeStyle='#b9692c';g.lineWidth=18;g.lineCap='round';g.stroke()}}
   at(790,520,1,()=>kettle(t,0,0,.56,[],t>t0&&t<t1+.3?-.24:0));
   pinky(t,240,1720,.74,[S('a'),S('a2')]);timer(t,E('q')+.1,S('go')-.05,640,1480,70,HOT,'#fff');timer(t,E('q2')+.1,S('go2')-.05,640,1480,70,HOT,'#fff');
   if(t>S('end')-.1)pill(t,S('end')+.2);finish(t)}});
}

/* 3. Follow the cake ---------------------------------------------------------------- */
{const mul=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let q=Math.imul(a^a>>>15,1|a);q=q+Math.imul(q^q>>>7,61|q)^q;return((q^q>>>14)>>>0)/4294967296};
 const slot=i=>[210+(i%3)*330,640+Math.floor(i/3)*250];
 function plan(seed,n,start){const r=mul(seed),pos=[...Array(9).keys()],S1=[];let me=start,moved=0;for(let k=0;k<n;k++){const inc=k==0||r()<.62;let a=inc?pos.indexOf(start):Math.floor(r()*9),b;do{b=Math.floor(r()*9)}while(b==a);S1.push([a,b]);[pos[a],pos[b]]=[pos[b],pos[a]]}return{S1,end:pos.indexOf(start)}}
 let A,Bp;for(let s=1;;s++){A=plan(s,9,4);if(![4].includes(A.end)&&A.end!=8)break}for(let s=50;;s++){Bp=plan(s,9,A.end);if(Bp.end!=A.end&&Bp.end!=4)break}
 function layout(pl,u){const n=pl.S1.length,k=clamp(u)*n,d=Math.min(n,Math.floor(k)),at_=[...Array(9).keys()];for(let i=0;i<d;i++){const[a,b]=pl.S1[i];[at_[a],at_[b]]=[at_[b],at_[a]]}const P=Array(9);at_.forEach((id,s)=>P[id]=slot(s).concat(1));if(d<n){const[a,b]=pl.S1[d],e=ease(k-d),pa=slot(a),pb=slot(b),mx=(pa[0]+pb[0])/2,my=(pa[1]+pb[1])/2,vx=pa[0]-mx,vy=pa[1]-my,an=e*Math.PI;const rot=(vx,vy,an)=>[mx+vx*Math.cos(an)-vy*Math.sin(an)*.55,my+vy*Math.cos(an)+vx*Math.sin(an)*.55];const z=1+.05*Math.sin(an);P[at_[a]]=[...rot(vx,vy,an),z];P[at_[b]]=[...rot(-vx,-vy,an),z]}return P}
 const mini=(x,y,s,t,k,open,has)=>at(x,y,s,()=>{ell(0,92,110,14,0,'rgba(42,18,56,.2)');if(has&&open>0)cake(0,-66-46*open,.72);g.fillStyle=grad(-80,90,'#8fd0e8','#4a94c4');g.beginPath();g.roundRect(-112,-70,224,160,[48,48,22,22]);g.fill();rr(-78,-66,156,13,6,INK);rr(-112,66,224,26,12,'#2f5f8f');eye(-36,-6,17,t,0,k*.37,.5);eye(36,-6,17,t,0,k*.37,-.5);mouth(0,40,16,0)});
 VIDEOS['cra-03-followcake']=std({music:4,answers:{r1:0,r2:0},lines:[
  P('pinky','q','One toaster has the cake. Do not lose it.',['One of them has the cake.','Don’t lose it!'],.35),
  P('pinky','go','Go!',['Follow the cake…'],4.7),
  P('pinky','ask','Which one?',['Which number?'],1.9),
  P('crumbs','a','Number '+(['one','two','three','four','five','six','seven','eight','nine'][A.end])+'. Hands off.',['It’s number '+(A.end+1)+'!'],.6,TEAL),
  P('pinky','q2','Too easy? This time it is twice as fast.',['Too easy?','Now twice as fast'],.2),
  P('pinky','go2','Go!',['Follow it…'],2.35),
  P('pinky','end','Comment your number. I will know if you guessed.',['Comment your number'],1.6)],
  sfx(){const o=[[S('q')+.2,'pop'],[E('q'),'thud']];for(let i=0;i<9;i++)o.push([S('go')+.2+i*(S('ask')-S('go')-.3)/9,'soft']);ticks(o,E('ask')+.1,3,.5);o.push([S('a'),'ding']);for(let i=0;i<9;i++)o.push([S('go2')+.1+i*(S('end')-S('go2')-.2)/9,'soft']);ticks(o,E('end')-.6,4,.5);return o},
  draw(t){world(t,'#bfe6ff','#8cc6f5','rgba(255,255,255,.2)');floor('#5a9fd8');const two=t>S('q2')-.1;let Pp,open=0,id=4;const num=(t>S('ask')-.05&&t<S('q2')-.1)||t>S('end')-.05;
   if(!two){Pp=layout(A,(t-S('go')-.15)/(S('ask')-S('go')-.2));open=t<E('q')?1-ease((t-(E('q')-.35))/.3):ease((t-S('a'))/.25)}else{const pl2=Bp;Pp=layout(pl2,(t-S('go2')-.05)/(S('end')-S('go2')-.1));id=A.end;open=1-ease((t-(E('q2')-.4))/.35)}
   const ord=[...Array(9).keys()].sort((a,b)=>Pp[a][1]-Pp[b][1]);for(const i of ord)mini(Pp[i][0],Pp[i][1],1.08*Pp[i][2],t,i,i==id?open:0,i==id);
   if(num)for(let i=0;i<9;i++){const[x,y]=slot(i);badge(i+1,x+98,y-72,36,(!two&&t>S('a')&&i==A.end)?TEAL:INK,'#fff',pop((t-(two?S('end'):S('ask'))-i*.03)/.25))}
   if(!two&&t>S('a'))burst(t,S('a'),slot(A.end)[0],slot(A.end)[1],24,[HOT,GOLD,'#fff']);
   pinky(t,230,1720,.74,[S('a')]);crumbs(t,770,1620,.78,[S('a')]);timer(t,E('ask')+.05,S('a')-.05,510,1560,58,HOT,'#fff');if(t>S('end')+.6)pill(t,S('end')+.6);finish(t)}});
 VIDEOS['cra-03-followcake'].answers={round1:A.end+1,round2:Bp.end+1};
}

/* 4. Knight against king ------------------------------------------------------------- */
{const n=5,s=88,KN=[[[0,0],[2,1],[4,2]],[[0,0],[1,2],[3,1],[1,0]]],KG=[[[0,0],[1,1],[2,2],[3,2],[4,2]],[[0,0],[1,0]]],CR=[[4,2],[1,0]];
 const sq=(ox,oy,p)=>[ox+(p[0]+.5)*s,oy+(n-1-p[1]+.5)*s];
 function board(ox,oy,pth,cr,step,t,who){shadow(()=>rr(ox-14,oy-14,n*s+28,n*s+28,22,INK));for(let i=0;i<n;i++)for(let j=0;j<n;j++){g.fillStyle=(i+j)%2?'#c9b6ff':'#fff7ff';g.fillRect(ox+i*s,oy+j*s,s,s)}
  const done=step>=pth.length-1;crown(...sq(ox,oy,cr),done?0:.62+.03*Math.sin(t*6));const k=Math.min(pth.length-1,Math.max(0,step)),i=Math.min(pth.length-2,Math.floor(k)),e=ease(clamp((k-i)/.8));for(let q=0;q<=Math.floor(k+.2);q++)if(q>0||1){const c1=sq(ox,oy,pth[Math.min(q,pth.length-1)]);circ(c1[0],c1[1],11,'rgba(214,24,111,.4)')}
  const a=sq(ox,oy,pth[i]),b=sq(ox,oy,pth[i+1]),x=lerp(a[0],b[0],e),y=lerp(a[1],b[1],e)-Math.sin(e*Math.PI)*(who=='pinky'?74:20);if(who=='pinky')pinky(t,x+2,y+38,.21,[]);else king(t,x,y+12,.24,[]);if(done)crown(x,y-(who=='pinky'?66:62),.4)}
 VIDEOS['cra-04-knight']=std({music:1,lines:[
  P('pinky','q','I hop like a knight. He walks one square at a time. Who gets the crown first?',['Knight hops. King walks.','Who gets the crown?'],1.3),
  P('pinky','go','Go!',['Race!'],2.5),
  P('pinky','a','Me! Two hops.',['Pinky! 2 hops'],.35,TEAL),
  P('king','q2','Again. But now the crown is right beside us.',['Now it’s right next door.','Who wins?'],1.5),
  P('king','go2','Begin.',['Race!'],1.9),
  P('king','a2','One step. She needed three.',['King: 1. Pinky: 3!'],.5,TEAL),
  P('pinky','end','Fine. So how many hops to the square diagonally next to me? Comment it.',['And diagonally next door?'],1.4)],
  sfx(){const o=[];ticks(o,E('q')+.1,3,.42);for(let i=0;i<4;i++)o.push([S('go')+.25+i*.6,'knock']);o.push([S('a'),'ding']);ticks(o,E('q2')+.1,3,.45);for(let i=0;i<3;i++)o.push([S('go2')+.35+i*.6,'knock']);o.push([S('a2'),'ding'],[S('end')+.1,'pop']);return o},
  draw(t){world(t,'#e2d6ff','#bfa8f7','rgba(255,255,255,.18)');floor('#8d6fd6');const two=t>S('q2')-.1&&t<S('end')-.1,end=t>=S('end')-.1,r=two?1:0,t0=two?S('go2'):S('go');let st=end?0:Math.max(0,(t-t0-.2)/.6);
   const ox1=62,ox2=578,oy=640;board(ox1,oy,KN[r],CR[r],st,t,'pinky');board(ox2,oy,KG[r],CR[r],st,t,'king');badge('A',ox1+30,oy-54,38,HOT);badge('B',ox2+30,oy-54,38,NAVY);text('knight',ox1+88,oy-38,48,INK,'left');text('king',ox2+88,oy-38,48,INK,'left');
   if(end){const q=sq(ox1,oy,[1,1]);circ(q[0],q[1],38+4*Math.sin(t*8),'rgba(255,194,61,.75)');text('?',q[0],q[1]+20,58,INK)}
   const m1=Math.min(KN[r].length-1,Math.floor(st+.2)),m2=Math.min(KG[r].length-1,Math.floor(st+.2));if(!end&&t>t0){at(ox1+220,1160,1,()=>{rr(-110,-44,220,88,44,m1==KN[r].length-1?TEAL:INK);text(m1+(m1==1?' hop':' hops'),0,18,50,'#fff')});at(ox2+220,1160,1,()=>{rr(-110,-44,220,88,44,m2==KG[r].length-1?TEAL:INK);text(m2+(m2==1?' step':' steps'),0,18,50,'#fff')})}
   if(t>S('a')&&t<S('q2')-.1)burst(t,S('a'),ox1+390,oy+220,20,[HOT,GOLD,'#fff']);if(t>S('a2')&&!end)burst(t,S('a2'),ox2+130,oy+390,20,[NAVY,GOLD,'#fff']);
   pinky(t,240,1720,.78,[S('a')]);king(t,790,1610,.82,[S('a2')]);timer(t,E('q')+.05,S('go')-.05,530,1330,58,HOT,'#fff');timer(t,E('q2')+.05,S('go2')-.05,530,1330,58,HOT,'#fff');if(t>S('end')+1)pill(t,S('end')+1);finish(t)}});
}

/* 5. Last sweet wins ------------------------------------------------------------------ */
{const cols=['#ff5fa8','#19a893','#ffb02e','#5b7cfa','#ff7a45','#a259e6','#22b8d6','#e23d4e'];
 const sweet=(x,y,s,i,r=0)=>at(x,y,s,()=>{shadow(()=>{poly([[-52,0],[-96,-34],[-88,0],[-96,34]],cols[i]);poly([[52,0],[96,-34],[88,0],[96,34]],cols[i]);circ(0,0,58,cols[i])},16,8);g.save();g.beginPath();g.arc(0,0,58,0,TAU);g.clip();g.strokeStyle='rgba(255,255,255,.5)';g.lineWidth=13;for(let k=-1;k<2;k++){g.beginPath();g.moveTo(k*42-30,-70);g.quadraticCurveTo(k*42+34,0,k*42-30,70);g.stroke()}g.restore()},r);
 const spot=(i,n)=>{const top=Math.ceil(n/2);return i<top?[W/2+(i-(top-1)/2)*225,770]:[W/2+(i-top-(n-top-1)/2)*225,1000]};
 VIDEOS['cra-05-lastsweet']=std({music:5,lines:[
  P('pinky','q','Take one, two or three. Whoever takes the last sweet wins. You go first. How many?',['Last sweet wins. You start.','Take 1, 2 or 3?'],1.8),
  P('pinky','m1','Three. That leaves him four.',['Take 3. Leave 4.'],.5,TEAL),
  P('admiral','m2','I will take two.',['Admiral takes 2'],.45),
  P('pinky','a','Then so will I. Last one is mine!',['Last sweet! Pinky wins'],.4,TEAL),
  P('pinky','why','If he is left with four, he cannot win.',['Leave 4 and you can’t lose'],.35),
  P('admiral','q2','Coincidence. Rematch! Eight sweets, and you still go first.',['Now 8 sweets.','You still go first…'],.5),
  P('pinky','end','Hmm. What would you take? Careful.',['What do you take now?'],1.7)],
  sfx(){const o=[];ticks(o,E('q')+.1,4,.45);for(let i=0;i<3;i++)o.push([S('m1')+.15+i*.13,'pop']);for(let i=0;i<2;i++)o.push([S('m2')+.3+i*.13,'pop']);for(let i=0;i<2;i++)o.push([S('a')+.2+i*.13,'pop']);o.push([S('a')+.8,'ding']);for(let i=0;i<8;i++)o.push([S('q2')+1.2+i*.07,'soft']);ticks(o,E('end')+.05,3,.5);return o},
  draw(t){world(t,'#ffd8c4','#ffb199','rgba(255,255,255,.2)');floor('#ef8268');const two=t>S('q2')+1.1,n=two?8:7,gone=i=>{if(two)return[0];if(i>=4)return[t-S('m1')-.15-(6-i)*.13,1];if(i>=2)return[t-S('m2')-.3-(3-i)*.13,-1];return[t-S('a')-.2-(1-i)*.13,1]};
   at(W/2,888,1,()=>{shadow(()=>rr(-480,-250,960,480,60,'#fff'),30,14,'rgba(120,40,20,.3)');rr(-480,-250,960,480,60,null,'#ffe3d6',10)});
   if(!(t>S('why')-.1&&t<S('q2')+1.1))for(let i=0;i<n;i++){const[x,y]=spot(i,n),[q,who]=gone(i);let k=two?pop((t-S('q2')-1.2-i*.07)/.25):1;if(!two&&q>0){const e=ease(q/.4);if(e>=1)continue;sweet(lerp(x,who>0?240:780,e),lerp(y,1460,e)-Math.sin(e*Math.PI)*140,lerp(1,.3,e),i,e*5)}else sweet(x,y+Math.sin(t*3+i)*5,1.06*k,i,Math.sin(t*2+i)*.06)}
   if(t>S('why')-.1&&t<S('q2')+1.1){const u=t-S('why'),rows=[[1,3],[2,2],[3,1]];rows.forEach(([a,b],r)=>{const p=pop((u-.15-r*.3)/.3);if(p<=0)return;at(W/2,720+r*165,p*.96,()=>{for(let k=0;k<4;k++)sweet(-150+k*106-(k>=a?0:16),0,.5,k<a?3:0);text('he takes '+a,-232,14,40,NAVY,'right');text('you take '+b,238,14,40,HOT,'left')})})}
   const left=two?8:t>S('a')+.4?0:t>S('m2')+.6?2:t>S('m1')+.5?4:7;if(!(t>S('why')-.1&&t<S('q2')+1.1))at(W/2,1190,1,()=>{rr(-130,-46,260,92,46,INK);text(left+' left',0,18,54,'#fff')});
   if(t>S('a')+.8&&t<S('why'))burst(t,S('a')+.8,300,1300,26,[HOT,GOLD,'#fff']);
   pinky(t,240,1720,.8,[S('a')+.5]);duck(t,800,1600,.86,[S('q2')]);timer(t,E('q')+.05,S('m1')-.05,520,1420,58,HOT,'#fff');if(t>S('end')+.4)pill(t,S('end')+.4);finish(t)}});
}

/* 6. The duck out of step --------------------------------------------------------------- */
{const C=5,Rw=6,pos=(r,k)=>[186+k*184,560+r*132],odd1=[3,1],odd2=[4,3];
 const dk=(x,y,s,ph,face=1,ring)=>{const b=Math.sin(ph),ro=Math.sin(ph)*.16;if(ring)circ(x,y,86*ring,null,HOT,14);at(x,y-14-22*b,s,()=>{g.scale(face,1);ell(14,40,70,38,0,'#ffd23f');poly([[70,30],[104,-6],[56,10]],'#ffd23f');ell(28,40,34,20,.15,'#f2b92a');circ(-26,-16,41,'#ffd23f');ell(-66,-10,23,10,.1,'#ff8a2b');circ(-36,-24,7,INK)},ro);ell(x,y+48,64,9,0,'rgba(255,255,255,.55)')};
 VIDEOS['cra-06-oddduck']=std({music:2,lines:[
  P('pinky','q','Thirty ducks, dancing together. One is out of step. Find it!',['30 ducks. One is out of step.','Find it!'],4.6),
  P('pinky','a','There! Row four, second along.',['Row 4, duck 2!'],.5,TEAL),
  P('admiral','x','He is new.',['“He’s new.”'],.4),
  P('pinky','q2','This one is much harder. Which duck?',['Harder round.','Which duck now?'],4.4),
  P('pinky','end','Got it? Comment the row and the number.',['Comment: row and duck'],1.8)],
  sfx(){const o=[];for(let i=0;i<9;i++)o.push([E('q')+.1+i*.5,'tick']);o.push([S('a'),'ding'],[S('x'),'quack']);for(let i=0;i<9;i++)o.push([E('q2')+.05+i*.48,'tick']);o.push([S('end'),'pop']);return o},
  draw(t){world(t,'#aeeaf5','#6fd0e6','rgba(255,255,255,.2)');floor('#3aa9c6');rr(40,478,1000,850,50,'rgba(20,130,170,.20)');const two=t>S('q2')-.1,sp=5.2;
   for(let r=0;r<Rw;r++)for(let k=0;k<C;k++){const[x,y]=pos(r,k),o=two?odd2:odd1,is=r==o[0]&&k==o[1];let ph=t*sp+k*.32+r*.2;if(is)ph+=two?1.25:Math.PI;const ring=is&&!two&&t>S('a')?pop((t-S('a'))/.3):0;dk(x,y+30,.92,ph,1,ring)}
   if((t>S('a')&&t<S('q2')-.1)||t>S('end'))for(let r=0;r<Rw;r++)text(r+1,58,pos(r,0)[1]+44,40,INK,'left');
   if(t>S('a')&&!two)burst(t,S('a'),pos(3,1)[0],pos(3,1)[1],22,[HOT,GOLD,'#fff']);
   pinky(t,230,1720,.7,[S('a')]);duck(t,800,1620,.74,[S('x')]);timer(t,S('a')-3.1,S('a')-.05,520,1500,58,HOT,'#fff');timer(t,S('end')-3.1,S('end')-.05,520,1500,58,HOT,'#fff');if(t>S('end')+.4)pill(t,S('end')+.4);finish(t)}});
 VIDEOS['cra-06-oddduck'].answers={round1:'row 4, duck 2',round2:'row 5, duck 4'};
}

/* 7. Three broken clocks ------------------------------------------------------------------ */
{const H0=1.0,STOP=4+40/60,BACK=9+20/60; // hours; real time runs H0 to H0+24
 const real=u=>H0+24*u,shown=[u=>STOP,u=>real(u)-1/60,u=>BACK-24*u],mod=x=>((x%12)+12)%12;
 const hits=[[],[],[]];{const N=24*60*4;for(let k=1;k<=N;k++)for(let i=0;i<3;i++){const f=u=>{const d=mod(shown[i](u)-real(u));return d>6?d-12:d},a=f((k-1)/N),b=f(k/N);if(Math.abs(a-b)<1&&(a==0||a*b<0))hits[i].push(k/N)}}
 VIDEOS['cra-07-clocks']=std({music:7,lines:[
  P('tock','q','One clock stopped. One is a minute slow. One runs backwards. Which is right most often?',['Three broken clocks.','Which is right most often?'],1.8),
  P('tock','go','Let us run one whole day.',['24 hours, sped up…'],5.4),
  P('tock','a','Backwards! Four times a day.',['C! Right 4 times a day'],.5,TEAL),
  P('pinky','why','The stopped one gets two.',['Stopped: right twice'],.4),
  P('tock','x','And the slow one? Never. Not once.',['1 minute slow: never!'],.6,HOT),
  P('pinky','end','So which one would you rather own?',['Which would you keep?'],1.6)],
  sfx(){const o=[];ticks(o,E('q')+.1,4,.45);const a=E('go')+.1,d=S('a')-.25-a;for(let i=0;i<24;i++)o.push([a+d*i/24,'soft']);hits.forEach(h=>h.forEach(u=>o.push([a+d*u,'pop'])));o.push([S('a'),'ding'],[S('x')+.9,'buzz'],[S('end')+.1,'pop']);return o},
  draw(t){world(t,'#fff0c9','#ffd58a','rgba(255,255,255,.24)');floor('#e8a552');const a=E('go')+.1,d=S('a')-.25-a,end=t>S('end')-.1,u=end?0:clamp((t-a)/d);
   const day=mod(real(u)),pm=(real(u)%24)>=12;clockface(540,610,116,real(u),INK,t);cloud('real time',540,776);
   const X=[195,540,885],nm=['stopped','1 min slow','backwards'],lt='ABC',cl=['#ff7a45','#5b7cfa',TEAL];X.forEach((x,i)=>{const n=hits[i].filter(h=>h<=u).length,last=hits[i].filter(h=>h<=u).pop(),fl=last!=null&&u<1?clamp(1-(u-last)*d/.35):0;if(fl>0)glow(x,960,220*fl,.9,'255,255,255');const win=i==2&&t>S('a')&&!end,dead=i==1&&t>S('x')+.9&&!end;at(x,960,win?1.07:1,()=>clockface(0,0,122,shown[i](u),dead?'#8a8296':cl[i],t));badge(lt[i],x-112,850,36,INK);text(nm[i],x,1146,42,INK);if(!end&&t>a-.1)at(x,1218,1+.25*fl,()=>{rr(-70,-44,140,88,44,win?TEAL:INK);text('×'+n,0,20,58,'#fff')})});
   if(t>S('a')&&t<S('why'))burst(t,S('a'),885,960,24,[HOT,GOLD,'#fff']);
   pinky(t,240,1720,.78,[S('why')]);tock(t,790,1610,.9,[S('a')]);timer(t,E('q')+.05,S('go')-.05,520,1400,58,HOT,'#fff');if(t>S('end')+.3)pill(t,S('end')+.3);finish(t)}});
 function cloud(s,x,y){F(40);const w=g.measureText(s).width+44;rr(x-w/2,y-40,w,56,28,INK);text(s,x,y+2,40,'#fff')}
 VIDEOS['cra-07-clocks'].hits=hits.map(h=>h.length);
}
window.answers=()=>Object.fromEntries(Object.entries(VIDEOS).filter(([k,v])=>v.answers||v.hits).map(([k,v])=>[k,v.answers||v.hits]));
}
