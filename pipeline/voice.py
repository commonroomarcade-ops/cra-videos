import json,sys,soundfile as sf,numpy as np
from kokoro_onnx import Kokoro
ep=json.load(open(sys.argv[1])); FPS=24
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); t=0.0; beats=[]
for b in ep["beats"]:
    a,sr=k.create(b["say"],voice=ep["voice"],speed=ep["speed"],lang="en-gb" if ep["voice"][0]=="b" else "en-us")
    on=np.flatnonzero(np.abs(a)>.01); a=a[max(0,on[0]-int(.03*sr)):on[-1]+int(.12*sr)].copy()
    n=int(.02*sr); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
    sf.write(f"build/{b['id']}.wav",a,sr)
    say=len(a)/sr; dur=say+b["pad"]
    beats.append({**b,"start":round(t,3),"end":round(t+dur,3),"say_len":round(say,3)}); t+=dur
json.dump({**ep,"beats":beats,"fps":FPS,"frames":int(t*FPS)+1},open("build/timing.json","w"))
