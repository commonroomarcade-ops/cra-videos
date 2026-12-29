"""Daily renderer. Cron renders the next QUEUE episodes; quality steps down only when a video costs more than its share of the budget."""
import json,os,pathlib,subprocess,time
import modal
MONTHLY_BUDGET=float(os.environ.get("CRA_BUDGET","30")); PER_DAY=1; SHARE=MONTHLY_BUDGET*.9/(31*PER_DAY)
RATE=(.80+4*.0472+8*.008)/3600   # L4 + 4 cores + 8 GiB, dollars per second
KOKORO="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
FONT="https://raw.githubusercontent.com/google/fonts/main/ofl/atkinsonhyperlegible/AtkinsonHyperlegible-Bold.ttf"
image=(modal.Image.debian_slim(python_version="3.11")
 .apt_install("curl","ffmpeg","libxi6","libxxf86vm1","libxfixes3","libxrender1","libgl1","libsm6","libxkbcommon0")
 .pip_install("bpy==4.2.0","kokoro-onnx","soundfile")
 .run_commands(f"mkdir /m && cd /m && curl -fLO {KOKORO}/kokoro-v1.0.onnx && curl -fLO {KOKORO}/voices-v1.0.bin && curl -fL -o font.ttf {FONT}")
 .add_local_dir("pipeline","/app/pipeline").add_local_dir("assets","/app/assets").add_local_dir("episodes","/app/episodes"))
app=modal.App("cra-videos",image=image); vol=modal.Volume.from_name("cra-out",create_if_missing=True)
@app.function(gpu="L4",cpu=4,memory=8192,timeout=7200,volumes={"/out":vol},max_containers=1)
def make(name):
    t0=time.time(); w=pathlib.Path("/work"); subprocess.run(f"rm -rf {w} && cp -r /app {w} && mkdir -p {w}/build && cp /m/font.ttf {w}/build/ && ln -s /m/*.onnx /m/*.bin {w}/",shell=True,check=True)
    vol.reload(); sp=pathlib.Path("/out/state.json"); st=json.loads(sp.read_text()) if sp.exists() else {"quality":0,"log":[]}
    env={**os.environ,"GPU":"1","QUALITY":str(st["quality"])}
    for c in (["pipeline/voice.py",f"episodes/{name}.json"],["pipeline/scene.py","--","build/timing.json","0","1"],["pipeline/assemble.py"]):
        subprocess.run(["python",*c],cwd=w,env=env,check=True)
    subprocess.run(["cp",f"{w}/build/reel.mp4",f"/out/{name}.mp4"],check=True)
    cost=(time.time()-t0)*RATE; st["log"].append({"ep":name,"q":st["quality"],"cost":round(cost,3)})
    if cost>SHARE: st["quality"]=min(5,st["quality"]+1)
    elif cost<SHARE*.5: st["quality"]=max(0,st["quality"]-1)
    sp.write_text(json.dumps(st)); vol.commit(); return st["log"][-1]
@app.function(schedule=modal.Cron("0 2 * * *"),volumes={"/out":vol},timeout=21600)
def daily():
    todo=[p.stem for p in sorted(pathlib.Path("/app/episodes").glob("*.json")) if int(p.stem)>=3 and not pathlib.Path(f"/out/{p.stem}.mp4").exists()][:PER_DAY]
    for n in todo: print(make.remote(n))

def _bench():
    print("bench start",flush=True)
    w="/work"; subprocess.run(f"rm -rf {w} && cp -r /app {w} && mkdir -p {w}/build && ln -s /m/*.onnx /m/*.bin {w}/",shell=True,check=True)
    subprocess.run(["python","pipeline/voice.py","episodes/003.json"],cwd=w,check=True)
    t0=time.time(); subprocess.run(["python","pipeline/scene.py","--","build/timing.json","0","160"],cwd=w,env={**os.environ,"GPU":"1","QUALITY":"0"},check=True)
    m=sorted(p.stat().st_mtime for p in pathlib.Path(w,"build/frames").glob("*.jpg")); n=json.load(open(f"{w}/build/timing.json"))["frames"]
    return {"frames_in_video":n,"setup_and_first":round(m[0]-t0,1),"sec_per_frame":round((m[-1]-m[0])/(len(m)-1),2)}
@app.function(gpu="T4",cpu=4,memory=8192,timeout=1200)
def bench_t4(): return _bench()
@app.function(gpu="A10",cpu=4,memory=8192,timeout=1200)
def bench_a10(): return _bench()
@app.function(gpu="L40S",cpu=4,memory=8192,timeout=1200)
def bench_l40s(): return _bench()
@app.local_entrypoint()
def bench():
    calls=[(f.spawn(),n,p) for f,n,p in ((bench_t4,"T4",.59),(bench_a10,"A10",1.10),(bench_l40s,"L40S",1.95))]
    end=time.time()+1000
    for c,name,price in calls:
        try:
            r=c.get(timeout=max(5,end-time.time())); print("BENCH",name,r,"est $/video",round((r["setup_and_first"]+r["sec_per_frame"]*r["frames_in_video"])*(price+.253)/3600,2),flush=True)
        except Exception as e: print("BENCH",name,"FAILED",repr(e)[:500],flush=True); c.cancel()
