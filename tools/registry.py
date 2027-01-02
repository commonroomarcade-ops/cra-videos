"""The record of every video, and everything worked out from it. No AI needed.

sync FILE...      read saved Buffer / vidIQ results (any mix) and update registry.json
plan [DATE]       what to schedule now, as ready-to-use settings; skips anything already posted
missing [DATE]    posts that should be out by now and aren't (for the evening check)
report [DATE]     the morning report on DATE (default yesterday)
insights          what is holding viewers best
verify            (GitHub) check public links open, retrying a few times -> checks.json
feed              (GitHub) calendar.json and CALENDAR.md, for anyone planning around the videos

One writer per file: registry.json is written by `sync`; checks.json, costs.json, calendar.json and CALENDAR.md by the GitHub workflows.
States: scripted > rendered > ready (passed the checks, file published) > scheduled > published (the service says so) > verified (link opened, or the platform itself reported views)."""
import datetime as D,glob,json,os,statistics as S,sys,time,urllib.parse,urllib.request
from zoneinfo import ZoneInfo
UK=ZoneInfo("Europe/London"); FIRST=301; PER=5; AHEAD=2; QUEUE=10      # Buffer's free plan holds 10 waiting posts per channel
PF=("tiktok","instagram","facebook","youtube"); NAMES={"tiktok":"TikTok","instagram":"Instagram","facebook":"Facebook","youtube":"YouTube"}
SLOT={"youtube":("12:00","15:00","17:30","19:30","21:00"),"tiktok":("12:10","15:10","17:40","19:40","21:10"),"instagram":("12:25","15:25","17:55","19:55","21:25"),"facebook":("12:40","15:40","18:10","20:10","21:40")}
CH={"tiktok":"6b338d00ff36e1dda226dd5f","instagram":"6b339bdeff36e1dda227ac70","facebook":"6b33f81cff36e1dda22e6757"}; YT="UCF-vS6oZHbCA4_LnSRCG6oQ"
FILE="https://github.com/commonroomarcade-ops/cra-videos/releases/download/ep-{0}/{0}.mp4"
PLACE={"window":"the window table","gate":"the garden wall","stove":"the stove","shelf":"the bookcase"}
CAST={"pinky":"Pinky","tock":"Tock","crumbs":"Crumbs","admiral":"The Admiral","prickle":"Prickle","steam":"Madame Steam","frost":"Mr Frost","king":"The Grey King","mitten":"Mitten","pip":"Pip"}
def rd(p,d=None): return json.load(open(p)) if os.path.exists(p) else ({} if d is None else d)
def wr(p,x): open(p,"w").write(json.dumps(x,indent=1,ensure_ascii=False)+"\n")
now=lambda: D.datetime.fromisoformat(os.environ["CRA_NOW"]) if "CRA_NOW" in os.environ else D.datetime.now(UK)
EPS={p[-8:-5]:json.load(open(p)) for p in sorted(glob.glob("episodes/*.json"))}
_h=rd("handover.json"); HAND=_h.get("dot_from"); DOT=_h.get("platforms",[]); PAUSED=bool(_h.get("paused")); START=D.date.fromisoformat(_h["start"]); YTB=_h.get("youtube_buffer_channel"); CH.update({"youtube":YTB} if YTB else {}); LINKS=rd("links.json"); CHECKS=rd("checks.json"); COSTS=rd("costs.json",[])
day=lambda n: START+D.timedelta((int(n)-FIRST)//PER) if int(n)>=FIRST else D.date(2026,12,29)
of=lambda d: [n for n in EPS if int(n)>=FIRST and day(n)==d]
who=lambda n: list(dict.fromkeys(CAST[c] for q in EPS[n]["scenes"] for c in q["cast"]))
kind=lambda n: EPS[n]["scenes"][0]["set"]
line=lambda n: EPS[n]["caption"].split("\n")[0].strip()
def when(s): return D.datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(UK) if s else None
def due(n,pf): h,m=SLOT[pf][(int(n)-FIRST)%PER].split(":"); return D.datetime.combine(day(n),D.time(int(h),int(m)),UK)
def caption(n,pf):
    c=EPS[n]["caption"]; return c.replace("commonroomarcade.com",LINKS["home"]) if pf=="facebook" else c
def cover_ms(n): return EPS[n].get("cover_ms") or CHECKS.get(n,{}).get("cover_ms",1400)      # the moment shown as the still picture where only a frame can be chosen
def owner(n,k): return "dot" if HAND and k in DOT and str(day(n))>=HAND else "claude"      # exactly one publisher per video on each platform
def wanted(n,k): return k!="youtube" or bool(YTB) or day(n)==START or (int(n)-FIRST)%PER in(0,2,3)      # vidIQ allows three uploads a day, so two of them carry two films each
def double(n):
    """The film that shares a Short with this one on YouTube, if there is one."""
    m=str(int(n)+1); return m if not YTB and day(n)>START and (int(n)-FIRST)%PER in(0,3) and m in EPS else None
def yt_text(n): m=double(n); return caption(n,"youtube") if not m else f"Puzzle 1: {line(n)}\n\nPuzzle 2: {line(m)}\n\nPlay more puzzles: commonroomarcade.com\n\n#puzzle #brainteaser #animation #shorts"
def yt_title(n): m=double(n); return EPS[n]["title"] if not m else ("Can you solve both? "+EPS[n]["title"])[:100]
def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)
    elif isinstance(x,str) and x[:1] in "[{":
        try: yield from walk(json.loads(x))
        except ValueError: pass
def posts(r,n): return r.setdefault(n,{}).setdefault("posts",{})
def sync(files,r):
    byline={**{line(n):n for n in EPS},**{"Puzzle 1: "+line(n):n for n in EPS}}; byid={p.get("post_id"):(n,k) for n,e in r.items() for k,p in e.get("posts",{}).items()}; byyt={p["url"][-11:]:n for n,e in r.items() for k,p in e.get("posts",{}).items() if k=="youtube" and p.get("url")}
    seen=set(); odd=[]
    def put(n,k,pid,**f):
        p=posts(r,n).get(k)
        if p and p.get("post_id") not in(None,pid) and p.get("state")!="failed":
            if f.get("state")!="failed": odd.append(f"{n} looks posted twice on {NAMES[k]}: {p['post_id']} and {pid}")
            return
        q=posts(r,n).setdefault(k,{}); q.update({a:b for a,b in f.items() if b is not None}); q["post_id"]=pid; seen.add((n,k))
    def stats(n,k,v,at):
        p=posts(r,n).setdefault(k,{}); p["stats"]={**p.get("stats",{}),**v,"at":at}
        t=when(p.get("sent") or p.get("due"))
        if t and "early" not in p and at and D.timedelta(hours=36)<=when(at)-t<=D.timedelta(hours=72): p["early"]=dict(p["stats"])      # same age for every video, so comparisons are fair
    for f in files:
        x=json.load(open(f))
        for d in walk(x):
            if isinstance(d.get("dot_stats"),dict):      # numbers Dot leaves on issue 6 of the website repo
                for i,v in d["dot_stats"].items():
                    n=i[-3:]
                    for k,x in (v.items() if n in EPS and isinstance(v,dict) else ()):
                        if k in DOT and isinstance(x,dict) and isinstance(x.get("views"),int): q=posts(r,n).setdefault(k,{}); q.setdefault("state","published"); q.update({"url":x["url"]} if str(x.get("url","")).startswith("https://") else {}); stats(n,k,{b:int(x.get(b,0) or 0) for b in("views","likes","comments","shares")},now().astimezone(D.timezone.utc).isoformat(timespec="seconds"))
                continue
            if d.get("channelService") in CH and d.get("id") and "status" in d and (d.get("via","buffer")=="buffer" or (d.get("text") or "").split("\n")[0].strip() in byline):
                n=byline.get((d.get("text") or "").split("\n")[0].strip()); k=d["channelService"]
                if d["id"] in byid: n,_=byid[d["id"]]
                if not n: continue
                put(n,k,d["id"],due=d.get("dueAt"),sent=d.get("sentAt"),url=d.get("externalLink"),state={"sent":"published","error":"failed"}.get(d["status"],"scheduled"),error=str(d["error"]) if d.get("error") else None)
                m={a["type"]:a["value"] for a in d.get("metrics") or []}; at=d.get("metricsUpdatedAt")
                if d.get("sentAt") and at and at>d["sentAt"] and m: stats(n,k,{"views":m.get("views",m.get("impressions",0)),"likes":m.get("reactions",0),"comments":m.get("comments",0),"shares":m.get("shares",0),**({"saves":m["saves"]} if "saves" in m else {}),**({"watch":m["averageTimeWatched"]} if m.get("averageTimeWatched") else {})},at)
            elif d.get("platform")=="YOUTUBE" and d.get("publicationId"):
                n=byline.get((d.get("text") or "").split("\n")[0].strip())
                if n: put(n,"youtube",d["publicationId"],url=d.get("postUrl"),state={"failed":"failed","cancelled":"failed"}.get(d["status"],"scheduled"),error=d.get("failureReason")); byyt.update({d["platformPostId"]:n} if d.get("platformPostId") else {})
            elif "columnHeaders" in d and d.get("rows"):
                h=[c["name"] for c in d["columnHeaders"]]
                for row in d["rows"]:
                    v=dict(zip(h,row)); n=byyt.get(v.get("video"))
                    if n: stats(n,"youtube",{a:v[b] for a,b in (("views","views"),("likes","likes"),("comments","comments"),("shares","shares"),("watch","averageViewDuration"),("held","averageViewPercentage"),("subs","subscribersGained")) if b in v},d["endDate"]+"T23:59:00Z")
            else:
                i=d.get("videoId") or d.get("id") or d.get("video_id"); v=d.get("viewCount",d.get("views",(d.get("statistics") or {}).get("viewCount") if isinstance(d.get("statistics"),dict) else None))
                if i in byyt and v is not None: s=d.get("statistics") or d; stats(byyt[i],"youtube",{"views":int(v),"likes":int(s.get("likeCount",s.get("likes",0)) or 0),"comments":int(s.get("commentCount",s.get("comments",0)) or 0)},now().astimezone(D.timezone.utc).isoformat(timespec="seconds"))
    for n in EPS:
        e=r.setdefault(n,{}); c=CHECKS.get(n,{}); done=[x for x in COSTS if x["ep"]==n]; good=[x for x in done if not x.get("failed")]
        e.update(id=f"CRA-V{n}",title=EPS[n]["title"],format="Leave the Light On",puzzle=EPS[n]["puzzle"]["kind"],answer=EPS[n]["puzzle"]["answer"],place=kind(n),cast=who(n),day=str(day(n)))
        if done: e["render"]={"tries":len(done),"cost_usd":round(sum(x["cost"] for x in done),3),"minutes":(good or done)[-1]["mins"],"quality":(good or done)[-1]["q"]}
        if c.get("file"): e["file"]=FILE.format(n)
        if c.get("secs"): e["seconds"]=c["secs"]
        e["state"]="ready" if c.get("file") and c.get("ok") else "rejected by checks" if c.get("ok") is False else "rendered" if good else "scripted"
        if EPS[n].get("exp"): e["exp"]=EPS[n]["exp"]
        if "posts" in e and not e["posts"]: del e["posts"]
    r=dict(sorted(r.items())); wr("registry.json",r); print(f"updated {len(seen)} posts"); print("\n".join("PROBLEM "+o for o in odd)); return r
def state(n,k,p):
    """What is true right now, including time passing since the last sync."""
    if not p: return None
    t=when(p.get("due")) or due(n,k)
    if p["state"]=="failed": return "failed"
    if (p.get("stats") or {}).get("views") or CHECKS.get(n,{}).get("links",{}).get(k): return "verified"
    if p["state"]=="published" or (k=="youtube" and now()>t and p.get("url")): return "published"
    return "scheduled"
def plan(d,r):
    if PAUSED: print("[]\nNOTE publishing is paused: post nothing"); return [],[]
    out=[]; hold=[]; last={}; waiting={k:sum(1 for n,e in r.items() for q,p in e.get("posts",{}).items() if q==k and state(n,q,p)=="scheduled") for k in PF}
    for i in range(AHEAD):
        x=d+D.timedelta(i)
        for n in of(x):
            if r.get(n,{}).get("state")!="ready": hold.append(f"{n} ({x}) is {r.get(n,{}).get('state','missing')}, not ready to post"); continue
            for k in PF:
                if owner(n,k)=="dot": continue
                p=r[n].get("posts",{}).get(k)
                if p and p["state"]!="failed": last[k]=when(p.get("due")) or due(n,k); continue
                if not wanted(n,k) or (k=="youtube" and not YTB and sum(a["platform"]=="youtube" for a in out)>=3): continue      # vidIQ allows 3 uploads a day
                if k in CH and waiting[k]>=QUEUE: hold.append(f"{n} on {NAMES[k]} waits for tomorrow: queue full"); continue
                t=due(n,k)
                t=max(t,now()+D.timedelta(minutes=20))      # running late: spread out what is left
                if k in last and t-last[k]<D.timedelta(minutes=90): t=last[k]+D.timedelta(minutes=90)
                if t.date()!=x or (t.hour,t.minute)>(23,30): hold.append(f"{n} on {NAMES[k]}: too late for {x}"); continue
                last[k]=t
                a={"episode":n,"platform":k,"at":t.isoformat(timespec="minutes"),"title":EPS[n]["title"],"text":caption(n,k),"video":FILE.format(n)}
                if k=="youtube" and double(n):
                    if not CHECKS.get(n,{}).get("double"): hold.append(f"{n} on YouTube: the double with {double(n)} isn't made yet"); continue
                    a.update(title=yt_title(n),text=yt_text(n),video=FILE.format(n).replace(f"/{n}.mp4",f"/{n}-{double(n)}.mp4"))
                if k=="youtube" and not YTB: a.update(account=YT,privacyStatus="public",categoryId="1",containsSyntheticMedia=True)
                else: a.update(channelId=CH[k],mode="customScheduled",schedulingType="automatic",thumbnailOffset=cover_ms(n),metadata={"youtube":{"youtube":{"type":"short","title":EPS[n]["title"],"categoryId":"1","privacy":"public","madeForKids":False,"isAiGenerated":True}},"tiktok":{"tiktok":{"isAiGenerated":True,"isBrandOrganic":True}},"instagram":{"instagram":{"type":"reel","shouldShareToFeed":True,"isAiGenerated":True}},"facebook":{"facebook":{"type":"reel"}}}[k])
                out.append(a); waiting[k]+=1
    print(json.dumps(out,indent=1,ensure_ascii=False)); print("\n".join("NOTE "+h for h in hold))
    if not hold and not out: print("NOTE everything is already scheduled")
    return out,hold
def missing(d,r):
    m=[f"{n} on {NAMES[k]}: {state(n,k,r.get(n,{}).get('posts',{}).get(k)) or 'never scheduled'}" for n in of(d) for k in PF if wanted(n,k) and due(n,k)+D.timedelta(minutes=30)<now() and state(n,k,r.get(n,{}).get("posts",{}).get(k)) not in("published","verified")]
    left=sum(due(n,k)+D.timedelta(minutes=30)>=now() for n in of(d) for k in PF if wanted(n,k))
    print("\n".join(m) or ("Nothing was due." if not of(d) else f"Everything due so far is out, {left} posts still to come today." if left else f"All {len(of(d))} videos went out on all 4 platforms on {d:%-d %B}.")); return m
def money(d):
    m=[x for x in COSTS if x["day"].startswith(d.isoformat()[:7])]; return sum(x["cost"] for x in m),len(m)
def report(d,r):
    m=[(n,k) for n in of(d) for k in PF if wanted(n,k) and state(n,k,r[n].get("posts",{}).get(k)) not in("published","verified")]
    print(f"**{f'All {len(of(d))} videos went out on all 4 platforms' if not m else str(len(m))+' posts are missing: '+', '.join(f'{n} {NAMES[k]}' for n,k in m)}** ({d:%-d %B})\n\n| Video | "+" | ".join(NAMES[k] for k in PF)+" | Render | Cost |\n|---|"+"---|"*6)
    for n in of(d) or [q for q in r if day(q)==d]:
        c=[]
        for k in PF:
            p=r[n].get("posts",{}).get(k) or {}; s=p.get("stats"); c.append((f"[{s['views']} views, {s['likes']} likes, {s['comments']} comments]" if s else "[not in yet]")+f"({p['url']})" if p.get("url") else (f"{s['views']} views" if s else state(n,k,p) or ("missing" if wanted(n,k) else "with the film above")))
        x=r[n].get("render",{}); print(f"| {r[n]['title']} | "+" | ".join(c)+f" | {x.get('minutes','?')} min | ${x.get('cost_usd',0):.2f} |")
    T={k:sum((e.get("posts",{}).get(k,{}).get("stats") or {}).get("views",0) for e in r.values()) for k in PF}; best=max(r,key=lambda n:sum((p.get("stats") or {}).get("views",0) for p in r[n].get("posts",{}).values()))
    print(f"\nTotal views so far: {sum(T.values())} ("+", ".join(f"{NAMES[k]} {v}" for k,v in T.items())+f"). Best video: {r[best]['title']}.")
    s,c=money(now().date()); dd=now().day; print(f"Credit used this month: ${s:.2f} of $30 (estimate, {c} renders)."+(f" WARNING on course for ${s/dd*31:.0f}." if dd>4 and s/dd*31>28 else ""))
    f=[x for x in COSTS if x.get("failed") and x["day"]>=str(d)]; [print(f"Render problem: {x['ep']} {x['failed']}") for x in f]
    t=now().date(); print("Out today: "+"; ".join(f"{r[n]['title']} ({', '.join(NAMES[k] for k in PF if (r[n].get('posts',{}).get(k) or {}).get('state')) or 'not scheduled'})" for n in of(t)))
    print(f"Videos ready after today: {sum(1 for n in r if day(n)>t and r[n]['state']=='ready')}. Scripts written after today: {sum(1 for n in EPS if day(n)>t)}.")
def insights(r):
    rows=[]
    for n,e in r.items():
        for k,p in e.get("posts",{}).items():
            s=p.get("early") or p.get("stats")
            if s and s.get("views",0)>=20: rows.append((k,n,s))
    print("Views 36 to 72 hours after posting where available, compared with the usual video on the same platform.")
    for label,key in (("puzzle",lambda n:EPS[n]["puzzle"]["kind"]),("lead",lambda n:who(n)[0]),("place",kind),("tone",lambda n:EPS[n].get("tone")),("time slot",lambda n:SLOT["youtube"][(int(n)-FIRST)%PER]),("experiment",lambda n:(EPS[n].get("exp") or {}).get("arm") and f"{EPS[n]['exp']['name']}: {EPS[n]['exp']['arm']}")):
        g={}
        for k,n,s in rows:
            med=S.median(x["views"] for q,_,x in rows if q==k); w=[x["watch"] for q,_,x in rows if q==k and x.get("watch")]
            if key(n): g.setdefault(key(n),{}).setdefault(n,[]).append((s["views"]/med,s["watch"]/S.median(w) if s.get("watch") and w else None))
        print(f"\nBy {label}:")
        for q,v in sorted(g.items(),key=lambda x:-S.mean(S.mean(a for a,_ in y) for y in x[1].values())):
            w=[S.mean(b for _,b in y if b) for y in v.values() if any(b for _,b in y)]; print(f"  {q}: {len(v)} videos, views x{S.mean(S.mean(a for a,_ in y) for y in v.values()):.2f}"+(f", watch time x{S.mean(w):.2f}" if w else "")+("" if len(v)>=6 else "  (too few to act on)"))
    tot=[(e["render"]["cost_usd"],sum((p.get("stats") or {}).get("views",0) for p in e.get("posts",{}).values())) for e in r.values() if e.get("render") and any(p.get("stats") for p in e.get("posts",{}).values())]
    if sum(v for _,v in tot): print(f"\nRender cost per 1,000 views: ${1000*sum(c for c,_ in tot)/sum(v for _,v in tot):.2f}")
def verify(r):
    for n,e in r.items():
        for k,base in (("youtube","https://www.youtube.com/oembed?format=json&url="),("tiktok","https://www.tiktok.com/oembed?url=")):
            p=e.get("posts",{}).get(k) or {}; have=CHECKS.setdefault(n,{}).setdefault("links",{})
            if not p.get("url") or have.get(k) or (when(p.get("due")) or due(n,k))>now(): continue
            for wait in (2,10,30,0):
                try:
                    j=json.load(urllib.request.urlopen(urllib.request.Request(base+urllib.parse.quote(p["url"].replace("//tiktok.com","//www.tiktok.com"),safe=""),headers={"User-Agent":"cra-videos link check"}),timeout=20)); have[k]=now().isoformat(timespec="minutes"); print("opened",n,k,j.get("title","")[:50]); break
                except urllib.error.HTTPError as x:
                    if x.code in(400,401,403,404) or not wait: print("NOT PUBLIC",n,k,x.code); break
                    time.sleep(wait)
                except Exception as x:
                    if not wait: print("could not check",n,k,type(x).__name__)
                    time.sleep(wait)
    wr("checks.json",{n:{a:b for a,b in c.items() if b!={}} for n,c in sorted(CHECKS.items())})
def feed(r):
    t=now().date(); it=[]
    for n in EPS:
        if not t-D.timedelta(2)<=day(n)<=t+D.timedelta(7) or int(n)<FIRST: continue
        ps=r.get(n,{}).get("posts",{})
        it.append({"id":f"CRA-V{n}","date":str(day(n)),"title":EPS[n]["title"],"teaser":line(n),"characters":who(n),"setting":PLACE.get(kind(n),kind(n)),"video":r.get(n,{}).get("state","scripted"),
          "posts":{k:{"time":(when((ps.get(k) or {}).get("due")) or due(n,k)).strftime("%H:%M"),"state":state(n,k,ps.get(k)) or "planned",**({"url":ps[k]["url"]} if (ps.get(k) or {}).get("url") and state(n,k,ps[k])!="scheduled" else {})} for k in PF if wanted(n,k)}})
    wr("calendar.json",{"about":"Common Room Arcade video calendar. Read only. Times are UK time.","for":"Dot and anyone else planning CRA posts","rules":["These five videos are the only CRA posts each day. Nothing else is posted on any platform.","Never give away a later video or the ending of the story."],"videos":it})
    pub=[]
    for n in EPS:
        if int(n)<FIRST or day(n)<t or not CHECKS.get(n,{}).get("file") or not CHECKS[n].get("ok"): continue
        ps=r.get(n,{}).get("posts",{})
        mine=[k for k in PF if owner(n,k)=="dot"]; show=mine or PF
        pub.append({"id":f"CRA-V{n}","publisher":"on hold" if PAUSED else "dot" if mine else "claude","date":str(day(n)),"title":EPS[n]["title"],"video":FILE.format(n),"cover":FILE.format(n).replace(".mp4",".cover.jpg"),"seconds":CHECKS[n].get("secs"),
          **({"handled_by_claude":[k for k in PF if k not in mine]} if mine else {}),
          "posts":{k:{"at":(when((ps.get(k) or {}).get("due")) or due(n,k)).isoformat(timespec="minutes"),"state":state(n,k,ps.get(k)) or "to do","text":caption(n,k)} for k in show}})
    wr("publish.json",{"about":"Finished Common Room Arcade videos, ready to publish. Read only. Made automatically.","updated":now().isoformat(timespec="minutes"),"paused":PAUSED,"dot_from":HAND,"dot_platforms":DOT,
      "rules":["Only publish a video where publisher is dot, and only on the platforms listed under its posts. Leave platforms in handled_by_claude alone.","Publish each id once per platform. Check the live account for the same caption first.","Use the video, cover, title, text and time as given. The same five videos go on every platform every day.","Post nothing else: no carousels, stories, 2D shorts or extra videos.","If paused is true, publish nothing."],
      "settings":{"youtube":"Short, public, category 1 (Film and Animation), not made for kids, altered or synthetic content: yes, channel @playcommonarcade","tiktok":"AI-generated content: on, disclose your own brand: on","instagram":"Reel, share to feed: on, AI label: on","facebook":"Reel, on the Common Room Arcade Page"},"videos":pub})
    o=["# Video calendar","","Made automatically from the registry. Times are UK time. For machines: [calendar.json](calendar.json).",""]
    for d in sorted({x["date"] for x in it}): 
        o+=[f"## {D.date.fromisoformat(d):%A %-d %B}","","| Video | Place | With | "+" | ".join(NAMES[k] for k in PF)+" |","|---|---|---|"+"---|"*4]
        for x in it:
            if x["date"]==d: o.append(f"| {x['title']} | {x['setting']} | {', '.join(x['characters'])} | "+" | ".join("with the film above" if not q else f"[{q['time']} {q['state']}]({q['url']})" if q.get("url") else f"{q['time']} {q['state']}" for q in (x["posts"].get(k) for k in PF))+" |")
        o.append("")
    o+=["Nothing else is posted on any CRA page."]; open("CALENDAR.md","w").write("\n".join(o)+"\n")
if __name__=="__main__":
    c,a=(sys.argv+["help"])[1],sys.argv[2:]; r=rd("registry.json"); d=lambda x: D.date.fromisoformat(a[0]) if a else x
    if c=="sync": sync(a,r)
    elif c=="plan": plan(d(now().date()),r)
    elif c=="missing": missing(d(now().date()),r)
    elif c=="report": report(d(now().date()-D.timedelta(1)),r)
    elif c in("insights","verify","feed"): globals()[c](r)
    else: print(__doc__)
