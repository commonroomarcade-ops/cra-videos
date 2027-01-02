"""Renders the films. Voices, music and editing run on cheap processors; the graphics card is only switched on to draw.
Renders the next episodes each night, checks each one, retries a failure a limited number of times, and stops before the free credit runs out."""
import json,os,pathlib,subprocess,time,tarfile
import modal
MONTHLY_BUDGET=float(os.environ.get("CRA_BUDGET","30")); PER_DAY=5; AHEAD=5; SHARE=MONTHLY_BUDGET*.9/(31*PER_DAY); STOP=MONTHLY_BUDGET*.93; FIRST=201
TRIES=2; GIVE_UP=4      # tries per run, and failures ever before an episode is left for a person to look at
GPU_RATE=(1.95+6*.0472+12*.008)/3600; CPU_RATE=(4*.0472+6*.008)/3600      # L40S with 6 cores and 12 GiB; 4 cores and 6 GiB. Dollars a second
BOOT=14      # seconds of waking up and shutting down that are paid for but not seen from inside
QUALITY=(48,36,28,20,15,11)      # light samples per picture at each quality level, best first
NAME=os.environ.get("CRA_APP","cra-videos")      # tests use another name, so they never touch the live volume
KOKORO="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
FONT="https://raw.githubusercontent.com/google/fonts/main/ofl/atkinsonhyperlegible/AtkinsonHyperlegible-Bold.ttf"
code=lambda i: i.env({"CRA_APP":NAME}).add_local_dir("pipeline","/app/pipeline").add_local_dir("assets","/app/assets").add_local_dir("episodes","/app/episodes")
base=modal.Image.debian_slim(python_version="3.11")
draw_image=code(base.apt_install("curl","ca-certificates","libxi6","libxxf86vm1","libxfixes3","libxrender1","libgl1","libsm6","libxkbcommon0").pip_install("bpy==4.2.0"))
edit_image=code(base.apt_install("curl","ffmpeg","fluidsynth","fluid-soundfont-gm").pip_install("kokoro-onnx","soundfile","mido","opencv-python-headless")
 .run_commands(f"mkdir /m && cd /m && curl -fLO {KOKORO}/kokoro-v1.0.onnx && curl -fLO {KOKORO}/voices-v1.0.bin && curl -fL -o font.ttf {FONT}"))
app=modal.App(NAME); vol=modal.Volume.from_name("cra-out" if NAME=="cra-videos" else NAME,create_if_missing=True)
OUT=pathlib.Path("/out"); W="/work"
def load(): p=OUT/"state.json"; return json.loads(p.read_text()) if p.exists() else {"quality":1,"log":[]}
def spent(st,month): return sum(x["cost"] for x in st["log"] if x.get("day","2026-12-29").startswith(month))
def fresh(): subprocess.run(f"rm -rf {W} && cp -r /app {W} && mkdir -p {W}/build/frames",shell=True,check=True)
def sh(*c,env=None,cwd=W):
    r=subprocess.run(c,cwd=cwd,env={**os.environ,**(env or {})},capture_output=True,text=True); print(r.stdout[-900:],r.stderr[-1500:] if r.returncode else "",flush=True)
    if r.returncode: raise RuntimeError(f"{c[1]}: {(r.stderr or r.stdout).strip().splitlines()[-1][:160]}")
@app.function(image=edit_image,cpu=4,memory=6144,timeout=900,volumes={"/out":vol})
def voices(name:str):
    t0=time.time(); fresh(); subprocess.run(f"ln -s /m/*.onnx /m/*.bin {W}/",shell=True,check=True); sh("python","pipeline/speak.py",f"episodes/{name}.json"); sh("python","pipeline/score.py")
    return {k:open(f"{W}/build/{k}","rb").read() for k in ("timing.json","mix.wav")},(time.time()-t0+4)*CPU_RATE
@app.function(image=draw_image,gpu=["L40S","A10"],cpu=6,memory=12288,timeout=2400,volumes={"/out":vol},max_containers=1,scaledown_window=3)
def draw(name:str,timing:bytes,samples:int):
    t0=time.time(); fresh(); open(f"{W}/build/timing.json","wb").write(timing); T=json.loads(timing); n=len(T["scenes"]); k=2 if n<3 else 1      # several at once, so the card never waits for a scene to be built
    P=[subprocess.Popen(["python","pipeline/film.py",str(i),"build/frames",f"p{j}/{k}"],cwd=W,env={**os.environ,"GPU":"1","SAMPLES":str(samples)},stdout=open(f"/tmp/{i}{j}.log","w"),stderr=subprocess.STDOUT) for i in range(n) for j in range(k)]
    bad=[p.wait() for p in P]
    for i in range(n):
        for j in range(k): print(i,j,"|",*open(f"/tmp/{i}{j}.log").read().strip().splitlines()[-2:],flush=True)
    got=len(list(pathlib.Path(f"{W}/build/frames").glob("*.jpg")))
    if any(bad) or got!=T["frames"]: raise RuntimeError(f"drew {got} of {T['frames']} pictures")
    (OUT/"work").mkdir(exist_ok=True)
    with tarfile.open(f"/out/work/{name}.tar","w") as t: t.add(f"{W}/build/frames",arcname="frames")
    vol.commit(); s=time.time()-t0; print("GPU seconds",round(s),"for",got,"pictures",flush=True); return (s+BOOT)*GPU_RATE
@app.function(image=draw_image,gpu=["L40S"],cpu=6,memory=12288,timeout=900,scaledown_window=3)
def probe(timing:bytes,scene:int,frames:list,tests:dict):
    """Times the same few pictures with different settings, one after another."""
    fresh(); open(f"{W}/build/timing.json","wb").write(timing); print(subprocess.run("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; nproc; env | grep -i NVIDIA; ldconfig -p | grep -i 'optix\|rtcore\|nvidia-gpucomp'; true; : find / -name '*nvoptix*' -not -path '/proc/*' 2>/dev/null | head; true; : find / -name 'libnvidia-rtcore*' -not -path '/proc/*' 2>/dev/null | head -3",shell=True,capture_output=True,text=True).stdout,flush=True); got={}
    V=subprocess.run("nvidia-smi --query-gpu=driver_version --format=csv,noheader",shell=True,capture_output=True,text=True).stdout.strip(); t0=time.time()
    r=subprocess.run(f'''cd /tmp; for u in https://us.download.nvidia.com/tesla/{V} https://us.download.nvidia.com/XFree86/Linux-x86_64/{V}; do curl -sfL -o d.run $u/NVIDIA-Linux-x86_64-{V}.run && break; done; ls -la d.run; sh d.run -x --target /tmp/d >/dev/null 2>&1; ls /tmp/d | grep -i "optix\\|rtcore"; mkdir -p /opt/ox; cp /tmp/d/libnvoptix.so.{V} /opt/ox/libnvoptix.so.1; cp /tmp/d/libnvidia-rtcore.so.{V} /opt/ox/ 2>/dev/null; cp /tmp/d/nvoptix.bin /opt/ox/; mkdir -p /usr/share/nvidia; cp /tmp/d/nvoptix.bin /usr/share/nvidia/; ls -la /opt/ox''',shell=True,capture_output=True,text=True); print(r.stdout,r.stderr[-400:],round(time.time()-t0),"s",flush=True); os.environ["LD_LIBRARY_PATH"]="/opt/ox:"+os.environ.get("LD_LIBRARY_PATH","")
    for k,v in tests.items():
        os.makedirs(f"{W}/t_{k}",exist_ok=True); r=subprocess.run(["python","pipeline/film.py",str(scene),f"t_{k}",*map(str,frames)],cwd=W,env={**os.environ,"GPU":"1","SAMPLES":"28","SET":v},capture_output=True,text=True); print(k,"|",v,"|",(r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1],flush=True)
        p=sorted(pathlib.Path(f"{W}/t_{k}").glob("*.jpg")); got[k]=p[-1].read_bytes() if p else b""
    return got
@app.function(image=edit_image,cpu=4,memory=6144,timeout=1200,volumes={"/out":vol})
def finish(name:str,parts:dict):
    t0=time.time(); fresh(); vol.reload(); subprocess.run(f"cp /m/font.ttf {W}/build/ && tar xf /out/work/{name}.tar -C {W}/build",shell=True,check=True)
    for k,v in parts.items(): open(f"{W}/build/{k}","wb").write(v)
    sh("python","pipeline/cut.py"); r=subprocess.run(["python","pipeline/qa.py","build/reel.mp4","build/sheet.jpg"],cwd=W,capture_output=True,text=True); qa=json.loads(r.stdout)
    for a,b in (("reel.mp4",f"{name}.mp4" if qa["ok"] else f"{name}.rejected.mp4"),("sheet.jpg",f"{name}.jpg"),("cover.jpg",f"{name}.cover.jpg")): subprocess.run(["cp",f"{W}/build/{a}",f"/out/{b}"])
    os.remove(f"/out/work/{name}.tar"); vol.commit(); return qa,(time.time()-t0+4)*CPU_RATE
@app.function(image=base.env({"CRA_APP":NAME}),timeout=3600,volumes={"/out":vol},max_containers=1)
def make(name:str,quality:int=None):
    t0=time.time(); vol.reload(); q=load()["quality"] if quality is None else quality; cost=0; why=None; qa=None
    try:
        parts,c=voices.remote(name); cost+=c; cost+=draw.remote(name,parts["timing.json"],QUALITY[q]); qa,c=finish.remote(name,parts); cost+=c
        if not qa["ok"]: why="; ".join(qa["problems"])
    except Exception as e: why=f"{type(e).__name__}: {str(e)[:160]}"; cost=cost or .02
    vol.reload(); st=load(); x={"ep":name,"q":q,"cost":round(cost,3),"mins":round((time.time()-t0)/60,1),"day":time.strftime("%Y-%m-%d"),**({"failed":why} if why else {"qa":qa})}; st["log"].append(x)      # failed tries are logged too, because they cost money
    if why: st.setdefault("fails",{})[name]=st.get("fails",{}).get(name,0)+1
    else:
        st.get("fails",{}).pop(name,None)
        if quality is None: st["quality"]=min(len(QUALITY)-1,q+1) if cost>SHARE*1.08 else max(0,q-1) if cost<SHARE*.72 else q
    (OUT/"state.json").write_text(json.dumps(st)); vol.commit(); print("COST",x,flush=True)
    if why: raise RuntimeError(f"{name} failed: {why}")
    return x
def pick(st,names,have,day,extra=0):
    """Which episodes to render now. Nothing if today's are done or the month's credit is nearly used."""
    done={x["ep"] for x in st["log"] if x.get("day")==day and not x.get("failed")}
    left=max(0,PER_DAY-len(done))+extra; room=int((STOP-spent(st,day[:7]))/SHARE)
    todo=[n for n in names if int(n)>=FIRST and n not in have and st.get("fails",{}).get(n,0)<GIVE_UP]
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
@app.function(image=code(base),schedule=modal.Cron("0 2,5 * * *"),volumes={"/out":vol},timeout=21600)      # 05:00 only picks up what 02:00 missed
def daily(extra:int=0):
    names=[p.stem for p in sorted(pathlib.Path("/app/episodes").glob("*.json"))]; vol.reload(); st=load()
    todo=pick(st,names,{p.stem for p in OUT.glob("[0-9][0-9][0-9].mp4")},time.strftime("%Y-%m-%d"),extra)
    print("to render:",todo or "nothing","| spent this month",round(spent(st,time.strftime("%Y-%m")),2),flush=True); print(run_all(todo,make.remote),flush=True)
