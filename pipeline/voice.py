import json,sys,soundfile as sf
from kokoro_onnx import Kokoro
ep=json.load(open(sys.argv[1])); FPS=24
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); t=0.0; beats=[]
for b in ep["beats"]:
    a,sr=k.create(b["say"],voice=ep["voice"],speed=1.08,lang="en-gb")
    sf.write(f"build/{b['id']}.wav",a,sr)
    dur=len(a)/sr+b["pad"]
    beats.append({**b,"start":round(t,3),"end":round(t+dur,3)}); t+=dur
json.dump({**ep,"beats":beats,"fps":FPS,"frames":int(t*FPS)+1},open("build/timing.json","w"))
