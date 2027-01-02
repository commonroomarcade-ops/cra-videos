"""film.py SCENE_NUMBER OUT_DIR [PICTURES...] : builds one scene of build/timing.json and draws its pictures, 12 a second, the way stop motion is shot."""
import sys,os,time; TB=time.time(); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sets import *
A=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
SCN,OUT=int(A[0]),A[1]; PART=[int(x) for x in A[2][1:].split('/')] if A[2:] and A[2][0]=='p' else None; ONLY=[] if PART else [int(x) for x in A[2:]]
T=json.load(open("build/timing.json")); FPS=T["fps"]; sc=T["scenes"][SCN]; SHOTS=[(i,s) for i,s in enumerate(T["shots"]) if s.get("scene",0)==SCN]
rr=random.Random(int("".join(c for c in T["ep"] if c.isdigit()) or 0)*10+SCN); TM=TIMES[sc["time"]]; META=SETS[sc["set"]](sc,TM,rr)
W=Weather(sc.get("weather","clear"),sc["set"]!="gate")
if sc["set"]=="gate": pass
CAST={n:MAKE[n]() for n in sc["cast"]}
S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True; bg=S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=TM[5]+(1,); bg.inputs[1].default_value=.16*TM[6]
# ---- acting: every value is a track of moves, and each shot starts from where its own list of actions puts it
class Track(list):
    def at(s,t,d):
        v=d
        for a,b,to in s:
            if t>=b: v=to
            elif t>a: u=(t-a)/(b-a); u=u*u*(3-2*u); v=tuple(p+(q-p)*u for p,q in zip(v,to)) if isinstance(v,tuple) else v+(to-v)*u
            else: break
        return v
def hhmm(s): h,m=map(int,s.split(":")); return (h%12)*60+m
def plan(s,n):
    c=sc["cast"][n]; x,y=c["at"][:2]; z=(c["at"][2] if len(c["at"])>2 else 0)+(.0 if not c.get("post") else .0); others=[q["at"][0] for k,q in sc["cast"].items() if k!=n]; side=(1 if sum(others)/len(others)>x else -1) if others else 0
    d={"pos":(float(x),float(y),float(z)),"turn":float(c.get("turn",side*(58 if n=="pinky" else 20))),"pitch":0.,"roll":0.,"sq":1.,"look":float(side*.35),"lid":0.,"clock":float(hhmm(sc.get("clock","4:56"))),"lamp":float(sc.get("lamp",1)),"wave":0.,"swirl":0.}
    K={k:Track() for k in d}; ev=[]; mood=[(-9,c.get("mood","calm"))]; t0=s["start"]
    for a in sorted(s.get("acts",[]),key=lambda a:a[2]):
        if a[0]!=n: continue
        k,t=a[1],t0+a[2]; v=a[3] if len(a)>3 else 1; dur=a[4] if len(a)>4 else None
        if k=="mood": mood.append((t,v))
        elif k in("turn","pitch","roll","look","lid"): K[k].append((t,t+(dur or (.25 if a[2]>0 else 0))+1e-6,float(v)))
        elif k=="at": K["pos"].append((t-1,t-.5,tuple(map(float,v+[z] if len(v)<3 else v))))
        elif k in("walk","jump"): q=tuple(map(float,v if len(v)>2 else v+[z])); K["pos"].append((t,t+(dur or 1),q)); ev.append((k,t,t+(dur or 1)))
        elif k=="clock": K["clock"].append((t,t+(dur or 0)+1e-6,float(hhmm(v))))
        else: ev.append((k,t,t+(dur or {"wave":v,"hop":.6,"shiver":1.5,"swirl":4,"tear":3,"puff":2.5,"nod":.9,"shake":.9,"bloom":1.5}.get(k,1))))
    return d,K,ev,mood
LINES=[l for s in T["shots"] for l in s["lines"]]; PUFF=[ball((0,0,-50),.2,mat("FFFFFF",1,emit=.35),seg=14) for _ in range(7)]; TEAR=ball((0,0,-50),.045,clear("E8F4FF",1.0,.9),(1,.7,1.3),16)
def pose(n,P,t,f):
    c=CAST[n]; d,K,ev,mood=P; g=lambda k:K[k].at(t,d[k]); x,y,z=g("pos"); h=(f//2*2)/FPS; jr=random.Random(f//2*7+sum(map(ord,n))); j=lambda s_: jr.uniform(-s_,s_)
    turn,pitch,roll,look=g("turn"),g("pitch"),g("roll"),g("look"); sq=1+.008*math.sin(h*2.1+len(n)); wave=0
    for k,a,b in ev:
        if not a<=t<=b: continue
        u=(t-a)/(b-a)
        if k=="walk": q=abs(math.sin(u*PI*max(2,round((b-a)*2.6)))); z+=.2*q; roll+=7*math.sin(u*PI*max(2,round((b-a)*2.6))); sq+=.05*q-.03*(1-q)
        elif k=="jump": z+=1.3*math.sin(PI*u); sq+=.1*math.sin(PI*u)-(.12 if u>.9 or u<.1 else 0)
        elif k=="hop": q=abs(math.sin(u*2*PI)); z+=.22*q; sq+=.07*q-.05*(1-q)
        elif k=="wave": roll+=13*math.sin((t-a)*7.5); wave=1
        elif k=="shiver": x+=.02*(-1)**f; roll+=1.2*(-1)**f
        elif k=="nod": pitch+=9*math.sin(u*2*PI)**2
        elif k=="shake": turn+=13*math.sin(u*4*PI)
    m=[v for a,v in mood if t>=a-1e-6][-1]; prev=[v for a,v in mood if t>=a-1e-6][-2:][0]; tm=[a for a,v in mood if t>=a-1e-6][-1]; u=min(1,max(0,(t-tm)/.25)) if tm>0 else 1
    M=[a+(b-a)*u for a,b in zip(MOODS[prev][:3]+MOODS[prev][4:],MOODS[m][:3]+MOODS[m][4:])]; lip=MOODS[m][3]
    talk=None
    for l in LINES:
        if l["who"]==n and l["start"]<=t<l["end"]: i=int((t-l["start"])*FPS); E=l["env"]; talk=max(E[i:i+1] or [0]); ph=i
    if talk is not None: pitch-=2.2*talk; sq+=.028*talk; roll+=1.5*math.sin(ph*.55)
    c.root.location=(x+j(.006),y+j(.004),z+c.base); c.root.rotation_euler=(0,0,math.radians(turn+(90 if n=="pinky" else 0)+j(.25)))
    c.body.rotation_euler=(math.radians(pitch),0,0) if n!="pinky" else (0,math.radians(-pitch),0)
    c.body.rotation_euler.rotate_axis("Y" if n!="pinky" else "X",math.radians(roll+j(.15))); c.body.scale=(1/math.sqrt(sq),1/math.sqrt(sq),sq)
    bl=(t*1.0+len(n)*1.37)%(3.3+len(n)%3*.45); blink=1 if bl<.16 else 0; lid=max(M[2],g("lid"),blink)
    for L,low,sd in c.lids: L.rotation_euler=(math.radians(-38+lid*122),-M[3]*sd if n!="pinky" else -M[3],0); low.rotation_euler=(PI+.62-.5*M[4],0,0)
    gx=max(-1,min(1,look-(turn/60 if n!="pinky" else 0)))*.42; 
    for e,r in c.iris: e.rotation_euler=(0,0,gx if n!="pinky" else gx*.4)
    for b,p,sd in c.brows: b.location=p+Vector((0,0,M[1]+(.05*talk if talk else 0))); b.rotation_euler=(0,-M[0]*sd if n!="pinky" else -M[0],0)
    for sh,hole,tg,te,w in c.mouths:
        op=talk is not None and talk>.12; 
        for k,o in sh.items(): o.hide_render=op or k!=lip
        for o in (hole,tg,te): o.hide_render=not op
        if op: wd=.72+.22*math.sin(ph*1.9); h=w*(.16+.55*talk); hole.scale=(w*wd,w*.24,h); tg.scale=(w*wd*.62,w*.17,h*.45); tg.location=(0,-w*.1,-h*.5); te.scale=(wd,1,min(1,talk*1.3)); te.location=(0,-w*.13,h*.68); te.hide_render=talk<.4
    X=c.extra
    if "beak" in X: X.setdefault("b0",X["beak"].location.copy()); X["beak"].location=X["b0"]+Vector((0,0,-.13*(talk or 0)-(.05 if lip=="o" else 0)))
    if "hands" in X: q=g("clock"); X["hands"][0].rotation_euler=(0,q/720*2*PI,0); X["hands"][1].rotation_euler=(0,q/60*2*PI,0)
    if "flakes" in X:
        sw=[(t-a)/(b-a) for k,a,b in ev if k=="swirl" and a<=t<=b]; s_=(1-sw[0])**1.2 if sw else 0
        for i,(o,a,R,zz,v) in enumerate(X["flakes"]):
            q=1.5+zz*1.05; lo=.62+.02*(i%5); fall=(h*.16*v+i*.37)%2.2; hh=lo+((q-lo+2.2-fall)%2.0); hh=min(2.55,hh); Rm=math.sqrt(max(.02,1.1**2-(hh-1.5)**2)); rad=min(R,Rm*.95); ang=a+h*.25*v+s_*9*v; o.location=(math.cos(ang)*rad,math.sin(ang)*rad,hh)
            o.hide_render=not (sw and True) and i%3!=0
    if "flower" in X:
        b=[min(1,(t-a)/1.5) for k,a,_ in ev if k=="bloom" and t>=a]; v=b[0] if b else (1 if sc["cast"][n].get("flower") else .01)
        for o in X["flower"]: X.setdefault("f0",[q.scale.copy() for q in X["flower"]])
        for o,s0 in zip(X["flower"],X["f0"]): o.scale=s0*v
    for k,a,b in ev:
        if k=="puff" and t>=a:
            for i,o in enumerate(PUFF): u=(t-a)*.55-i*.17; o.location=(x+1.45+u*.35+.08*math.sin(u*9+i),y,z+1.6+u*1.5) if 0<u<1 else (0,0,-50); o.scale=(.4+u*1.3,)*3 if 0<u<1 else (1,1,1)
        if k=="tear" and t>=a: u=min(1,(t-a)/2.2); sd=-.2; TEAR.location=(x+math.sin(math.radians(turn))*.5+sd,y-math.cos(math.radians(turn))*.62-.02,z+c.head-.16-.42*u*u)
    return tuple(round(v,4) for v in (*c.root.location,*c.root.rotation_euler,*c.body.rotation_euler,*c.body.scale,lid,gx,*M,talk or 0,g('clock')))+(lip,any(a<=t<=b for k,a,b in ev if k in('swirl','puff','tear','bloom')) and f)
def set_lamp(v):
    for L,e in LAMPS: L.energy=e*v
    for s_,e in GLOWS: s_.default_value=e*v if e<3.1 or sc["set"] in("stove","shelf") else e
# ---- camera: still, like a real set-up. The slow pushes are added when the film is cut, so they stay perfectly smooth.
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera=cam; cam.data.lens=50; cam.data.dof.use_dof=True; cam.data.clip_end=300
def aim(s,P,t):
    name=s["cam"]; ang=math.radians(s.get("ang",0)); pos=lambda n: P[n][1]["pos"].at(t,P[n][0]["pos"])
    if name=="wide": look,d=META["wide"]; look=Vector(look); foc=Vector((0,-1.2,1.4)); up=.35; fs=1.6
    elif name.startswith("close:"):
        n=name[6:]; c=CAST[n]; x,y,z=pos(n); tr=P[n][1]["turn"].at(t,P[n][0]["turn"]); ox=-.28 if n=="pinky" and tr<0 else .28 if n=="pinky" else 0
        look=Vector((x+ox*.9,y,z+c.head+.28)); d=s.get("dist",5.6 if n not in("frost",) else 5.2); foc=Vector((x+ox,y-.45,z+c.head)); up=.25; fs=1.15
    else:
        L=[pos(n) for n in P]; xs=[q[0] for q in L]; h=max(CAST[n].h+pos(n)[2] for n in P); w=max(xs)-min(xs)+2.9; look=Vector(((max(xs)+min(xs))/2,sum(q[1] for q in L)/len(L),h*.5+.62)); d=max(7.4,w*2.3); foc=Vector((look.x,min(q[1] for q in L)-.5,h*.55)); up=.5; fs=1.4
    d*=s.get("zoom",1); cam.location=look+Vector((math.sin(ang)*d,-math.cos(ang)*d,up+s.get("high",0))); cam.rotation_euler=(look-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.dof.focus_distance=(foc-cam.location).length; cam.data.dof.aperture_fstop=fs*.42
# ---- render
R=S.render; R.engine="CYCLES"; C=S.cycles; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=TM[9]+sc.get("expo",0)
C.samples=int(os.environ.get("SAMPLES","24")); C.use_denoising=True; C.use_adaptive_sampling=True; C.adaptive_threshold=.03; C.max_bounces=5; C.diffuse_bounces=3; C.glossy_bounces=2; C.transparent_max_bounces=12; C.caustics_reflective=C.caustics_refractive=False; C.sample_clamp_indirect=6
R.resolution_x,R.resolution_y=1080,1920; R.resolution_percentage=int(os.environ.get("SCALE","100")); R.use_persistent_data=True; R.image_settings.file_format="JPEG"; R.image_settings.quality=96
if os.environ.get("GPU"):
    cp=bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX","CUDA"):
        cp.compute_device_type=kind; cp.get_devices()
        for d in cp.devices: d.use=d.type==kind
        if any(d.use for d in cp.devices): break
    else: raise SystemExit("no GPU found")
    print("rendering with",kind,flush=True); C.device="GPU"; C.denoising_use_gpu=True
for kv in filter(None,os.environ.get('SET','').split(';')): exec(kv)
import time; n_=0; T0=time.time(); first=0
from bpy_extras.object_utils import world_to_camera_view as view
def area(P,a,b):
    """The part of the picture where anybody moves during a shot, in pixels: left, top, right, bottom."""
    X=[]; Y=[]
    for n in P:
        c=CAST[n]; w=c.w/2+.42
        for t in {a/FPS,b/FPS,*(a/FPS+(b-a)/FPS*q/8 for q in range(8))}:
            x,y,z=P[n][1]["pos"].at(t,P[n][0]["pos"]); hop=1.5 if any(k=="jump" for k,_,_ in P[n][2]) else .35
            for p in [(x+i*w,y+j*.7,z+q) for i in(-1,1) for j in(-1,1) for q in(-.25,c.h+hop)]: v=view(S,cam,Vector(p)); X.append(v.x); Y.append(1-v.y)
    W_,H_=R.resolution_x*R.resolution_percentage//100,R.resolution_y*R.resolution_percentage//100; L=max(0,int(min(X)*W_)); t_=max(0,int(min(Y)*H_)); r=min(W_,int(max(X)*W_)+1); bt=min(H_,int(max(Y)*H_)+1); return L//8*8,t_//8*8,min(W_,(r+7)//8*8),min(H_,(bt+7)//8*8)
MAN={}; STILL=sc.get("weather","clear") not in("rain","snow","petals"); smp=C.samples
def clean():
    for o in PUFF: o.location=(0,0,-50)
    TEAR.location=(0,0,-50)
for i,s in SHOTS:
    a,b=round(s["start"]*FPS),round(s["end"]*FPS); P={n:plan(s,n) for n in sc["cast"]}; todo=[f for f in range(a,b) if (((f-a)//2)%PART[1]==PART[0] if PART else not ONLY or f in ONLY)]
    if not todo: continue
    aim(s,P,(s["start"]+s["end"])/2 if s["cam"]!="wide" else s["start"]); bpy.context.view_layer.update(); W_,H_=R.resolution_x*R.resolution_percentage//100,R.resolution_y*R.resolution_percentage//100
    puffs=any(k=="puff" for n in P for k,_,_ in P[n][2]); lampy=any(x[1]=="lamp" for x in s.get("acts",[])); box=area(P,a,b) if STILL and not ONLY and not puffs and not lampy else (0,0,W_,H_); full=(box[2]-box[0])*(box[3]-box[1])>.9*W_*H_; last=None
    for f in todo:
        t=f/FPS+1e-4; clean(); sig=tuple(pose(n,P[n],t,f) for n in P); plate=f==a
        if STILL and last and last[0]==sig and last[1]==f-1: MAN[f]={"same":last[2]}; last=(sig,f,last[2]); continue
        set_lamp(next(iter(P.values()))[1]["lamp"].at(t,float(sc.get("lamp",1)))*(1+.012*math.sin(f*2.3) if full and not STILL else 1)); W.at(t)
        crop=not full and not plate; R.use_border=R.use_crop_to_border=crop; C.samples=smp if not plate else int(smp*1.6); shut=any(q[13]>.6 for q in sig)
        if crop: R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=box[0]/W_,box[2]/W_,1-box[3]/H_,1-box[1]/H_; MAN[f]={"on":a,"at":box[:2],"shut":shut}
        else: MAN[f]={"shut":shut}
        S.frame_set(1); R.filepath=f"{OUT}/{f:05d}.jpg"; bpy.ops.render.render(write_still=True); n_+=1; first=first or time.time()-T0; last=(sig,f,f)
json.dump(MAN,open(f"{OUT}/made_{SCN}_{PART[0] if PART else 0}.json","w"))
print("DREW",n_,"in",round(time.time()-T0,1),"s, built in",round(T0-TB,1),"first picture",round(first,1),C.device,flush=True)
