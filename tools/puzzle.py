"""new SEED [N]: print N fresh verified puzzles.   check: verify every episode from 003 on (exit 1 on any problem)."""
import difflib,glob,json,random,re,sys
DIRS=((1,0),(0,1),(1,1),(1,-1))
EMPTY={(1,4),(2,4),(3,4),(4,4),(6,2),(6,3),(6,4),(6,5),(0,2),(1,3),(2,4),(3,5)}  # cells the rules demo lights up
WORDS="one two three four five six seven".split()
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
        for key in ("/".join(e["board"]),"/".join(e["board"][::-1]),B["hook"],e.get("title") or n):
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
        b=[list(x) for x in e["board"]]; err=lambda m: bad.append(f"{n}: {m}")
        w,t=wins(b,"P"),wins(b,"D"); T=lambda l:[tuple(x) for x in l]
        if list(w)!=[e["answer"]] or w.get(e["answer"])!=[T(e["line"])]: err("pink's winning move is wrong or not the only one")
        if list(t)!=[e["threat"]] or t.get(e["threat"])!=[T(e["threat_line"])]: err("toaster's threat is wrong or not the only one")
        if lines(b,"P") or lines(b,"D"): err("someone has already won")
        if any(at(b,*c) for c in EMPTY): err("a rules demo cell is filled")
        if sum(map(len,b))%2 or sum(x.count("P") for x in b)*2!=sum(map(len,b)): err("disc counts are uneven")
        if [x["id"] for x in e["beats"]]!=IDS: err("beats missing or out of order"); continue
        B={x["id"]:x for x in e["beats"]}
        for k,col in (("reveal",e["answer"]),("threat",e["threat"])):
            if f"column {WORDS[col]}" not in B[k]["say"].lower(): err(f"{k} must say 'column {WORDS[col]}'")
            if f"column {col+1}" not in B[k]["cap"].lower(): err(f"{k} caption must say 'column {col+1}'")
        for k in IDS[:5]:
            if f"column {WORDS[e['answer']]}" in B[k]["say"].lower(): err(f"{k} gives the answer away")
        say=" ".join(x["say"] for x in e["beats"]); words=len(say.split())
        if not 80<=words<=105: err(f"{words} spoken words, want 80 to 105")
        if B["puzzle"]["pad"]!=5.2: err("puzzle pad must be 5.2 for the countdown")
        if len(B["hook"]["say"].split())>16: err("hook is over 16 words")
        if "common room arcade dot com" not in B["cta"]["say"].lower() or "commonroomarcade.com" not in B["cta"]["cap"]: err("call to action must name the site")
        if "commonroomarcade.com" not in e["caption"] or not 10<=len(e["title"])<=90: err("title or caption problem")
        if re.search(BANNED,(say+e["title"]+e["caption"]).lower()): err("uses a word the brand avoids")
    print("\n".join(bad) or "all episodes pass"); sys.exit(bool(bad))
if sys.argv[1]=="check": check()
rnd=random.Random(sys.argv[2])
for _ in range(int(sys.argv[3]) if len(sys.argv)>3 else 8):
    p=make(rnd); print(json.dumps(p),"| pink wins column",p["answer"]+1,kind(p["line"]),"| toaster threatens column",p["threat"]+1,kind(p["threat_line"]))
