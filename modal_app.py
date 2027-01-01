"""Daily renderer. Renders the next episodes, checks each one, retries a failure a limited number of times, and stops before the free credit runs out."""
import json,os,pathlib,subprocess,time
import modal
MONTHLY_BUDGET=float(os.environ.get("CRA_BUDGET","30")); PER_DAY=3; SHARE=MONTHLY_BUDGET*.9/(31*PER_DAY); STOP=MONTHLY_BUDGET*.93
TRIES=2; GIVE_UP=4      # tries per run, and failures ever before an episode is left for a person to look at
RATE=(1.95+4*.0472+8*.008)/3600   # L40S + 4 cores + 8 GiB, dollars per second
NAME=os.environ.get("CRA_APP","cra-videos")      # tests use another name, so they never touch the live volume
KOKORO="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
FONT="https://raw.githubusercontent.com/google/fonts/main/ofl/atkinsonhyperlegible/AtkinsonHyperlegible-Bold.ttf"
image=(modal.Image.debian_slim(python_version="3.11")
 .apt_install("curl","ffmpeg","libxi6","libxxf86vm1","libxfixes3","libxrender1","libgl1","libsm6","libxkbcommon0")
 .pip_install("bpy==4.2.0","kokoro-onnx","soundfile")
 .run_commands(f"mkdir /m && cd /m && curl -fLO {KOKORO}/kokoro-v1.0.onnx && curl -fLO {KOKORO}/voices-v1.0.bin && curl -fL -o font.ttf {FONT}")
 .pip_install("opencv-python-headless")
 .env({"CRA_APP":NAME}).add_local_dir("pipeline","/app/pipeline").add_local_dir("assets","/app/assets").add_local_dir("episodes","/app/episodes"))
app=modal.App(NAME,image=image); vol=modal.Volume.from_name("cra-out" if NAME=="cra-videos" else NAME,create_if_missing=True)
OUT=pathlib.Path("/out")
def load(): p=OUT/"state.json"; return json.loads(p.read_text()) if p.exists() else {"quality":3,"log":[]}
def spent(st,month): return sum(x["cost"] for x in st["log"] if x.get("day","2026-12-29").startswith(month))
def note(st,name,t0,q,**more):      # every attempt is logged, failed ones too, because they cost money
    cost=(time.time()-t0)*RATE; st["log"].append({"ep":name,"q":q,"cost":round(cost,3),"mins":round((time.time()-t0)/60,1),"day":time.strftime("%Y-%m-%d"),**more}); return cost
@app.function(gpu=["L40S","A10"],cpu=4,memory=8192,timeout=2400,volumes={"/out":vol},max_containers=1)
def make(name:str,quality:int=None):
    t0=time.time(); w=pathlib.Path("/work"); subprocess.run(f"rm -rf {w} && cp -r /app {w} && mkdir -p {w}/build && cp /m/font.ttf {w}/build/ && ln -s /m/*.onnx /m/*.bin {w}/",shell=True,check=True)
    vol.reload(); st=load(); q=st["quality"] if quality is None else quality
    env={**os.environ,"GPU":"1","TWOS":"1","QUALITY":str(q)}; why=None
    try:
        for c in (["pipeline/voice.py",f"episodes/{name}.json"],["pipeline/scene.py","--","build/timing.json","0","1"],["pipeline/smooth.py"],["pipeline/assemble.py"]):
            subprocess.run(["python",*c],cwd=w,env=env,check=True)
        r=subprocess.run(["python","pipeline/qa.py","build/reel.mp4","build/sheet.jpg"],cwd=w,capture_output=True,text=True); qa=json.loads(r.stdout)
        if not qa["ok"]: why="; ".join(qa["problems"]); subprocess.run(["cp",f"{w}/build/reel.mp4",f"/out/{name}.rejected.mp4"])
    except Exception as e: why=f"{type(e).__name__}: {str(e)[:160]}"
    if why:
        note(st,name,t0,q,failed=why); st.setdefault("fails",{})[name]=st.get("fails",{}).get(name,0)+1
        (OUT/"state.json").write_text(json.dumps(st)); vol.commit(); raise RuntimeError(f"{name} failed: {why}")
    subprocess.run(["cp",f"{w}/build/reel.mp4",f"/out/{name}.mp4"],check=True); subprocess.run(["cp",f"{w}/build/sheet.jpg",f"/out/{name}.jpg"],check=True); subprocess.run(["cp",f"{w}/build/cover.jpg",f"/out/{name}.cover.jpg"])
    st.get("fails",{}).pop(name,None); cost=note(st,name,t0,q,qa=qa); print("COST",name,"quality",q,round(cost,3),flush=True)
    if quality is None:
        if cost>SHARE: st["quality"]=min(5,st["quality"]+1)
        elif cost<SHARE*.72: st["quality"]=max(0,st["quality"]-1)
    (OUT/"state.json").write_text(json.dumps(st)); vol.commit(); return st["log"][-1]
def pick(st,names,have,day,extra=0):
    """Which episodes to render now. Nothing if today's are done or the month's credit is nearly used."""
    done={x["ep"] for x in st["log"] if x.get("day")==day and not x.get("failed")}
    left=max(0,PER_DAY-len(done))+extra; room=int((STOP-spent(st,day[:7]))/SHARE)
    todo=[n for n in names if int(n)>=3 and n not in have and st.get("fails",{}).get(n,0)<GIVE_UP]
    return todo[:max(0,min(left,room))]
def run_all(todo,render,wait=60):
    out={}
    for n in todo:
        for k in range(TRIES):
            try: render(n); out[n]="rendered"; break
            except Exception as e:
                out[n]=f"failed: {e}"; print(n,"try",k+1,out[n],flush=True)
                if k<TRIES-1: time.sleep(wait*(k+1))
    return out
@app.function(schedule=modal.Cron("0 2,5 * * *"),volumes={"/out":vol},timeout=21600)      # 05:00 only picks up what 02:00 missed
def daily(extra:int=0):
    names=[p.stem for p in sorted(pathlib.Path("/app/episodes").glob("*.json"))]; vol.reload(); st=load()
    todo=pick(st,names,{p.stem for p in OUT.glob("[0-9][0-9][0-9].mp4")},time.strftime("%Y-%m-%d"),extra)
    print("to render:",todo or "nothing","| spent this month",round(spent(st,time.strftime("%Y-%m")),2),flush=True); print(run_all(todo,make.remote),flush=True)
