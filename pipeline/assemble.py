import json,subprocess,numpy as np,wave,sys
T=json.load(open("build/timing.json")); SR=48000; FPS=T["fps"]
L=int(T["frames"]/FPS*SR)
# original music and effects, synthesised here, so no third-party licence is involved
mix=np.zeros(L); rng=np.random.default_rng(1)
def add(t,x,g):
    i=int(t*SR); x=x[:max(0,L-i)]; mix[i:i+len(x)]+=x*g
def tone(f,d,decay=8):
    t=np.arange(int(d*SR))/SR
    return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-decay*t)*np.minimum(1,t*200)
beat=60/112; chords=[(262,330,392),(220,262,330),(175,220,262),(196,247,294)]
for i in range(int(T["frames"]/FPS/beat)+1):
    ch=chords[(i//4)%4]
    add(i*beat,tone(ch[0]/2,.45),.12)
    add(i*beat+beat/2,tone(ch[i%3]*2,.3,12),.06)
    n=int(.05*SR); add(i*beat+beat/2,rng.standard_normal(n)*np.exp(-np.arange(n)/400),.02)
B={b["id"]:b for b in T["beats"]}
p=B["puzzle"]
for k in (3,2,1): add(p["end"]-k,tone(880,.12,20),.3)
r=B["reveal"]["start"]
add(r+.35,tone(110,.3,14),.6)
for i,f in enumerate((523,659,784,1047)): add(r+.8+i*.1,tone(f,.6,6),.2)
music=mix.copy(); mix[:]=0
duck=np.ones(L)
for b in T["beats"]:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"build/{b['id']}.wav","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    v=np.frombuffer(raw,np.float32); add(b["start"],v,1.0)
    duck[int(b["start"]*SR):int(b["start"]*SR)+len(v)]=.5
out=mix+music*np.convolve(duck,np.ones(2400)/2400,"same")
out=out/max(1,np.abs(out).max()/.95)
with wave.open("build/mix.wav","wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
filters=[]
for i,b in enumerate(T["beats"]):
    for j,line in enumerate(b["cap"].split("\n")):
        fn=f"build/cap{i}_{j}.txt"; open(fn,"w").write(line)
        filters.append(f"drawtext=fontfile=build/font.ttf:textfile={fn}:fontsize={78 if i==0 else 64}:fontcolor=white:box=1:boxcolor=0x912343@0.92:boxborderw=18:x=(w-tw)/2:y={260+j*112}:enable='between(t,{b['start']},{b['end']})'")
subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i","build/frames/%05d.jpg","-i","build/mix.wav",
 "-vf",",".join(filters),"-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-af","loudnorm=I=-14:TP=-1.5","-ar","48000",
 "-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","build/reel.mp4"],check=True)
