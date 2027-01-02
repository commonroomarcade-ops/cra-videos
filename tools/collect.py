"""Runs on GitHub after a render: publish finished videos as releases, and record costs and check results. Needs modal and gh signed in."""
import json,os,subprocess
def run(*a,**k): return subprocess.run(a,capture_output=True,text=True,**k)
def get(f): return run("modal","volume","get","cra-out",f,f"/tmp/{f}","--force").returncode==0
RATE=(1.95+4*.0472+8*.008)/3600
if not get("state.json"): raise SystemExit("could not read the render log")
log=json.load(open("/tmp/state.json"))["log"]
for x in log: x.setdefault("day","2026-12-29"); x.setdefault("mins",round(x["cost"]/RATE/60,1))
json.dump(log,open("costs.json","w"),indent=0)
C=json.load(open("checks.json")) if os.path.exists("checks.json") else {}
last={}; [last.__setitem__(x["ep"],(i,x)) for i,x in enumerate(log)]
for n,(i,x) in sorted(last.items()):
    c=C.setdefault(n,{})
    if x.get("failed"): c["problem"]=x["failed"]; c.setdefault("ok",False); continue
    if c.get("render")==i and c.get("file"): continue
    if not get(f"{n}.mp4"): print("no file yet for",n); continue
    files=[f"/tmp/{n}.mp4"]+[f"/tmp/{q}" for q in (f"{n}.jpg",f"{n}.cover.jpg") if get(q)]
    there=run("gh","release","view",f"ep-{n}").returncode==0
    r=run("gh","release","upload",f"ep-{n}",*files,"--clobber") if there else run("gh","release","create",f"ep-{n}",*files,"--title",f"Episode {n}","--notes","")
    if r.returncode: print("release failed",n,r.stderr[-200:]); continue
    c.pop("problem",None); c.update({**x.get("qa",{"ok":c.get("ok",True)}),"file":True,"render":i}); print("published",n)
ls=run("modal","volume","ls","cra-out","--json"); have=[q.get("Filename") or q.get("filename") or "" for q in json.loads(ls.stdout or "[]")]      # doubles for YouTube
for f in sorted(q for q in have if len(q)==11 and q[3]=="-" and q.endswith(".mp4")):
    a,b=f[:3],f[4:7]; key=[C.get(a,{}).get("render"),C.get(b,{}).get("render")]
    if C.get(a,{}).get("double")==key or not(C.get(a,{}).get("file") and C.get(b,{}).get("file")): continue
    if get(f) and run("gh","release","upload",f"ep-{a}",f"/tmp/{f}","--clobber").returncode==0: C[a]["double"]=key; print("published double",f)
json.dump(dict(sorted(C.items())),open("checks.json","w"),indent=1)
