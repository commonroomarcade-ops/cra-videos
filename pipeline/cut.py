"""cut.py : joins the pictures and the sound. Adds slow smooth camera moves, captions, film grain and the last card, then makes the cover."""
import glob,json,subprocess,cv2,numpy as np,math,itertools,re,os
T=json.load(open("build/timing.json")); FPS=T["fps"]; OUTF=24; W,H=1080,1920; SH=T["shots"]; DUR=T["secs"]
END=next(s for s in SH if s.get("end") is True) if any(s.get("end") is True for s in SH) else SH[-1]
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
# captions: a short phrase at a time, plain and quiet, like a film
E=[]; TOP=T.get("puzzle",{}).get("kind") not in("tiles",None)
for i,s in enumerate(SH):
    for j,l in enumerate(s["lines"]):
        ph=[]
        for sent in re.split(r"(?<=[.?!]) ",l["text"]):      # each sentence in even pieces, never one word left over
            w=sent.split(); k=math.ceil(len(sent)/25); best=None
            for c in itertools.combinations(range(1,len(w)),k-1):
                P=[w[a:b] for a,b in zip((0,)+c,c+(len(w),))]; cost=max(len(" ".join(p)) for p in P)-sum(4 for p in P[:-1] if p[-1][-1] in ",;:")
                if best is None or cost<best[0]: best=(cost,P)
            ph+=best[1]
        tot=sum(len(" ".join(p))+3 for p in ph); t=l["start"]
        for k,p in enumerate(ph):
            d=(l["end"]-l["start"])*(len(" ".join(p))+3)/tot; stop=t+d if k<len(ph)-1 else min(l["end"]+.35,s["lines"][j+1]["start"] if j+1<len(s["lines"]) else s["end"]); E.append(f"Dialogue: 0,{ts(t)},{ts(stop)},C,,0,0,0,,{{\\fad(70,60){chr(92)+'an8'+chr(92)+'pos(540,330)' if TOP and s['cam']=='puzzle' else ''}}}{' '.join(p)}"); t+=d
for s in SH:      # time to think: a big countdown and what to write
    if s.get("count"):
        k=s["count"]; z=s["end"]-k; E.append(f"Dialogue: 1,{ts(s['start']+.1)},{ts(s['end'])},Q,,0,0,0,,{{\\fad(150,80){chr(92)+'an8'+chr(92)+'pos(540,330)' if TOP else ''}}}{T['ask']}")
        for q in range(k): E.append(f"Dialogue: 2,{ts(z+q)},{ts(z+q+1)},K,,0,0,0,,{{\\fscx135\\fscy135\\t(0,180,\\fscx100\\fscy100)\\fad(0,90)}}{k-q}")
last=END["lines"][-1]["end"] if END["lines"] else END["start"]; a=END["start"]+.25
E+=[f"Dialogue: 1,{ts(a)},{ts(DUR)},N,,0,0,0,,{{\\fad(600,250)}}Common Room Arcade",f"Dialogue: 1,{ts(a+.3)},{ts(DUR)},U,,0,0,0,,{{\\fad(600,250)}}commonroomarcade.com"]
open("build/words.ass","w").write(f"""[Script Info]
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: C,Atkinson Hyperlegible,78,&H00FFFFFF,&H003B2436,&H70141018,-1,1,7,2,2,90,110,470
Style: Q,Atkinson Hyperlegible,74,&H003A2130,&H00D9F1FF,&H00D9F1FF,-1,3,18,0,2,60,60,560
Style: K,Atkinson Hyperlegible,210,&H00FFFFFF,&H004A2747,&H70141018,-1,1,11,4,2,60,60,290
Style: N,Atkinson Hyperlegible,86,&H00F4F8FF,&H40141018,&H70141018,-1,1,4,3,8,60,60,372
Style: U,Atkinson Hyperlegible,54,&H00A9D3FF,&H40141018,&H70141018,-1,1,4,2,8,60,60,484
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+"\n".join(E)+"\n")
GRADE="split[v][g];[g]scale=270:480,gblur=sigma=10,eq=brightness=-.16:contrast=1.35,scale=1080:1920,format=gbrp[g];[v]format=gbrp[w];[w][g]blend=all_mode=screen:all_opacity=.1,format=yuv420p,eq=contrast=1.05:saturation=1.16,unsharp=5:5:.35:3:3:0,vignette=angle=PI/14"
MADE={int(k):v for p in glob.glob("build/frames/made_*.json") for k,v in json.load(open(p)).items()}; KEEP={}
def picture(f):
    """The finished picture for a moment: drawn whole, or the moving part laid over the first picture of its shot with a soft edge."""
    m=MADE.get(f,{}); f=m.get("same",f); m=MADE.get(f,{})
    if f in KEEP: return KEEP[f]
    im=cv2.imread(f"build/frames/{f:05d}.jpg")
    if "on" in m:
        bg=picture(m["on"]).copy(); x,y=m["at"]; h,w=im.shape[:2]; H_,W_=bg.shape[:2]; e=28; ramp=lambda n,lo,hi: np.minimum(np.clip(np.arange(n)/e,0,1) if lo else 1,np.clip((n-1-np.arange(n))/e,0,1) if hi else 1)*np.ones(n)
        k=(ramp(h,y>0,y+h<H_)[:,None]*ramp(w,x>0,x+w<W_)[None,:])[...,None]; bg[y:y+h,x:x+w]=(bg[y:y+h,x:x+w]*(1-k)+im*k+.5).astype(np.uint8); im=bg
    for q in [q for q in KEEP if q<f-90]: del KEEP[q]
    KEEP[f]=im; return im
def frame(f,u,mv):
    im=picture(f); h,w=im.shape[:2]; z,dx,dy={"in":(1+.045*u,0,0),"out":(1.055-.055*u,0,0),"left":(1.05,24-48*u,0),"right":(1.05,-24+48*u,0),"up":(1.05,0,30-60*u),"still":(1.0,0,0)}[mv]; z*=W/w; return cv2.warpAffine(im,np.float32([[z,0,W/2-z*w/2+dx],[0,z,H/2-z*h*.5+dy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
if __name__=="__main__":
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(OUTF),"-i","-","-i","build/mix.wav","-filter_complex",f"[0]{GRADE},ass=build/words.ass:fontsdir=build[o]","-map","[o]","-map","1:a","-c:v","libx264","-preset","slow" if not os.environ.get("DRAFT") else "veryfast","-crf","19","-maxrate","9M","-bufsize","18M","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-af","loudnorm=I=-15:TP=-1.5:LRA=13","-ar","48000","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","build/reel.mp4"],stdin=subprocess.PIPE)
    n=round(DUR*OUTF)
    for k in range(n):
        t=k/OUTF+1e-6; s=next((s for s in SH if s["start"]<=t<s["end"]),SH[-1]); u=(t-s["start"])/(s["end"]-s["start"]); f=min(T["frames"]-1,int(t*FPS)); im=frame(f,u,s.get("move","in"))
        if k>n-9: im=(im*((n-k)/9)).astype(np.uint8)
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0,"cutting failed"
    L=T["cover"].split("|"); i=T.get("cover_shot",0); s=SH[i]; f=T.get("cover_at"); f=round((s["start"]+(s["end"]-s["start"])*.5 if f is None else f)*FPS); f=min((q for q in range(round(s["start"]*FPS),round(s["end"]*FPS)) if not MADE.get(MADE.get(q,{}).get("same",q),{}).get("shut")),key=lambda q:abs(q-f),default=f); c_=next((q for q in SH if q.get("count")),s); json.dump({"cover_ms":round(c_["start"]*1000+900),"end_at":SH[-1]["start"]},open("build/cover.json","w")); cv2.imwrite("build/c.png",frame(f,.5,"in")); big=min(170,int(1500/max(map(len,L)))); y=330 if TOP and s["cam"]=="puzzle" else 210; F=[GRADE.replace("split","[0]split",1)]
    for j,x in enumerate(L): open(f"build/v{j}.txt","w").write(x); F.append(f"drawtext=fontfile=build/font.ttf:textfile=build/v{j}.txt:expansion=none:fontsize={big}:fontcolor=0xFFF8EC:shadowcolor=0x14101899:shadowx=0:shadowy=6:borderw=4:bordercolor=0x14101855:x=(w-tw)/2:y={y+j*int(big*1.12)}")
    subprocess.run(["ffmpeg","-y","-v","error","-i","build/c.png","-filter_complex",",".join(F),"-frames:v","1","-q:v","2","build/cover.jpg"],check=True)
