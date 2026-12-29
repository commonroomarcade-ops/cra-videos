"""new SEED [N]: print N fresh verified puzzles.   check: verify every episode from 003 on (exit 1 on any problem)."""
import difflib,glob,json,random,re,sys
DIRS=((1,0),(0,1),(1,1),(1,-1))
EMPTY={(1,4),(2,4),(3,4),(4,4),(6,2),(6,3),(6,4),(6,5),(0,2),(1,3),(2,4),(3,5)}  # cells the rules demo lights up
WORDS="one two three four five six seven eight nine ten eleven twelve".split()
IDS=["hook","stakes","rules","threat","puzzle","reveal","lesson","gag","cta"]
BANNED="addictive|elite|genius|unbeatable|revolutionary"
def at(b,c,r): return b[c][r] if 0<=c<7 and 0<=r<len(b[c]) else None
def lines(b,p): return [[(c+i*x,r+i*y) for i in range(4)] for c in range(7) for r in range(6) for x,y in DIRS if all(at(b,c+i*x,r+i*y)==p for i in range(4))]
def wins(b,p):
    o={}
    for c in range(7):
        if len(b[c])<6:
            b[c].append(p); l=lines(b,p); b[c].pop()
            if l: o[c]=l
    return o
def kind(l):
    dx,dy=l[1][0]-l[0][0],l[1][1]-l[0][1]
    return "straight up" if not dx else "across" if not dy else "diagonal rising to the right" if dy>0 else "diagonal falling to the right"
def make(rnd):
    while True:
        b=[[] for _ in range(7)]; bad=False
        for i in range(rnd.choice([12,14,16,18])):
            b[rnd.choice([c for c in range(7) if (c,len(b[c])) not in EMPTY and len(b[c])<5])].append("DP"[i%2])
            if lines(b,"P") or lines(b,"D"): bad=True; break
        if bad: continue
        w,t=wins(b,"P"),wins(b,"D")
        if len(w)==1 and len(t)==1 and set(w)!=set(t):
            (a,al),(h,hl)=*w.items(),*t.items()
            if len(al)==len(hl)==1: return {"board":["".join(x) for x in b],"answer":a,"threat":h,"line":al[0],"threat_line":hl[0]}
def check():
    bad=[]; seen={}; said=[]
    def fresh(n,e):
        B={x["id"]:x["say"] for x in e["beats"]}
        k_=e.get("board") or [str((e.get("start"),e.get("swaps"),e.get("items"),e.get("answer")))]
        for key in ("/".join(k_),"/".join(k_[::-1]),B["hook"],e.get("title") or n):
            if seen.get(key,n)!=n: bad.append(f"{n}: repeats {seen[key]}")
            seen[key]=n
        for k in ("hook","stakes","gag"):
            for m,j,t in said:
                if j==k and difflib.SequenceMatcher(None,t.lower(),B[k].lower()).ratio()>.62: bad.append(f"{n}: {k} is too close to {m}")
            said.append((n,k,B[k]))
    for p in sorted(glob.glob("episodes/*.json")):
        n=p[-8:-5]
        e=json.load(open(p)); fresh(n,e)
        if n<"003": continue
        b=[list(x) for x in e.get("board",[])]; err=lambda m: bad.append(f"{n}: {m}")
        kind=e.get("kind","drop"); T=lambda l:[tuple(x) for x in l]
        if kind=="drop":
            w,t=wins(b,"P"),wins(b,"D")
            if list(w)!=[e["answer"]] or w.get(e["answer"])!=[T(e["line"])]: err("pink's winning move is wrong or not the only one")
            if list(t)!=[e["threat"]] or t.get(e["threat"])!=[T(e["threat_line"])]: err("toaster's threat is wrong or not the only one")
            if lines(b,"P") or lines(b,"D"): err("someone has already won")
            if any(at(b,*c) for c in EMPTY): err("a rules demo cell is filled")
            if sum(map(len,b))%2 or sum(x.count("P") for x in b)*2!=sum(map(len,b)): err("disc counts are uneven")
        elif kind=="cups":
            pos=[0,1,2]
            for x,y in e["swaps"]: pos=[y if q==x else x if q==y else q for q in pos]
            if pos[e["start"]]!=e["answer"]: err("the ball does not end where the answer says")
            if not 5<=len(e["swaps"])<=8 or any(x==y for x,y in e["swaps"]) or any(set(x)==set(y) for x,y in zip(e["swaps"],e["swaps"][1:])): err("use 5 to 8 swaps, never the same pair twice running")
        elif kind=="spot":
            if e["items"] not in("ducks","clocks","dice","cupcakes") or not(0<=e["answer"]<12 and 0<=e["guess"]<12 and e["guess"]!=e["answer"]): err("bad items, answer or guess")
        else: err("unknown kind")
        if [x["id"] for x in e["beats"]]!=IDS: err("beats missing or out of order"); continue
        B={x["id"]:x for x in e["beats"]}
        noun={"drop":"column","cups":"cup","spot":"number"}[kind]
        for k,col in [("reveal",e["answer"])]+([("threat",e["threat"])] if kind=="drop" else [("threat",e["guess"])] if kind=="spot" else []):
            if f"{noun} {WORDS[col]}" not in B[k]["say"].lower(): err(f"{k} must say '{noun} {WORDS[col]}'")
            if f"{noun} {col+1}" not in B[k]["cap"].lower(): err(f"{k} caption must say '{noun} {col+1}'")
        for k in IDS[:5]:
            if kind!="cups" and f"{noun} {WORDS[e['answer']]}" in B[k]["say"].lower(): err(f"{k} gives the answer away")
        say=" ".join(x["say"] for x in e["beats"]); words=len(say.split())
        if not 80<=words<=105: err(f"{words} spoken words, want 80 to 105")
        if B["puzzle"]["pad"]!=5.2: err("puzzle pad must be 5.2 for the countdown")
        if len(B["hook"]["say"].split())>16: err("hook is over 16 words")
        if "common room arcade dot com" not in B["cta"]["say"].lower() or "commonroomarcade.com" not in B["cta"]["cap"]: err("call to action must name the site")
        if "commonroomarcade.com" not in e["caption"] or not 10<=len(e["title"])<=90: err("title or caption problem")
        if re.search(BANNED,(say+e["title"]+e["caption"]).lower()): err("uses a word the brand avoids")
    E_={p[-8:-5]:json.load(open(p)) for p in glob.glob("episodes/*.json")}; L=lambda n:E_[n].get("look",{})
    for n in sorted(E_):
        if n<"005": continue
        i=int(n); day=[f"{q:03d}" for q in range(i-(i-5)%3,i-(i-5)%3+3)]; day=[q for q in day if q in E_ and q<n]
        for f in ("theme","foe","cam","stake"):
            if f not in L(n): bad.append(f"{n}: look needs {f}")
            if any(L(q).get(f)==L(n).get(f) for q in day): bad.append(f"{n}: same {f} as another video that day")
        if any(E_[q].get("kind","drop")==E_[n].get("kind","drop") for q in day): bad.append(f"{n}: same kind of puzzle as another video that day")
        for q in range(max(5,i-6),i):
            q=f"{q:03d}"
            if q in E_ and (L(q).get("theme"),L(q).get("foe"))==(L(n).get("theme"),L(n).get("foe")): bad.append(f"{n}: same set and rival as {q}")
    print("\n".join(bad) or "all episodes pass"); sys.exit(bool(bad))
if sys.argv[1]=="check": check()
rnd=random.Random(sys.argv[2])
for _ in range(int(sys.argv[3]) if len(sys.argv)>3 else 8):
    p=make(rnd); print(json.dumps(p),"| pink wins column",p["answer"]+1,kind(p["line"]),"| toaster threatens column",p["threat"]+1,kind(p["threat_line"]))
