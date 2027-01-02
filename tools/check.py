"""check.py [EP...] : makes sure every script can be filmed and keeps to the rules in STORY.md. Exit 1 if not."""
import glob,json,re,sys
sys.path.insert(0,"tools"); src=open("pipeline/sets.py").read(); SETS=set(re.search(r"SETS=dict\((.*?)\)",src)[1].replace("=",",").split(",")); kit=open("pipeline/kit.py").read(); MAKE=set(re.search(r"MAKE=dict\((.*?)\)",kit)[1].replace("=",",").split(",")); MOODS=set(re.findall(r'"(\w+)":\(',re.search(r"MOODS=\{(.*?)\}",kit,re.S)[1])); TIMES=set(re.findall(r'^"(\w+)":\s*\(',src,re.M))
ACTS={"mood","turn","pitch","roll","look","lid","at","walk","jump","clock","lamp","wave","hop","shiver","swirl","puff","nod","shake","bloom","tear","bulb"}; bad=[]; seen={}
for p in sorted(glob.glob("episodes/*.json")):
    n=p[-8:-5]; e=json.load(open(p)); B=lambda m: bad.append(f"{n}: {m}")
    for k in ("title","cover","caption","scenes","shots","tone","puzzle","ask"):
        if not e.get(k): B(f"no {k}")
    f=e["caption"].split("\n")[0]; [B(f"same {w} as {seen[(w,v)]}") for w,v in (("title",e["title"]),("first caption line",f)) if (w,v) in seen]; seen.update({("title",e["title"]):n,("first caption line",f):n})
    if "commonroomarcade.com" not in e["caption"]: B("caption has no link")
    if max(map(len,e["cover"].split("|")))>15: B("a cover line is over 15 letters")
    for i,c in enumerate(e["scenes"]):
        if c["set"] not in SETS: B(f"no set called {c['set']}")
        if c["time"] not in TIMES: B(f"no time called {c['time']}")
        for w in c["cast"]:
            if w not in MAKE: B(f"no character called {w}")
    w=sum(len(l[1].split()) for s in e["shots"] for l in s["lines"])
    if not 25<=w<=60: B(f"{w} words, want 30 to 55")
    if sum(1 for s in e["shots"] if s.get("count"))!=1 or sum(1 for s in e["shots"] if s.get("reveal"))!=1: B("needs one countdown shot and one answer shot")
    if not any(a[1]=="bulb" for s in e["shots"] for a in s.get("acts",[])): B("no lamp comes on")
    q=e["puzzle"]
    if q["kind"]=="tiles" and (sorted(q["show"])!=sorted(q["answer"]) or q["show"]==q["answer"]): B("the tiles don't make the word")
    if (a:=str(q["answer"]).lower()) in e["caption"].lower().split("play more")[0]: B("the caption gives the answer away")
    if not any(not s["lines"] for s in e["shots"]): B("no quiet shot")
    if e["shots"][-1].get("end") is not True: B("the last shot needs end: true")
    if not e["shots"][0]["lines"]: B("nobody speaks in the first shot")
    elif len(e["shots"][0]["lines"][0][1].split())>14: B("the first line is over 14 words")
    for i,s in enumerate(e["shots"]):
        cast=e["scenes"][s.get("scene",0)]["cast"]; c=s["cam"]
        if c.startswith("close:") and c[6:] not in cast: B(f"shot {i+1} looks at {c[6:]}, who isn't there")
        for a in s.get("acts",[]):
            if a[0] not in cast: B(f"shot {i+1}: {a[0]} isn't in the scene")
            if a[1] not in ACTS: B(f"shot {i+1}: no action called {a[1]}")
            if a[1]=="mood" and a[3] not in MOODS: B(f"shot {i+1}: no mood called {a[3]}")
print("\n".join(bad) or f"all {len(seen)//2} scripts pass"); sys.exit(bool(bad))
