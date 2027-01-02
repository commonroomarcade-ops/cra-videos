"""score.py : writes and plays the music for one film, adds the sounds of the place, and mixes them under the voices.
The tune is our own ("the house tune"). It is played by a real sampled orchestra (FluidR3, MIT licence), so nothing here belongs to anybody else."""
import json,subprocess,random,os,wave,numpy as np,mido
T=json.load(open("build/timing.json")); SR=48000; DUR=T["secs"]; N=int(DUR*SR); M=T.get("music",{}); rr=random.Random(int("".join(c for c in T["ep"] if c.isdigit()) or 1)); rng=np.random.default_rng(3); SH=T["shots"]
BPM=M.get("bpm",68); B=60/BPM; KEY=62+((M.get("key",0)+5)%12-5); TURN=SH[min(M.get("turn",len(SH)//2),len(SH)-1)]["start"]; END=next((s["start"] for s in SH if s.get("end")),DUR-4) if any(s.get("end") is True for s in SH) else DUR-4
LEAD={"piano":0,"musicbox":10,"celesta":8,"guitar":24,"cello":42,"flute":73,"clarinet":71,"vibes":11,"harp":46,"violin":40}[M.get("lead","piano")]
SC=(0,2,4,5,7,9,11)
def deg(d,o=0): d-=1; return KEY+12*(o+d//7)+SC[d%7]
# the house tune: (bar chord as scale degrees, melody as (degree, beats))
TUNE=[((1,3,5),[(3,2),(5,1),(6,1)]),((5,7,9),[(5,3),(2,1)]),((6,8,10),[(3,2),(6,1),(8,1)]),((4,6,8),[(8,1),(6,3)]),((3,5,8),[(5,2),(3,2)]),((4,6,8),[(4,1),(6,1),(8,2)]),((2,4,6),[(9,1.5),(8,.5),(6,2)]),((5,7,9),[(7,1),(5,3)]),
      ((6,8,10),[(10,2),(9,1),(8,1)]),((4,6,8),[(8,1),(6,1),(5,2)]),((1,3,5),[(5,1.5),(6,.5),(5,1),(3,1)]),((5,7,9),[(2,3),(5,1)]),((4,6,8),[(6,2),(8,2)]),((5,7,9),[(7,1),(9,1),(7,2)]),((1,3,5),[(8,4)])]
ev=[[] for _ in range(4)]      # lead, left hand, strings, low strings
def note(ch,t,d,p,v):
    t=max(0,t+rr.gauss(0,.008)); ev[ch]+=[(t,1,p,max(8,min(118,int(v+rr.gauss(0,3))))),(t+d,0,p,0)]
# count back so that the last chord lands just as the last shot settles
last=max(END+.9,DUR-3.4); bars=max(6,int(last/(4*B))); start=last-bars*4*B; seq=[TUNE[(i+rr.choice((0,0)) )%14] for i in range(bars)]; seq[-1]=TUNE[13]
if bars>=3: seq[-2]=TUNE[12]
for i,(ch,mel) in enumerate(seq+[TUNE[14]]):
    t=start+i*4*B; grown=t>=TURN-.5*B; final=i==bars; soft=46 if not grown else 62
    if t<-.01 and t+4*B<.3: continue
    if not final:
        pat=[(0,ch[0],-1),(1,ch[1],-1),(2,ch[2],-1),(3,ch[1],0)] if not grown else [(0,ch[0],-1),(.5,ch[2],-1),(1,ch[0],0),(1.5,ch[1],0),(2,ch[2],0),(2.5,ch[1],0),(3,ch[0],0),(3.5,ch[2],-1)]
        for b,d,o in pat:
            if t+b*B>=0: note(1,t+b*B,B*(4-b)*.9,deg(d,o),soft-10+(6 if b==0 else 0))
    else:
        for k,(d,o) in enumerate(((1,-2),(5,-1),(1,0),(3,0))): note(1,t+k*.09,5,deg(d,o),50)
    b=0
    for k,(d,l) in enumerate(mel):      # before the turn only the start of each phrase is heard, as if remembered
        tt=t+b*B; b+=l
        if tt<0 or (not grown and (i%2 or k>1) and not final): continue
        note(0,tt,l*B*.97,deg(d,0 if LEAD not in(10,8,11) else 1),soft+10 if not final else 56)
    if grown or final:
        for d in ch: note(2,t+.02,4*B*1.02 if not final else 5,deg(d,0),44 if not final else 38)
        note(3,t+.02,4*B if not final else 5,deg(ch[0],-2),46)
mid=mido.MidiFile(ticks_per_beat=480)
for ch,(E,prog,pan) in enumerate(zip(ev,(LEAD,0 if LEAD!=24 else 24,48,42),(58,70,64,52))):
    tr=mido.MidiTrack(); mid.tracks.append(tr); tr+= [mido.MetaMessage("set_tempo",tempo=500000),mido.Message("program_change",channel=ch,program=prog),mido.Message("control_change",channel=ch,control=10,value=pan),mido.Message("control_change",channel=ch,control=91,value=72),mido.Message("control_change",channel=ch,control=73,value=92 if ch>1 else 64)]; now=0
    for t,on,p,v in sorted(E,key=lambda e:(e[0],e[1])): k=int(t*960); tr.append(mido.Message("note_on",channel=ch,note=p,velocity=v,time=max(0,k-now))); now=max(now,k)
mid.save("build/tune.mid")
SF=next(p for p in ("/usr/share/sounds/sf2/FluidR3_GM.sf2","/usr/share/soundfonts/FluidR3_GM.sf2") if os.path.exists(p))
subprocess.run(["fluidsynth","-ni","-g","0.7","-R","1","-C","0","-r",str(SR),"-F","build/tune.wav",SF,"build/tune.mid"],check=True,capture_output=True)
def load(f,ch=2,af=None): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,*(["-af",af] if af else []),"-f","f32le","-ac",str(ch),"-ar",str(SR),"-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch)
def fit(x): return np.vstack([x,np.zeros((max(0,N-len(x)),x.shape[1]),np.float32)])[:N].astype(np.float64)
music=fit(load("build/tune.wav")); music*=.075/max(1e-4,np.sqrt((music[music[:,0]**2>1e-7]**2).mean()))
V="build/voice.wav"; dry=fit(load(V,1,"highpass=f=75,lowpass=f=11500,equalizer=f=220:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=8:release=120:makeup=1.6"))[:,0]
def verb(x,secs,wet,seed):      # the sound of a small wooden room
    g=np.random.default_rng(seed); n=int(secs*SR); ir=g.standard_normal(n)*np.exp(-6.5*np.arange(n)/n); ir[:int(.006*SR)]=0; ir=np.convolve(ir,np.ones(9)/9,"same"); ir/=np.sqrt((ir**2).sum()); L=1<<int(np.ceil(np.log2(len(x)+n))); return np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)[:len(x)]*wet
voice=np.stack([dry+verb(dry,.45,.11,1),dry+verb(dry,.45,.11,2)],1)
# ---- the place
fx=np.zeros((N,2)); tt=np.arange(N)/SR
def noise(lo,hi,seed):
    X=np.fft.rfft(np.random.default_rng(seed).standard_normal(N)); f=np.fft.rfftfreq(N,1/SR); X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); x=np.fft.irfft(X,N); return x/np.sqrt((x**2).mean())
def add(t,x,g,pan=0):
    i=int(t*SR); 
    if i<0 or i>=N: return
    x=x[:N-i]; fx[i:i+len(x),0]+=x*g*(1-max(0,pan)); fx[i:i+len(x),1]+=x*g*(1+min(0,pan))
def knock(f=180,d=.12,b=.5):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)+b*rng.standard_normal(n)*np.exp(-t*220))*np.exp(-t*38)
def ting(f,d=1.2):
    n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.41*t)*np.exp(-t*5)+.2*np.sin(2*np.pi*f*4.3*t)*np.exp(-t*9))*np.exp(-t*4)
def span(sc):      # when each scene is on screen, with soft edges
    m=np.zeros(N)
    for s in SH:
        if s.get("scene",0)==sc: m[int(s["start"]*SR):int(s["end"]*SR)]=1
    return np.convolve(m,np.ones(12001)/12001,"same") if 0 else np.interp(np.arange(N),np.arange(0,N,480),np.convolve(np.pad(m[::480],12,"edge"),np.ones(25)/25,"valid")[:len(m[::480])])
for i,sc in enumerate(T["scenes"]):
    on=span(i); w=sc.get("weather","clear"); out=sc["set"] in("gate","hill","street","pier","station")
    if w=="rain":
        for c in (0,1): fx[:,c]+=noise(500,6500,10+c)*on*(.016 if not out else .03); fx[:,c]+=noise(80,400,14+c)*on*.008
    if w=="snow" or M.get("amb")=="wind":
        for c in (0,1): fx[:,c]+=noise(180,520,20+c)*on*(.5+.5*np.sin(tt*.9+c))*(.016 if out else .005)
    if not out:
        for c in (0,1): fx[:,c]+=noise(60,300,24+c)*on*.003
    if sc["set"]=="stove":
        g=np.random.default_rng(5); t=0
        while t<DUR: t+=g.exponential(.16); k=int(min(t,DUR-.01)*SR); a=on[min(k,N-1)]; n=int(g.uniform(.004,.03)*SR); add(t,g.standard_normal(n)*np.exp(-np.arange(n)/n*5),a*g.uniform(.01,.07),g.uniform(-.5,.5))
        fx+=np.stack([noise(40,180,30),noise(40,180,31)],1)*on[:,None]*.008
    if "tock" in sc["cast"]:
        for s in SH:
            if s.get("scene",0)==i:
                t=np.ceil(s["start"]*2)/2
                moving=any(a[0]=="tock" and a[1]=="clock" for a in s.get("acts",[])) or i>0
                while moving and t<s["end"]: add(t,knock(1900 if int(t*2)%2 else 1500,.03,.9),.035,.2); t+=.5
for s in SH:
    for a in s.get("acts",[]):
        t=s["start"]+a[2]; d=a[4] if len(a)>4 else 1
        if a[1]=="walk":
            k=max(2,round(d*2.6)); [add(t+d*(j+1)/k,knock(rr.uniform(150,190)),.11,-.2) for j in range(k)]
        elif a[1]=="jump": add(t,knock(240),.06); add(t+d,knock(120,.2,.2),.14)
        elif a[1]=="hop": [add(t+j,knock(200),.08) for j in (.3,.6)]
        elif a[1]=="swirl": [add(t+rr.uniform(0,2.2),ting(rr.choice((2093,2349,2637,3136,3520)),.9),.012,rr.uniform(-.6,.6)) for _ in range(16)]
        elif a[1]=="puff": n=int(1.6*SR); x=noise(1800,7000,40)[:n]*np.sin(np.linspace(0,np.pi,n))**2; add(t,x,.03,.4)
        elif a[1]=="tear": add(t+1.9,ting(1760,1.4),.02)
        elif a[1]=="clock" and d and len(a)>4: add(t+d,ting(1568,2.2),.045,.2); add(t+d,ting(2093,2.2),.03,.2)
q_=np.pad((np.abs(dry)>.02).astype(float),(0,-N%480)).reshape(-1,480).max(1); lv=np.interp(np.arange(N),np.arange(len(q_))*480,np.convolve(np.pad(q_,12,"edge"),np.ones(25)/25,"valid")); duck=(1-.5*np.clip(lv*1.6,0,1))[:,None]
fade=np.minimum(1,np.minimum(tt/.25+.35,(DUR-tt)/.9))[:,None]; rise=np.interp(tt,[0,TURN-1,TURN+2,DUR],[.8,.8,1.25,1.1])[:,None]
out=voice*1.0+music*duck*rise*fade+fx*fade*(.6+.4*duck); out=np.tanh(out*1.05)
with wave.open("build/mix.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32000).astype("<i2").tobytes())
rms=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); vm=np.abs(dry)>.02; print("MIX voice",round(rms(dry[vm]),1),"music under it",round(rms((music*duck*rise)[vm]),1),"music alone",round(rms((music*duck*rise)[~vm]),1),"bars",bars)
