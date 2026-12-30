"""Daily renderer. Cron renders the next QUEUE episodes; quality steps down only when a video costs more than its share of the budget."""
import json,os,pathlib,subprocess,time
import modal
MONTHLY_BUDGET=float(os.environ.get("CRA_BUDGET","30")); PER_DAY=3; SHARE=MONTHLY_BUDGET*.9/(31*PER_DAY)
RATE=(1.95+4*.0472+8*.008)/3600   # L40S + 4 cores + 8 GiB, dollars per second
KOKORO="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
FONT="https://raw.githubusercontent.com/google/fonts/main/ofl/atkinsonhyperlegible/AtkinsonHyperlegible-Bold.ttf"
image=(modal.Image.debian_slim(python_version="3.11")
 .apt_install("curl","ffmpeg","libxi6","libxxf86vm1","libxfixes3","libxrender1","libgl1","libsm6","libxkbcommon0")
 .pip_install("bpy==4.2.0","kokoro-onnx","soundfile")
 .run_commands(f"mkdir /m && cd /m && curl -fLO {KOKORO}/kokoro-v1.0.onnx && curl -fLO {KOKORO}/voices-v1.0.bin && curl -fL -o font.ttf {FONT}")
 .add_local_dir("pipeline","/app/pipeline").add_local_dir("assets","/app/assets").add_local_dir("episodes","/app/episodes"))
app=modal.App("cra-videos",image=image); vol=modal.Volume.from_name("cra-out",create_if_missing=True)
@app.function(gpu=["L40S","A10"],cpu=4,memory=8192,timeout=7200,volumes={"/out":vol},max_containers=1)
def make(name):
    t0=time.time(); w=pathlib.Path("/work"); subprocess.run(f"rm -rf {w} && cp -r /app {w} && mkdir -p {w}/build && cp /m/font.ttf {w}/build/ && ln -s /m/*.onnx /m/*.bin {w}/",shell=True,check=True)
    vol.reload(); sp=pathlib.Path("/out/state.json"); st=json.loads(sp.read_text()) if sp.exists() else {"quality":3,"log":[]}
    env={**os.environ,"GPU":"1","TWOS":"1","QUALITY":str(st["quality"])}
    for c in (["pipeline/voice.py",f"episodes/{name}.json"],["pipeline/scene.py","--","build/timing.json","0","1"],["pipeline/assemble.py"]):
        subprocess.run(["python",*c],cwd=w,env=env,check=True)
    subprocess.run(["cp",f"{w}/build/reel.mp4",f"/out/{name}.mp4"],check=True)
    cost=(time.time()-t0)*RATE; print("COST",name,"quality",st["quality"],round(cost,3),flush=True); st["log"].append({"ep":name,"q":st["quality"],"cost":round(cost,3),"mins":round((time.time()-t0)/60,1),"day":time.strftime("%Y-%m-%d")})
    if cost>SHARE: st["quality"]=min(5,st["quality"]+1)
    elif cost<SHARE*.72: st["quality"]=max(0,st["quality"]-1)
    sp.write_text(json.dumps(st)); vol.commit(); return st["log"][-1]
@app.function(schedule=modal.Cron("0 2 * * *"),volumes={"/out":vol},timeout=21600)
def daily():
    todo=[p.stem for p in sorted(pathlib.Path("/app/episodes").glob("*.json")) if int(p.stem)>=3 and not pathlib.Path(f"/out/{p.stem}.mp4").exists()][:PER_DAY]
    for n in todo: print(make.remote(n))

