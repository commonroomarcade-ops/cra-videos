"""speak.py EPISODE.json : voices every line and works out the timing of every shot."""
import json,sys,os,numpy as np
DRAFT=os.environ.get("DRAFT")
# always the same voice for each character: Kokoro voice, speed, pitch
CAST={"pinky":("af_heart",.93,1.0),"crumbs":("bm_george",.96,.96),"admiral":("bm_fable",.95,1.03),"tock":("am_puck",.9,1.04),"prickle":("bf_isabella",.95,1.0),
 "steam":("bf_emma",.9,.97),"frost":("am_michael",.9,.97),"king":("bm_lewis",.85,.92),"mitten":("bf_lily",.95,1.05),"pip":("af_nicole",.95,1.06)}
FPS=12; SR=24000
if not DRAFT:
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
def speak(text,who):
    if DRAFT: d=len(text.split())/2.6+.2; n=int(d*SR); return (np.sin(np.arange(n)/SR*18)*np.sin(np.arange(n)*.9)*.3).astype(np.float32)
    v,speed,pitch=CAST[who]; a,sr=k.create(text,voice=v,speed=speed/pitch,lang="en-gb" if v[0]=="b" else "en-us")
    if pitch!=1: a=np.interp(np.arange(0,len(a)-1,pitch),np.arange(len(a)),a).astype(np.float32)
    on=np.flatnonzero(np.abs(a)>.01); a=a[max(0,on[0]-int(.03*sr)):on[-1]+int(.16*sr)].copy()
    a*=.3/max(.05,np.sqrt(np.mean(a[np.abs(a)>.01]**2))*2.2); n=int(.02*sr); a[:n]*=np.linspace(0,1,n); a[-3*n:]*=np.linspace(1,0,3*n); return np.clip(a,-1,1)
if __name__=="__main__":
    ep=json.load(open(sys.argv[1])); os.makedirs("build",exist_ok=True); t=0.; out=[]; voice=[]
    for s in ep["shots"]:
        at=t+s.get("pre",.2); L=[]
        for i,l in enumerate(s["lines"]):
            at+=l[2] if len(l)>2 else (.2 if i else 0); a=speak(l[1],l[0]); h=SR//FPS; e=np.array([np.sqrt(np.mean(a[q:q+h]**2)) for q in range(0,max(1,len(a)-h),h)]); e=np.clip(e/max(1e-4,np.percentile(e,92)),0,1)
            L.append({"who":l[0],"text":l[1],"start":round(at,3),"end":round(at+len(a)/SR,3),"env":[round(float(x),2) for x in e]}); voice.append((at,a)); at+=len(a)/SR
        end=max(at+s.get("post",.3),t+s.get("min",0)); end=round(end*FPS)/FPS; out.append({**s,"lines":L,"start":round(t,4),"end":round(end,4)}); t=end
    buf=np.zeros(int(t*SR)+SR,np.float32)
    for at,a in voice: i=int(at*SR); buf[i:i+len(a)]+=a
    if not DRAFT: sf.write("build/voice.wav",buf[:int(t*SR)],SR)
    json.dump({**ep,"ep":os.path.basename(sys.argv[1])[:-5],"shots":out,"fps":FPS,"secs":t,"frames":round(t*FPS)},open("build/timing.json","w")); print("LENGTH",round(t,1),"s",round(t*FPS),"pictures")
