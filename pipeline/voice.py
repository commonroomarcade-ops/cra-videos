import json,sys,soundfile as sf,numpy as np
from kokoro_onnx import Kokoro
# every character always has the same voice: name -> Kokoro voice, speed, pitch
CAST={"pinky":("af_heart",1.05,1.0),"crumbs":("bm_george",1.03,.94),"admiral":("bm_fable",1.05,1.07),"tock":("am_puck",1.1,1.07),
 "prickle":("bf_isabella",1.04,1.0),"steam":("bf_emma",.98,.97),"frost":("am_michael",.98,.93),"king":("bm_lewis",.9,.86)}
ep=json.load(open(sys.argv[1])); FPS=24
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); t=0.0; beats=[]
def speak(text,voice,speed,pitch=1.0):
    a,sr=k.create(text,voice=voice,speed=speed/pitch,lang="en-gb" if voice[0]=="b" else "en-us")
    if pitch!=1: a=np.interp(np.arange(0,len(a)-1,pitch),np.arange(len(a)),a).astype(np.float32)
    on=np.flatnonzero(np.abs(a)>.01); a=a[max(0,on[0]-int(.03*sr)):on[-1]+int(.12*sr)].copy()
    a*=.32/max(.05,np.sqrt(np.mean(a[np.abs(a)>.01]**2))*2.2)      # even out the voices
    n=int(.02*sr); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n); return np.clip(a,-1,1),sr
for b in ep["beats"]:
    if "lines" in b:
        parts=[]; lines=[]; at=0.0
        for i,l in enumerate(b["lines"]):
            a,sr=speak(l[1],*CAST[l[0]]); h=sr//FPS; e=np.array([np.sqrt(np.mean(a[q:q+h]**2)) for q in range(0,max(1,len(a)-h),h)]); e=np.clip(e/max(1e-4,np.percentile(e,92)),0,1); gap=np.zeros(int((l[3] if len(l)>3 else .16)*sr),np.float32) if i<len(b["lines"])-1 else np.zeros(0,np.float32)
            lines.append({"who":l[0],"text":l[1],"shot":l[2] if len(l)>2 else None,"start":round(t+at,3),"end":round(t+at+len(a)/sr,3),"env":[round(float(x),2) for x in e]})
            parts+=[a,gap]; at+=(len(a)+len(gap))/sr
        a=np.concatenate(parts); b={**b,"lines":lines,"say":" ".join(l["text"] for l in lines)}
    else: a,sr=speak(b["say"],ep["voice"],ep["speed"])
    sf.write(f"build/{b['id']}.wav",a,sr)
    say=len(a)/sr; dur=say+b["pad"]
    beats.append({**b,"start":round(t,3),"end":round(t+dur,3),"say_len":round(say,3)}); t+=dur
json.dump({**ep,"ep":sys.argv[1][-8:-5],"beats":beats,"fps":FPS,"frames":int(t*FPS)+1},open("build/timing.json","w"))
