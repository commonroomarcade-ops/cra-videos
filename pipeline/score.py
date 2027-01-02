"""score.py : writes and plays the music for one film, adds the small sounds, and mixes them under the voices.
Warm and playful: plucked guitar, soft bass, brushes, and a little bell tune everybody can hum ("the lamp tune"). It is our own tune, played on sampled real instruments (FluidR3, MIT licence), so nothing here belongs to anybody else."""
import json,subprocess,random,os,wave,numpy as np,mido
T=json.load(open("build/timing.json")); SR=48000; DUR=T["secs"]; N=int(DUR*SR); M=T.get("music",{}); SEED=int("".join(c for c in T["ep"] if c.isdigit()) or 1); rr=random.Random(SEED); SH=T["shots"]; rng=np.random.default_rng(3)
CNT=next((s for s in SH if s.get("count")),None); REV=next((s["start"]+.12 for s in SH if s.get("reveal")),DUR*.5); END=next((s["start"] for s in SH if s.get("end") is True),DUR-4); BULB=next((s["start"]+a[2] for s in SH for a in s.get("acts",[]) if a[1]=="bulb"),None)
# the beat is nudged a little so that the answer lands exactly on the first beat of a bar
want=M.get("bpm",98); bars=max(1,round(REV/(240/want))); B=REV/(4*bars); B=B if 240/118<=4*B<=240/80 else 60/want; T0=REV-round(REV/(4*B))*4*B
KEY=60+((M.get("key",0)+5)%12-5); LEAD={"glock":9,"marimba":12,"musicbox":10,"celesta":8,"flute":73,"clarinet":71,"vibes":11,"kalimba":108,"piano":0,"whistle":78,"guitar":24}[M.get("lead","glock")]
SC=(0,2,4,5,7,9,11)
def deg(d,o=0): d-=1; return KEY+12*(o+d//7)+SC[d%7]
# (chord as scale degrees, bass degree, tune as (degree, beats)); 0 is a rest
VERSE=[[((1,3,5,9),1,[(5,1),(3,.5),(5,.5),(6,1),(5,1)]),((4,6,8,10),4,[(8,1),(6,.5),(8,.5),(6,2)]),((6,8,10,12),6,[(10,1),(8,.5),(6,.5),(8,1),(5,1)]),((5,7,9,11),5,[(6,1),(5,.5),(3,.5),(2,2)])],
       [((1,3,5,9),1,[(3,.5),(5,.5),(8,1),(0,.5),(6,.5),(5,1)]),((6,8,10,12),6,[(6,.5),(8,.5),(10,1),(8,2)]),((4,6,8,10),4,[(8,.5),(6,.5),(4,1),(6,1),(8,1)]),((5,7,9,11),5,[(9,1),(7,.5),(5,.5),(5,2)])]][SEED%2]
CHORUS=[((4,6,8,10),4,[(8,1),(10,.5),(8,.5),(6,1),(8,1)]),((5,7,9,11),7,[(9,1),(7,.5),(9,.5),(5,2)]),((1,3,5,8),3,[(10,1),(9,.5),(8,.5),(5,1),(8,1)]),((6,8,10,12),6,[(8,.5),(6,.5),(8,1),(10,2)]),
        ((4,6,8,10),4,[(8,1),(6,1),(8,.5),(9,.5),(10,1)]),((1,3,5,8),3,[(8,1),(5,1),(3,1),(5,1)]),((2,4,6,8),2,[(6,1),(8,.5),(6,.5),(4,1),(6,1)]),((5,7,9,11),5,[(5,1),(7,1),(9,2)])]
ev={k:[] for k in("lead","gtr","bass","pad","bell","drum")}
def note(k,t,d,p,v,loose=.006):
    t=max(0,t+rr.gauss(0,loose)); ev[k]+=[(t,1,p,max(8,min(120,int(v+rr.gauss(0,3))))),(t+d,0,p,0)]
sw=lambda b: b+(.09 if abs(b%1-.5)<.01 else 0)      # a gentle lilt
c0,c1=(CNT["start"],CNT["end"]) if CNT else (1e9,1e9); last=END+.15; n_end=round((max(last+2.0,DUR-2.6)-T0)/(4*B)); i0=-1 if T0>.05 else 0; rv=round((REV-T0)/(4*B))
for i in range(i0,n_end):
    t=T0+i*4*B; think=c0-B<t+.1<c1-B; up=i>=rv; ch,ba,mel=(CHORUS[(i-rv)%8] if up else VERSE[(i-i0)%4])
    if i==n_end-1: ch,ba,mel=((5,7,9,11),5,[(7,1),(9,1),(7,2)])
    v=(50 if think else 58 if not up else 66)
    for b,d,o in ((0,0,-1),(.5,2,-1),(1,1,0),(1.5,2,-1),(2,0,0),(2.5,2,-1),(3,1,0),(3.5,2,-1)):
        if think and b%1: continue
        if t+b*B>=0: note("gtr",t+sw(b)*B,B*1.3,deg(ch[d],o),v-6+(7 if b in(0,2) else 0))
    for b,l in ((0,1.6),(2,.9),(3,.8)) if up else ((0,1.7),(2,1.6)):
        if t+b*B>=0 and not(think and b): note("bass",t+b*B,l*B,deg(ba if b!=3 else ba+4,-2),70 if up else 62)
    for q in ch[:3]:
        if up and t>=0: note("pad",t,4*B,deg(q,0),40)
    for b in np.arange(0,4,.5):
        if t+b*B<0 or think: continue
        note("drum",t+sw(b)*B,.1,82,(44 if b%1 else 30)+(8 if up else 0),.003)
        if up and b in(1,3): note("drum",t+b*B,.1,39 if False else 37,30,.003)
        if b in(0,2) and (up or b==0): note("drum",t+b*B,.1,36,52 if up else 42,.003)
    b=0
    for d,l in mel:
        tt=t+sw(b)*B; b+=l
        if d==0 or tt<0 or think: continue
        note("lead",tt,l*B*.95,deg(d,1 if LEAD in(9,10,8,11,12,108,0,24) else 0),(64 if up else 56)+(4 if b==l else 0))
        if up and LEAD not in(9,): note("bell",tt,l*B,deg(d,2),30)
t=T0+n_end*4*B
for k,(d,o) in enumerate(((1,-1),(5,-1),(1,0),(3,0),(5,0),(9,0))): note("gtr",t+k*.05,3,deg(d,o),58)
note("bass",t,3,deg(1,-2),66); note("lead",t,2.5,deg(8,1),64); [note("pad",t,3,deg(q,0),38) for q in(1,3,5)]
for k,d in enumerate((1,3,5,8,10)): note("bell",REV+k*.07,1.2,deg(d,2),58,.001)      # the answer sparkles
if BULB: [note("bell",BULB+k*.11,1.8,deg(d,2),56,.001) for k,d in enumerate((5,8,10))]
mid=mido.MidiFile(ticks_per_beat=480)
for ch,(k,prog,pan,rev) in enumerate((("lead",LEAD,70,50),("gtr",24,50,38),("bass",32,64,18),("pad",49,64,60),("bell",9,78,66),("drum",0,64,24))):
    ch=9 if k=="drum" else ch; tr=mido.MidiTrack(); mid.tracks.append(tr); tr+=[mido.MetaMessage("set_tempo",tempo=500000)]+([mido.Message("program_change",channel=ch,program=prog)] if k!="drum" else [])+[mido.Message("control_change",channel=ch,control=10,value=pan),mido.Message("control_change",channel=ch,control=91,value=rev)]; now=0
    for t,on,p,v in sorted(ev[k],key=lambda e:(e[0],e[1])): q=int(t*960); tr.append(mido.Message("note_on",channel=ch,note=max(0,min(127,p)),velocity=v,time=max(0,q-now))); now=max(now,q)
mid.save("build/tune.mid")
SF=next(p for p in ("/usr/share/sounds/sf2/FluidR3_GM.sf2","/usr/share/soundfonts/FluidR3_GM.sf2") if os.path.exists(p))
subprocess.run(["fluidsynth","-ni","-g","0.6","-R","1","-C","0","-r",str(SR),"-F","build/tune.wav",SF,"build/tune.mid"],check=True,capture_output=True)
def load(f,ch=2,af=None): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,*(["-af",af] if af else []),"-f","f32le","-ac",str(ch),"-ar",str(SR),"-"],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch)
def fit(x): return np.vstack([x,np.zeros((max(0,N-len(x)),x.shape[1]),np.float32)])[:N].astype(np.float64)
music=fit(load("build/tune.wav",2,"lowpass=f=9500")); music*=.082/max(1e-4,np.sqrt((music[music[:,0]**2>1e-7]**2).mean()))
V="build/voice.wav"; dry=fit(load(V,1,"highpass=f=75,equalizer=f=240:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=8:release=120:makeup=1.7"))[:,0]
def verb(x,secs,wet,seed):
    g=np.random.default_rng(seed); n=int(secs*SR); ir=g.standard_normal(n)*np.exp(-6.5*np.arange(n)/n); ir[:int(.006*SR)]=0; ir=np.convolve(ir,np.ones(9)/9,"same"); ir/=np.sqrt((ir**2).sum()); L=1<<int(np.ceil(np.log2(len(x)+n))); return np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)[:len(x)]*wet
voice=np.stack([dry+verb(dry,.3,.06,1),dry+verb(dry,.3,.06,2)],1)
fx=np.zeros((N,2)); tt=np.arange(N)/SR
def add(t,x,g,pan=0):
    i=int(t*SR)
    if i<0 or i>=N: return
    x=x[:N-i]; fx[i:i+len(x),0]+=x*g*(1-max(0,pan)); fx[i:i+len(x),1]+=x*g*(1+min(0,pan))
def knock(f=180,d=.12,b=.3): n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)+b*rng.standard_normal(n)*np.exp(-t*260))*np.exp(-t*40)
def pop(f=420): n=int(.09*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*38)
def ting(f,d=1.2): n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*2.41*t)*np.exp(-t*6))*np.exp(-t*4)
if CNT:
    for q in range(CNT["count"]): a=CNT["end"]-CNT["count"]+q; add(a,knock(880 if q%2==0 else 700,.06,.1),.13); add(a+.5,knock(590,.05,.1),.06)
for s in SH:
    for a in s.get("acts",[]):
        t=s["start"]+a[2]; d=a[4] if len(a)>4 else 1
        if a[1]=="walk": k=max(2,round(d*2.6)); [add(t+d*(j+1)/k,knock(rr.uniform(170,210)),.07,-.2) for j in range(k)]
        elif a[1] in("jump","hop"): add(t,pop(330),.07); add(t+(.3 if a[1]=="hop" else d),knock(190),.07)
        elif a[1]=="swirl": [add(t+rr.uniform(0,2),ting(rr.choice((2093,2349,2637,3136)),.8),.01,rr.uniform(-.6,.6)) for _ in range(14)]
if T.get("puzzle",{}).get("kind")=="tiles": [add(REV+k*.05+.5,knock(520+40*k,.07,.4),.1,-.3+.15*k) for k in range(len(T["puzzle"]["show"]))]
q_=np.pad((np.abs(dry)>.02).astype(float),(0,-N%480)).reshape(-1,480).max(1); lv=np.interp(np.arange(N),np.arange(len(q_))*480,np.convolve(np.pad(q_,16,"edge"),np.ones(33)/33,"valid")); duck=(1-.56*np.clip(lv*1.6,0,1))[:,None]
fade=np.minimum(1,np.minimum(tt/.04,(DUR-tt)/.7))[:,None]
out=voice+music*duck*fade+fx*fade; out=np.tanh(out*1.05)
with wave.open("build/mix.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out,-1,1)*32000).astype("<i2").tobytes())
rms=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9); vm=np.abs(dry)>.02; print("MIX voice",round(rms(dry[vm]),1),"music under it",round(rms((music*duck)[vm]),1),"music alone",round(rms((music*duck)[~vm]),1),"bpm",round(60/B),"answer on bar",rv,"ending bar",n_end)
