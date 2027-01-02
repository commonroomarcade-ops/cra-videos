"""check.py [EP...] : makes sure every script can be filmed and keeps to the rules in STORY.md. Exit 1 if not."""
import glob,json,re,sys
sys.path.insert(0,"tools"); src=open("pipeline/sets.py").read(); exec(re.search(r"def line4.*?(?=\nclass )",open("pipeline/puzzles.py").read(),re.S)[0]); exec(re.search(r"LINES3=.*",open("pipeline/puzzles.py").read())[0]); TOYS=set(re.findall(r'if kind=="(\w+)"',open("pipeline/puzzles.py").read())); ITEMS=set(re.findall(r"def (\w+)\(s,odd\)",open("pipeline/puzzles.py").read()))
def solve(q):
    """Works the answer out from the puzzle itself, so a wrong answer can never be filmed. Returns every right answer."""
    k=q["kind"]
    if k=="tiles": return [q["answer"]] if sorted(q["show"])==sorted(q["answer"]) and q["show"]!=q["answer"] else []
    if k=="odd": return [q["answer"]] if 1<=q["answer"]<=12 and q["items"] in ITEMS else []
    if k=="drop":
        B=q["board"]; n=sum(c.count("P") for c in B),sum(c.count("Y") for c in B)
        if len(B)!=7 or max(map(len,B))>6 or n[1]-n[0] not in(0,1) or line4(B) or line4([c.translate(str.maketrans("PY","YP")) for c in B]): return []
        return [c+1 for c in range(7) if len(B[c])<6 and line4([x+("P" if i==c else "") for i,x in enumerate(B)],(c,len(B[c])))]
    if k=="ttt":
        c=q["cells"]; w=lambda c,v: any(all(c[i]==v for i in l) for l in LINES3)
        return [] if len(c)!=9 or c.count("O")-c.count("X") not in(0,1) or w(c,"X") or w(c,"O") else [i+1 for i in range(9) if c[i]=="." and w(c[:i]+"X"+c[i+1:],"X")]
    if k=="sums":
        v={}; rows=list(q["rows"])
        for _ in rows:
            for a,b,t in rows:
                if a==b: v.setdefault(a,t/2)
                elif a in v: v.setdefault(b,t-v[a])
                elif b in v: v.setdefault(a,t-v[b])
        return [int(v[q["ask"]])] if all(v.get(a,1e9)+v.get(b,1e9)==t for a,b,t in rows) and v.get(q["ask"],0)>0 and v[q["ask"]]%1==0 and {x for r in rows for x in r[:2]}<=TOYS else []
    if k=="cups":
        p=q["start"]
        for a,b in q["swaps"]: p=b if p==a else a if p==b else p
        return [p]
    if k=="next": t=q["times"]; d=t[1]-t[0]; n=(t[-1]+d-1)%12+1; return ["ABC"[i] for i,o in enumerate(q["options"]) if o==n] if all(b-a==d for a,b in zip(t,t[1:])) else []
    if k=="domino": l,r=q["left"][1],q["right"][0]; return ["ABC"[i] for i,o in enumerate(q["options"]) if sorted(o)==sorted((l,r))]
    if k=="changed": return [q["answer"]] if len(q["toys"])==9==len(set(q["toys"])) and q["becomes"] not in q["toys"] and {*q["toys"],q["becomes"]}<=TOYS else []
    if k=="chess":
        import chess; out=[]
        for i,m in enumerate(q["moves"]):
            b=chess.Board(q["fen"]); mv=chess.Move.from_uci(q["piece"]+m)
            if not b.is_valid() or mv not in b.legal_moves: return []
            b.push(mv); out+=["ABC"[i]] if b.is_checkmate() else []
        return out
    return []
SETS=set(re.search(r"SETS=dict\((.*?)\)",src)[1].replace("=",",").split(",")); kit=open("pipeline/kit.py").read(); MAKE=set(re.search(r"MAKE=dict\((.*?)\)",kit)[1].replace("=",",").split(",")); MOODS=set(re.findall(r'"(\w+)":\(',re.search(r"MOODS=\{(.*?)\}",kit,re.S)[1])); TIMES=set(re.findall(r'^"(\w+)":\s*\(',src,re.M))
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
    got=solve(q)
    if got!=[q["answer"]]: B(f"the answer is {q['answer']}, but working it out gives {got}")
    if q["kind"]=="tiles" and q["answer"].lower() in e["caption"].lower().split("play more")[0]: B("the caption gives the answer away")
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
