import bpy,json,math,sys,os,random
from mathutils import Vector
timing,part,parts=sys.argv[sys.argv.index("--")+1:]
STILLS=part=="stills"
T=json.load(open(timing)); FPS=T["fps"]; N=T["frames"]
B={b["id"]:(int(b["start"]*FPS)+1,int(b["end"]*FPS)+1,int(b["say_len"]*FPS)) for b in T["beats"]}
ROOT=os.getcwd(); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable("io_curve_svg",default_set=True)
S=bpy.context.scene
def lin(h): return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(h,rough=.3,emit=0,coat=.5,metal=0,name=None):
    m=bpy.data.materials.new(name or h); m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    for k,v in (("Base Color",lin(h)),("Roughness",rough),("Coat Weight",coat),("Metallic",metal),("Emission Color",lin(h)),("Emission Strength",emit)):
        p.inputs[k].default_value=v
    return m
def wood():
    m=mat("8A5236",.38,coat=.4,name="wood"); n=m.node_tree.nodes; l=m.node_tree.links
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.35,5,1)
    nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.6; nz.inputs["Detail"].default_value=8
    cr=n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[0].color=lin("5B3022")
    cr.color_ramp.elements[1].position=.68; cr.color_ramp.elements[1].color=lin("A9693F")
    l.new(tc.outputs["Object"],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs["Vector"]); l.new(nz.outputs["Fac"],cr.inputs[0])
    l.new(cr.outputs[0],n["Principled BSDF"].inputs["Base Color"]); return m
PINK=mat("FF5FAE",.18,coat=1); DARK=mat("241C28",.16,coat=1); ROSE=mat("912343",.25,coat=.8); CREAM=mat("FAF7EF",.5)
PALE=mat("F2B8CF",.4); BLACK=mat("140F17",.12,coat=1); GOLD=mat("E8B35A",.25,metal=1); PLUM=mat("3A2440",.85,coat=0)
CHROME=mat("D9DEE6",.16,metal=1); CRUST=mat("A8642C",.8,coat=0); CRUMB=mat("F0CB8E",.85,coat=0)
def put(o,m,bev=0):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev:
        b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=6; b.limit_method="ANGLE"
    return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
def cube(loc,size,m,bev=.1):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object
    o.scale=[s/2 for s in size]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev: smooth(o)
    return put(o,m,bev)
def cyl(loc,r,d,m,rot=(math.pi/2,0,0),bev=.05):
    bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=d,location=loc,rotation=rot)
    o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); return put(o,m,bev)
def ball(loc,r,m,scale=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=loc)
    o=bpy.context.object; bpy.ops.object.shade_smooth()
    if scale: o.scale=scale
    return put(o,m)
def torus(loc,R,r,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R,minor_radius=r,major_segments=64,minor_segments=16)
    o=bpy.context.object; bpy.ops.object.shade_smooth(); return put(o,m)
def key(o,f,path,val):
    setattr(o,path,val); o.keyframe_insert(path,frame=f)
def show(o,a,b=None):
    key(o,1,"hide_render",a>1); key(o,max(1,a),"hide_render",False)
    if b: key(o,b,"hide_render",True)
def empty(loc):
    e=bpy.data.objects.new("e",None); S.collection.objects.link(e); e.location=loc; return e
def adopt(child,parent):
    bpy.context.view_layer.update(); child.parent=parent; child.matrix_parent_inverse=parent.matrix_world.inverted()

# ---- set: wooden table, plum panelled wall, shelf, fairy lights
cube((0,1.5,-.35),(30,13,.7),wood(),.15)
cube((0,9.5,7),(60,.5,40),PLUM,0)
for x in range(-12,13,3): cube((x,9.2,7),(.18,.12,40),mat("4A2F52",.8,coat=0),.04)
cube((0,8.9,8.6),(24,.8,.25),wood(),.06)
for x,h,c in ((-4.2,1.5,"912343"),(-3.7,1.9,"F2B8CF"),(-3.2,1.6,"E8B35A"),(3.4,1.8,"6C8EAD"),(3.9,1.4,"912343")):
    cube((x,8.8,8.73+h/2),(.4,.6,h),mat(c,.6),.05)
for i in range(46):
    x=-11.5+i*.5; z=11.2-.8*abs(math.sin(x*.7))
    ball((x,8.6,z),.09,mat(random.choice(["FFD59A","FFB6D5","FFF1D0"]),.4,emit=14))
for x,z in ((-7,4),(7.5,5.5)):
    ball((x,8.4,z),.7,mat("FFD59A",.4,emit=5))

# ---- board with real holes
X=lambda c:(c-3)*.8
Z=lambda r:2.95+r*.8
slab=cube((0,0,Z(2.5)),(6.0,.5,5.1),ROSE,0)
cutters=[]
for c in range(7):
    for r in range(6): cutters.append(cyl((X(c),0,Z(r)),.335,1.2,ROSE,bev=0))
bpy.ops.object.select_all(action="DESELECT")
for o in cutters: o.select_set(True)
bpy.context.view_layer.objects.active=cutters[0]; bpy.ops.object.join(); cut=cutters[0]
md=slab.modifiers.new("h","BOOLEAN"); md.object=cut; md.operation="DIFFERENCE"; md.solver="EXACT"; cut.hide_render=True
bv=slab.modifiers.new("b","BEVEL"); bv.width=.035; bv.segments=3; bv.limit_method="ANGLE"
cube((0,.34,Z(2.5)),(5.9,.08,5.0),mat("EBD9DF",.7,coat=0),0)
for c in range(7):
    for r in range(6): torus((X(c),-.255,Z(r)),.345,.028,PALE)
for x in (-3.12,3.12):
    cube((x,0,3.3),(.34,.7,6.6),ROSE,.14); cube((x,0,.16),(.8,2.0,.32),ROSE,.14); ball((x,0,6.7),.25,GOLD)
def text(body,loc,size,m,ext=.04):
    cu=bpy.data.curves.new("t","FONT"); cu.body=body; cu.size=size; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=ext; cu.bevel_depth=.008
    o=bpy.data.objects.new("t",cu); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0); cu.materials.append(m); return o
for c in range(7):
    cyl((X(c),-.18,7.66),.27,.14,CREAM); text(str(c+1),(X(c),-.3,7.66),.38,DARK)
def disc(c,r,m):
    o=cyl((X(c),0,Z(r)),.325,.3,m,bev=.08)
    ring=torus((X(c),-.155,Z(r)),.19,.018,m); adopt(ring,o); return o,ring
for c,col in enumerate(T["board"]):
    for r,v in enumerate(col): disc(c,r,PINK if v=="P" else DARK)

def pulse(o,a,b,period=14):
    for i,f in enumerate(range(a,b,period//2)): key(o,f,"scale",Vector((1.14,)*3 if i%2 else (.96,)*3))
def halo(c,r,m,a,b=None,R=.39,w=.055):
    o=torus((X(c),-.34,Z(r)),R,w,m); show(o,a,b); return o
RED=mat("FF3B30",.4,emit=4); GLOW=mat("FFF0B8",.4,emit=6); CYAN=mat("7FE8FF",.4,emit=4)
ac,th=T["answer"],T["threat"]; ar=len(T["board"][ac]); tr=len(T["board"][th])
line=T["line"]; tline=T["threat_line"]
h0,h1,_=B["hook"]; ru0,ru1,ruL=B["rules"]; th0,th1,_=B["threat"]; p0,p1,pL=B["puzzle"]; r0,r1,rL=B["reveal"]
# hook + threat: the toaster's three, and the gap it wants
for a,b in ((h0,h1),(th0,p0)):
    for i,(c,r) in enumerate(tline): pulse(halo(c,r,RED,a+i,b),a+i,b)
# rules: show across, up, diagonal
step=ruL//3
demos=([(1,4),(2,4),(3,4),(4,4)],[(6,2),(6,3),(6,4),(6,5)],[(0,2),(1,3),(2,4),(3,5)])
for i,cells in enumerate(demos):
    a=ru0+int(ruL*.45)+i*int(ruL*.18)
    for j,(c,r) in enumerate(cells): halo(c,r,CYAN,a+j*2,a+int(ruL*.18))
# puzzle: a ghost disc tries each column
ghost,gring=disc(3,6,PINK); ghost.location=(X(0),0,8.3); show(ghost,p0,r0); show(gring,p0,r0)
span=p1-p0
for i,c in enumerate((0,1,2,3,4,5,6,5,4,3,2,1,0,3)):
    f=p0+i*span//14; key(ghost,f,"location",Vector((X(c),0,8.3))); key(ghost,f+span//28,"location",Vector((X(c),0,8.3)))
# reveal: drop, then light the four in turn
win,wring=disc(ac,ar,PINK); show(win,r0,None); show(wring,r0,None)
base=Vector((X(ac),0,Z(ar)))
drop=r0+int(rL*.18)
key(win,r0,"location",base+Vector((0,0,8.3-base.z)))
for df,dz in ((0,8.3-base.z),(10,0),(13,.35),(16,0),(18,.1),(20,0)): key(win,drop+df,"location",base+Vector((0,0,dz)))
count=r0+int(rL*.45)
for i,(c,r) in enumerate(line):
    a=count+i*int(rL*.09)
    o=halo(c,r,GLOW,a,None,.39,.075); pulse(o,a,r1+40,12)
    n=text(str(i+1),(X(c),-.45,Z(r)),.42,DARK if True else CREAM,.02); show(n,a,r1+20)
(ca,ra),(cb,rb)=line[0],line[-1]; bx,bz=X(cb)-X(ca),Z(rb)-Z(ra)
beam=cube(((X(ca)+X(cb))/2,-.42,(Z(ra)+Z(rb))/2),(math.hypot(bx,bz)+.5,.07,.09),GLOW,.03)
beam.rotation_euler=(0,-math.atan2(bz,bx),0); show(beam,r1-6)
# confetti
cms=[mat(h,.35,emit=.6) for h in ("FF83BC","FFD166","7FE8FF","FAF7EF","912343")]
burst=count+4*int(rL*.09)
for i in range(150):
    o=cube((0,0,0),(.14,.03,.09),cms[i%5],0); show(o,burst,burst+70)
    v=Vector((random.uniform(-6,6),random.uniform(-4,1),random.uniform(1,8)))
    org=Vector((0,-.8,5.5))
    for s in range(0,71,7):
        t=s/FPS; key(o,burst+s,"location",org+v*(1-math.exp(-1.8*t))/1.8*1.6+Vector((0,0,-1.3*t*t)))
        key(o,burst+s,"rotation_euler",(t*random.uniform(2,8),t*random.uniform(2,8),t*3))

# ---- Pinky, from the real artwork
def svg(name,depth,m):
    before=set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=f"{ROOT}/assets/{name}.svg")
    objs=list(set(bpy.data.objects)-before)
    for o in objs:
        o.data.extrude=depth; o.data.bevel_depth=depth*.5; o.data.bevel_resolution=8; put(o,m)
    return objs
PX,PY=-2.0,-2.3
body=svg("pinky_body",.0065,mat("FF83BC",.22,coat=1)); mane=svg("pinky_mane",.0085,mat("C4548C",.3,coat=1))
bpy.context.view_layer.update()
allp=body+mane
pts=[o.matrix_world@Vector(c) for o in allp for c in o.bound_box]
lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)])
k=2.45/(hi.y-lo.y)
pinky=empty((PX,PY,.22)); art=empty((0,0,0))
for o in allp: adopt(o,art)
art.scale=(k,k,k); art.rotation_euler=(math.pi/2,0,0); art.location=(-(lo.x+hi.x)/2*k,0,-lo.y*k)
bpy.context.view_layer.update(); art.parent=pinky
bpy.context.view_layer.update()
def PP(sx,sy,off):
    u=(sx-117)/(365-117)
    return Vector((PX+(-.5+u)*(hi.x-lo.x)*k, PY-off, .22+max(0,(376-sy)/(376-40))*2.45))
eyes=[ball(PP(186,144,.2),.14,CREAM),ball(PP(184,144,.31),.085,BLACK),ball(PP(181,139,.39),.028,mat("FFFFFF",.2,emit=2))]
cheek=ball(PP(178,180,.17),.11,mat("E0407F",.5,coat=0),(1,.3,.7))
for o in eyes+[cheek]: adopt(o,pinky)
for o in eyes:
    s=o.scale.copy()
    for f in range(30,N,67):
        key(o,f,"scale",s); key(o,f+2,"scale",Vector((s.x,s.y,s.z*.08))); key(o,f+4,"scale",s)
cyl((PX,PY,.11),.8,.22,mat("9C3871",.25,coat=1),(0,0,0),.08); torus((PX,PY,.22),.62,.05,GOLD,(0,0,0))

# ---- the smug toaster
TX,TY=2.0,-2.3
toast=empty((TX,TY,0))
items=[cube((TX,TY,.82),(1.55,1.0,1.3),CHROME,.42),cube((TX,TY,.14),(1.62,1.06,.22),BLACK,.08),
 cube((TX-.3,TY,1.465),(.24,.66,.05),BLACK,.02),cube((TX+.3,TY,1.465),(.24,.66,.05),BLACK,.02),
 cube((TX+.84,TY,.9),(.18,.22,.1),BLACK,.04),cyl((TX+.45,TY-.53,.42),.09,.08,ROSE)]
for dx in (-.28,.28):
    items+=[ball((TX+dx,TY-.5,.98),.16,CREAM,(1,.55,1)),ball((TX+dx+.03,TY-.6,.96),.075,BLACK),
            ball((TX+dx+.005,TY-.665,.99),.022,mat("FFFFFF",.2,emit=2)),cube((TX+dx,TY-.6,1.1),(.36,.1,.12),CHROME,.03)]
    brow=cube((TX+dx,TY-.58,1.27),(.34,.07,.07),BLACK,.03); brow.rotation_euler=(0,.18 if dx<0 else -.18,0); items.append(brow)
mouth=cube((TX+.03,TY-.52,.62),(.46,.05,.07),BLACK,.03); mouth.rotation_euler=(0,-.16,0); items.append(mouth)
for o in items: adopt(o,toast)
slices=[]
for dx in (-.3,.3):
    a=cube((TX+dx,TY,1.05),(.14,.58,.62),CRUST,.06); b=cube((TX+dx,TY-.02,1.05),(.15,.5,.54),CRUMB,.05); adopt(b,a); adopt(a,toast); slices.append(a)

# ---- the last slice of cake (the stake)
cake=empty((0,-2.9,0))
parts_=[cyl((0,-2.9,.05),.75,.1,CREAM,(0,0,0),.04)]
for z,h,m in ((.22,.22,mat("B5653A",.8,coat=0)),(.37,.08,PALE),(.5,.18,mat("B5653A",.8,coat=0)),(.64,.1,mat("FF83BC",.25,coat=1))):
    parts_.append(cube((0,-2.9,z),(.8,.55,h),m,.035))
parts_+=[ball((.05,-2.9,.82),.13,mat("B3123B",.12,coat=1)),torus((.09,-2.9,.98),.09,.012,mat("3E6B2F",.5))]
for o in parts_: adopt(o,cake)

def hop(o,x,y,z,a,b,h,step=14):
    for i,f in enumerate(range(a,b,step//2)):
        up=i%2; key(o,f,"location",Vector((x,y,z+(h if up else 0))))
        key(o,f,"scale",Vector((.96,.96,1.07) if up else (1.05,1.05,.93)))
    key(o,b,"location",Vector((x,y,z))); key(o,b,"scale",Vector((1,1,1)))
def idle(o,a,b):
    for i,f in enumerate(range(a,b,18)): key(o,f,"scale",Vector((1,1,1.025) if i%2 else (1,1,.985)))
idle(pinky,1,B["reveal"][0]); idle(toast,1,B["gag"][0])
hop(toast,TX,TY,0,h0,h0+28,.3)
hop(pinky,PX,PY,.22,B["stakes"][0],B["stakes"][0]+28,.3)
for i,f in enumerate(range(B["stakes"][0],B["stakes"][1],16)):
    key(cake,f,"rotation_euler",(0,0,i*.35))
hop(pinky,PX,PY,.22,burst,r1,.8)
key(pinky,burst,"rotation_euler",(0,0,0)); key(pinky,burst+28,"rotation_euler",(0,0,math.tau))
g0,g1,_=B["gag"]
for i in range(20): key(toast,g0+i*2,"rotation_euler",(0,(-1)**i*.11,0))
key(toast,g0+42,"rotation_euler",(0,0,0))
for o in slices:
    z=o.location.copy(); pop=g0+int((g1-g0)*.72)
    for f,d in ((1,0),(pop,0),(pop+6,1.3),(pop+12,.6),(pop+16,.72)): key(o,f,"location",z+Vector((0,0,d)))

# ---- camera
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera=cam
cam.data.lens=55; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=.9
target=empty((0,0,4)); focus=empty((0,0,4)); cam.data.dof.focus_object=focus
t=cam.constraints.new("TRACK_TO"); t.target=target; t.track_axis="TRACK_NEGATIVE_Z"; t.up_axis="UP_Y"
def shot(f,pos,look,foc=None):
    key(cam,f,"location",Vector(pos)); key(target,f,"location",Vector(look)); key(focus,f,"location",Vector(foc or look))
WIDE=((0,-21,4.9),(0,-.5,4.2),(0,-.6,3.6))
shot(1,(5,-13,2.6),(1.5,-1,3),(1.8,-2,1.5)); shot(12,(4,-13.5,3),(1.2,-.8,3.1),(1.6,-1.5,2))
shot(h1-20,(2.5,-14,3.8),(1.2,0,3.4),(1.2,0,3.4))
s0,s1,_=B["stakes"]
shot(s0+6,(0,-14,3.2),(0,-2.5,2),(0,-3.2,.6)); shot(s1-20,(-1,-13,3),(-.3,-2.5,1.9),(0,-3.2,.6))
shot(s1-8,(-5,-10,2.2),(-1.8,-2.3,1.7),(-2,-2.5,1.5))
shot(ru0+14,*WIDE); shot(ru1,(.8,-20,4.9),(0,-.5,4.2),(0,-.3,4))
shot(th0+14,(3,-16,4.2),(.8,0,4),(1.6,0,3.7)); shot(th1,(2.6,-15,4.2),(.8,0,4),(1.6,0,3.7))
shot(p0+14,*WIDE); shot(p1,(0,-19.5,4.6),(0,-.5,4.2),(0,-.3,4))
shot(drop+14,(-3,-17,4.6),(0,-.5,4.3),(0,-.3,4)); shot(count,(-2.2,-16,4.4),(-.2,-.5,4.2),(0,-.3,4))
shot(burst+16,(1.5,-21,5),(0,-.5,4.2),(0,-.6,4))
shot(B["lesson"][1],(.5,-20,4.8),(0,-.5,4.2),(0,-.3,4))
shot(g0+14,(3.6,-11,2.5),(1.8,-2.2,1.8),(2,-2.9,1)); shot(g1-6,(3,-10.5,2.4),(1.8,-2.2,1.9),(2,-2.9,1))
shot(B["cta"][0]+16,*WIDE); shot(N,(0,-19.5,4.6),(0,-.5,4.2),(0,-.6,3.6))

for loc,en,sz,col,look in (((-7,-8,11),1600,2.2,(1,.88,.74),(0,-1,2)),((9,-7,4),300,6,(.72,.8,1),(0,0,3)),
        ((6,3,9),900,1.5,(1,.45,.7),(0,-1,3)),((-7,3,6),600,1.5,(.5,.65,1),(0,-1,2)),((0,3,12),900,4,(1,.6,.75),(0,9,6))):
    L=bpy.data.lights.new("a","AREA"); L.energy=en; L.size=sz; L.color=col
    o=bpy.data.objects.new("a",L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
bg=S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=lin("C99AAE"); bg.inputs[1].default_value=.35
S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=.15

R=S.render; R.engine="CYCLES"; C=S.cycles
Q=int(os.environ.get('QUALITY','0')); SAMPLES,SCALE,BLUR=((48,100,True),(36,100,True),(28,100,True),(24,85,True),(20,75,True),(16,67,False))[Q]
C.samples=SAMPLES; C.use_denoising=True; C.use_adaptive_sampling=True; C.adaptive_threshold=.02; C.max_bounces=6
R.resolution_x,R.resolution_y=1080,1920; R.fps=FPS; R.use_persistent_data=True
R.resolution_percentage=SCALE; R.use_motion_blur=BLUR; R.image_settings.file_format="JPEG"; R.image_settings.quality=95
if os.environ.get("GPU"):
    cp=bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX","CUDA"):
        cp.compute_device_type=kind; cp.get_devices()
        for d in cp.devices: d.use=d.type==kind
        if any(d.use for d in cp.devices): break
    else: raise SystemExit("no GPU found")
    print("rendering with",kind,flush=True)
    C.device="GPU"; C.denoising_use_gpu=True
def render(f,name):
    S.frame_set(f); R.filepath=f"{ROOT}/build/{name}"; bpy.ops.render.render(write_still=True)
if STILLS:
    R.resolution_percentage=40; C.samples=24
    for i,f in enumerate((12,(B["stakes"][0]+B["stakes"][1])//2,ru0+int(ruL*.55),th0+30,p0+span//2,burst+14,g0+int((g1-g0)*.8),N-5)):
        render(min(f,N),f"stills/{i}.jpg")
else:
    todo=range(1+int(part),N+1,int(parts))
    if os.environ.get("TWOS") and int(parts)==1:
        import shutil
        pop=g0+int((g1-g0)*.72); L0=B["lesson"][0]; C0=B["cta"][0]
        fast=[(1,32),(s0-2,s0+30),(s1-20,ru0+16),(ru1-2,th0+16),(th1-2,p0+16),(r0-2,count+4),(burst-2,burst+46),(L0-2,L0+16),(g0-2,g0+46),(pop-2,pop+18),(C0-2,C0+18)]
        full=lambda f: any(a<=f<=b for a,b in fast)
        last=None; drawn=0
        for f in todo:
            n=f"{ROOT}/build/frames/{f:05d}.jpg"
            if last==f-1 and not full(f): shutil.copy(f"{ROOT}/build/frames/{last:05d}.jpg",n)
            else: render(f,f"frames/{f:05d}.jpg"); last=f; drawn+=1
        print("DREW",drawn,"of",N,flush=True)
    else:
        for f in todo: render(f,f"frames/{f:05d}.jpg")
