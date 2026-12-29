import json,re,subprocess,numpy as np,wave,textwrap
T=json.load(open("build/timing.json")); SR=48000; FPS=T["fps"]; DUR=T["frames"]/FPS; L=int(DUR*SR)
B={b["id"]:b for b in T["beats"]}; rng=np.random.default_rng(1)
# music and effects are synthesised here, so no third-party licence is involved
music=np.zeros(L); fx=np.zeros(L); voice=np.zeros(L)
def add(buf,t,x,g):
    i=max(0,int(t*SR)); x=x[:max(0,L-i)]; buf[i:i+len(x)]+=x*g
def env(d,a,decay):
    t=np.arange(int(d*SR))/SR; return t,np.minimum(1,t/a)*np.exp(-decay*t)*np.minimum(1,(d-t)/.02)
def tone(f,d,decay=6,a=.005):
    t,e=env(d,a,decay); return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)+.08*np.sin(6*np.pi*f*t))*e
def noise(d,decay):
    t,e=env(d,.002,decay); x=rng.standard_normal(len(t)); return np.diff(x,prepend=0)*e
def kick():
    t,e=env(.25,.002,16); return np.sin(2*np.pi*(48*t+50*(1-np.exp(-t*30))/30))*e
beat=60/104; chords=[(220,261.6,329.6),(174.6,220,261.6),(261.6,329.6,392),(196,246.9,293.7)]
for i in range(int(DUR/beat)+1):
    t=i*beat; ch=chords[(i//4)%4]
    if i%4==0:
        for f in ch: add(music,t,tone(f,beat*4,.35,.35),.035)
    if i%2==0: add(music,t,kick(),.22); add(music,t,tone(ch[0]/2,beat*1.6,3),.1)
    else: add(music,t,noise(.12,35),.03)
    for k in (0,.5): add(music,t+k*beat,tone(ch[(i*2+int(k*2))%3]*2,.35,11),.045)
def whoosh(t):
    n=int(.5*SR); x=np.convolve(rng.standard_normal(n),np.ones(24)/24,"same")*np.sin(np.linspace(0,np.pi,n))**3; add(fx,t-.25,x,.35)
def clack(t,g=.6): add(fx,t,tone(150,.18,26),g); add(fx,t,noise(.06,70),g*.3)
for b in T["beats"][1:]: whoosh(b["start"])
add(fx,0,kick(),.9); add(fx,0,tone(55,.9,3),.5)
p=B["puzzle"]; cs=p["end"]-5
for i in range(5): add(fx,cs+i,tone(988 if i==4 else 740,.1,25),.22); add(fx,cs+i+.5,tone(520,.06,40),.1)
r=B["reveal"]; rl=r["say_len"]; drop=r["start"]+rl*.18
clack(drop+10/FPS); clack(drop+16/FPS,.3)
for i,f in enumerate((523,659,784,1047)): add(fx,r["start"]+rl*(.45+.09*i),tone(f,.6,6),.28)
for i,f in enumerate((1047,1319,1568,2093)): add(fx,r["start"]+rl*.81+i*.07,tone(f,.8,4),.14)
g=B["gag"]; pop=g["start"]+(g["end"]-g["start"])*.72; clack(pop,.5); add(fx,pop+.05,tone(1568,1,4),.25)
for b in T["beats"]:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"build/{b['id']}.wav","-af","highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:makeup=2","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    add(voice,b["start"],np.frombuffer(raw,np.float32),1.0)
lvl=np.convolve((np.abs(voice)>.015).astype(float),np.ones(9600)/9600,"same")
duck=1-.55*np.clip(lvl*3,0,1)
out=voice+music*duck+fx*.8
out=np.tanh(out*.9)
with wave.open("build/mix.wav","wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32000).astype(np.int16).tobytes())
# captions: short phrases, timed to the voice
F="build/font.ttf"; filters=["scale=1080:1920:flags=lanczos","vignette=angle=PI/9"]; n=0
def wrap(text,w):
    sent=re.split(r"(?<=[.?!]) ",text)
    if len(sent)>1 and max(map(len,sent))<=w: return sent
    f=lambda i: textwrap.wrap(text,i,break_long_words=False); k=len(f(w))
    return next(l for l in map(f,range(6,w+1)) if len(l)==k and max(map(len,l))<=max(w,max(map(len,text.split()))))
def draw(text,t0,t1,size,y,color="white",box="0x912343@0.94"):
    global n
    fn=f"build/c{n}.txt"; n+=1; open(fn,"w").write(text)
    filters.append(f"drawtext=fontfile={F}:textfile={fn}:expansion=none:fontsize={size}:fontcolor={color}:box=1:boxcolor={box}:boxborderw=22:x=(w-tw)/2:y={y}:enable='between(t,{t0:.3f},{t1:.3f})'")
for b in T["beats"]:
    big=b["id"]=="hook"; lines=wrap(b["cap"],18 if big else 25)
    groups=[lines[i:i+2] for i in range(0,len(lines),2)]; tot=sum(len(" ".join(g)) for g in groups); t=b["start"]
    for g in groups:
        d=(b["end"]-b["start"])*len(" ".join(g))/tot
        for j,line in enumerate(g): draw(line,t,t+d,82 if big else 62,(150 if big else 125)+j*(128 if big else 104))
        t+=d
ru=B["rules"]
draw("YOU ARE PINK",ru["start"],p["start"],44,1275,"0x29252A","0xF2B8CF@0.95")
for i in range(5): draw(str(5-i),cs+i,cs+i+1,190,1560)
draw("Comment your column: 1 to 7",p["start"],p["end"],42,1275,"0x29252A","0xFAF7EF@0.95")
draw("Did you get it?",r["start"]+rl*.85,r["end"],48,1275,"0x29252A","0xFAF7EF@0.95")
subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i","build/frames/%05d.jpg","-i","build/mix.wav",
 "-vf",",".join(filters),"-c:v","libx264","-preset","slow","-crf","18","-pix_fmt","yuv420p","-af","loudnorm=I=-14:TP=-1.5","-ar","48000",
 "-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","build/reel.mp4"],check=True)
