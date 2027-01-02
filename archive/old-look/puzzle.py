"""gen KIND SEED [N]: print N fresh verified puzzles (drop cups spot doors vault ttt matches memory chess; chess needs pip install chess).   check: verify every episode from 003 on (exit 1 on any problem)."""
import difflib,glob,json,random,re,sys
DIRS=((1,0),(0,1),(1,1),(1,-1))
EMPTY={(1,4),(2,4),(3,4),(4,4),(6,2),(6,3),(6,4),(6,5),(0,2),(1,3),(2,4),(3,5)}  # cells the rules demo lights up
WORDS="one two three four five six seven eight nine ten eleven twelve".split()
IDS=["hook","rules","threat","puzzle","reveal","gag","cta"]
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
CAST={"toaster":"crumbs","duck":"admiral","clock":"tock","cactus":"prickle","kettle":"steam","snowman":"frost","king":"king"}
KINDS=("drop","cups","spot","doors","vault","ttt","matches","memory","chess")
ITEMS="duck die crown candle books mug cactus ball tree cake trophy photo key".split()
NOUN={"drop":"column","cups":"cup","spot":"number","doors":"door","ttt":"square","memory":"number"}
def score(code,g):
    p=sum(a==b for a,b in zip(code,g)); return p,sum(min(code.count(d),g.count(d)) for d in set(g))-p
def codes(cl): return [c for c in (f"{i:03d}" for i in range(1000)) if all(score(c,x["guess"])==(x["place"],x["wrong"]) for x in cl)]
TL=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def three(g,p): return [i for i in range(9) if g[i]=="." and any(i in l and sum(g[j]==p for j in l)==2 for l in TL)]
def forks(g):
    o={}
    for i in range(9):
        if g[i]==".":
            h=g[:i]+"X"+g[i+1:]; w=three(h,"X")
            if len(w)>=2: o[i]=w
    return o
SEGS=dict(zip("0123456789",map(frozenset,("abcdef","bc","abged","abgcd","fgbc","afgcd","afgedc","abc","abcdefg","abcdfg")))); BACK={v:k for k,v in SEGS.items()}
def fixes(eq):
    a,op,b,c=eq; have={("A",x) for x in SEGS[a]}|{("B",x) for x in SEGS[b]}|{("C",x) for x in SEGS[c]}|({("op","v")} if op=="+" else set())
    allq={(w,x) for w in "ABC" for x in "abcdefg"}|{("op","v")}; out=[]
    for f in sorted(have):
        for t in sorted(allq-have):
            h=(have-{f})|{t}; d=[BACK.get(frozenset(x for w,x in h if w==W)) for W in "ABC"]
            if None in d: continue
            p="+" if ("op","v") in h else "-"
            if (int(d[0])+int(d[1]) if p=="+" else int(d[0])-int(d[1]))==int(d[2]): out.append((f,t,f"{d[0]}{p}{d[1]}={d[2]}"))
    return out
def mates(fen,both=False):
    import chess
    b=chess.Board(fen+" w - - 0 1"); m=[]; ch=[]
    for mv in b.legal_moves:
        b.push(mv); (m if b.is_checkmate() else ch if b.is_check() else []).append(mv.uci()); b.pop()
    return m,ch
def gen(kind,rnd):
    while True:
        if kind=="drop": return make(rnd)
        if kind=="cups":
            st=rnd.randrange(3); sw=[]; pos=[0,1,2]
            while len(sw)<6:
                p=rnd.sample(range(3),2)
                if not sw or set(p)!=set(sw[-1]): sw.append(p)
            for x,y in sw: pos=[y if q==x else x if q==y else q for q in pos]
            if pos[st]!=st: return {"start":st,"swaps":sw,"answer":pos[st]}
        if kind=="spot":
            a,g=rnd.sample(range(12),2); return {"items":rnd.choice(("ducks","clocks","dice","cupcakes")),"answer":a,"guess":g}
        if kind=="memory":
            x=rnd.sample(ITEMS,10); return {"items":x[:9],"swap":x[9],"answer":rnd.randrange(9)}
        if kind=="vault":
            a="".join(rnd.sample("0123456789",3)); cl=[]
            for _ in range(4):
                g="".join(rnd.sample("0123456789",3)); p,w=score(a,g); cl.append({"guess":g,"place":p,"wrong":w})
            if codes(cl)==[a] and all(x["place"]+x["wrong"]<3 for x in cl) and sum(x["place"]+x["wrong"]==0 for x in cl)<2 and all(len(codes(cl[:k]+cl[k+1:]))>1 for k in range(4)): return {"answer":a,"clues":cl}
        if kind=="ttt":
            g=["."]*9
            for i,c in enumerate(rnd.sample(range(9),4)): g[c]="XO"[i%2]
            g="".join(g); f=forks(g)
            if not three(g,"X") and not three(g,"O") and len(f)==1: a=next(iter(f)); return {"grid":g,"answer":a,"after":f[a]}
        if kind=="matches":
            eq=[rnd.choice("0123456789"),rnd.choice("+-"),rnd.choice("0123456789"),rnd.choice("0123456789")]; f=fixes(eq)
            true=(int(eq[0])+int(eq[2]) if eq[1]=="+" else int(eq[0])-int(eq[2]))==int(eq[3])
            if len(f)==1 and not true: return {"equation":eq,"move":[list(f[0][0]),list(f[0][1])],"answer":f[0][2]}
        if kind=="doors":
            a=rnd.randrange(3); tc=rnd.choice((1,2)); cl=[[rnd.choice(("in","not")),rnd.randrange(3)] for _ in range(3)]
            n=[sum((k==d)==(t=="in") for t,k in cl) for d in range(3)]
            if n.count(tc)==1 and n[a]==tc and len({tuple(c) for c in cl})==3: return {"answer":a,"true_count":tc,"signs":[{"text":("It is in here" if t=="in" and k==i else "It is not in here" if t=="not" and k==i else f"It is {'' if t=='in' else 'not '}behind door {WORDS[k]}"),"claim":[t,k]} for i,(t,k) in enumerate(cl)]}
        if kind=="chess":
            import chess
            b=chess.Board(None); sq=rnd.sample(range(64),rnd.choice((6,7,8)))
            for q,p in zip(sq,"KkQRppPP"): b.set_piece_at(q,chess.Piece.from_symbol(p))
            if not b.is_valid() or b.is_check(): continue
            m,ch=mates(b.board_fen())
            if len(m)==1 and len(m[0])==4:
                o=[c for c in ch if c[:2]==m[0][:2] and len(c)==4]
                if len(o)>=2: x=[m[0][2:]]+[c[2:] for c in rnd.sample(o,2)]; rnd.shuffle(x); return {"fen":b.board_fen(),"move":m[0],"options":x,"answer":"ABC"[x.index(m[0][2:])]}
def said_(x): return x.get("say") or " ".join(l[1] for l in x["lines"])
def check():
    bad=[]; seen={}; said=[]
    def fresh(n,e):
        B={x["id"]:said_(x) for x in e["beats"]}
        k_=e.get("board") or [json.dumps([e.get(q) for q in ("kind","start","swaps","items","answer","clues","grid","equation","fen","signs")])]
        for key in ("/".join(k_),"/".join(k_[::-1]),B["hook"],e.get("title") or n):
            if seen.get(key,n)!=n: bad.append(f"{n}: repeats {seen[key]}")
            seen[key]=n
        for k in ("hook","gag"):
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
        elif kind=="doors":
            n_=[sum((k==d)==(t=="in") for t,k in (x["claim"] for x in e["signs"])) for d in range(3)]
            if n_.count(e["true_count"])!=1 or n_[e["answer"]]!=e["true_count"]: err("the signs do not point to exactly one door")
        elif kind=="vault":
            if codes(e["clues"])!=[e["answer"]]: err(f"clues allow {codes(e['clues'])[:5]}")
        elif kind=="ttt":
            if three(e["grid"],"X") or three(e["grid"],"O") or {k:sorted(v) for k,v in forks(e["grid"]).items()}!={e["answer"]:sorted(e["after"])}: err("the double threat is wrong or not the only one")
        elif kind=="matches":
            f_=fixes(e["equation"])
            if len(f_)!=1 or [list(f_[0][0]),list(f_[0][1])]!=e["move"]: err("the match puzzle needs exactly one fix")
        elif kind=="memory":
            if len(e["items"])!=9 or len(set(e["items"]+[e["swap"]]))!=10 or not set(e["items"]+[e["swap"]])<=set(ITEMS): err("nine different items and one new one, from the list")
        elif kind=="chess":
            m,ch=mates(e["fen"])
            if m!=[e["move"]] or e["options"]["ABC".index(e["answer"])]!=e["move"][2:]: err(f"mate must be the only one: {m}")
        else: err("unknown kind")
        if [x["id"] for x in e["beats"]]!=IDS: err("beats missing or out of order"); continue
        B={x["id"]:said_(x) for x in e["beats"]}; R_=B["reveal"].lower()
        if kind in NOUN:
            if f"{NOUN[kind]} {WORDS[e['answer']]}" not in R_: err(f"reveal must say '{NOUN[kind]} {WORDS[e['answer']]}'")
            if kind not in("cups","doors","memory"):
                for k in IDS[:4]:
                    if f"{NOUN[kind]} {WORDS[e['answer']]}" in B[k].lower(): err(f"{k} gives the answer away")
        if kind=="drop" and f"column {WORDS[e['threat']]}" not in B["threat"].lower(): err("threat must name the rival's column")
        if n>="005":
            who=CAST[e["look"]["foe"]]; W=0
            for x in e["beats"]:
                if "lines" not in x: err(f"{x['id']} needs lines"); continue
                for l in x["lines"]:
                    W+=len(l[1].split())
                    if l[0] not in CAST.values() and l[0]!="pinky": err(f"unknown speaker {l[0]}")
                    if l[0] not in("pinky",who) and not(len(l)>2 and l[2]): err(f"{l[0]} is off screen, so that line needs a shot")
                    if len(l[1].split())>24: err(f"{x['id']}: a line is over 24 words")
            if not 48<=W<=74: err(f"{W} spoken words, want 48 to 74")
            if len(B["hook"].split())>13: err("hook is over 13 words")
            if not e.get("cover") or max(map(len,e["cover"].split("|")))>16: err("cover needs lines of 16 letters or fewer, split with |")
            if re.search("chapter|part [0-9]",(e["caption"]+e["title"]).lower()): err("every video stands alone: no chapter or part numbers")
            if not any(l[0]!="pinky" for x in e["beats"] if x["id"] in("hook","rules") for l in x["lines"]): err("the rival must speak early")
        if e["beats"][IDS.index("puzzle")]["pad"]!=4.2: err("puzzle pad must be 4.2 for the countdown")
        if n>="005" and "common room arcade dot com" not in B["cta"].lower(): err("call to action must name the site")
        if "commonroomarcade.com" not in e["caption"] or not 10<=len(e["title"])<=90: err("title or caption problem")
        if re.search(BANNED,(" ".join(B.values())+e["title"]+e["caption"]).lower()): err("uses a word the brand avoids")
    E_={p[-8:-5]:json.load(open(p)) for p in glob.glob("episodes/*.json")}; L=lambda n:E_[n].get("look",{})
    for n in sorted(E_):
        if n<"005": continue
        i=int(n); day=[f"{q:03d}" for q in range(i-(i-5)%3,i-(i-5)%3+3)]; day=[q for q in day if q in E_ and q<n]
        for f in ("theme","foe","cam","stake"):
            if f not in L(n): bad.append(f"{n}: look needs {f}")
            if any(L(q).get(f)==L(n).get(f)!="note" for q in day): bad.append(f"{n}: same {f} as another video that day")
        if any(E_[q].get("kind","drop")==E_[n].get("kind","drop") for q in day): bad.append(f"{n}: same kind of puzzle as another video that day")
        for q in range(max(5,i-5),i):
            if f"{q:03d}" in E_ and E_[f"{q:03d}"].get("kind","drop")==E_[n].get("kind","drop"): bad.append(f"{n}: same game as {q:03d}, leave at least five videos between")
        for q in range(max(5,i-6),i):
            q=f"{q:03d}"
            if q in E_ and (L(q).get("theme"),L(q).get("foe"))==(L(n).get("theme"),L(n).get("foe")): bad.append(f"{n}: same set and rival as {q}")
    print("\n".join(bad) or "all episodes pass"); sys.exit(bool(bad))
if sys.argv[1]=="check": check()
kind_=sys.argv[2]; rnd=random.Random(sys.argv[3])      # gen KIND SEED [N]
for _ in range(int(sys.argv[4]) if len(sys.argv)>4 else 5): print(json.dumps(gen(kind_,rnd)))
