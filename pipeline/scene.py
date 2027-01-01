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
    if not emit and not metal:      # nothing real is perfectly smooth: a fine grain and slightly uneven shine
        n=m.node_tree.nodes; l=m.node_tree.links; tc=n.new("ShaderNodeTexCoord"); a=n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=26; a.inputs["Detail"].default_value=3
        r=n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value=max(.05,rough*.78); r.inputs["To Max"].default_value=min(1,rough*1.3)
        b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.05 if rough<.5 else .13; b.inputs["Distance"].default_value=.05
        l.new(tc.outputs["Object"],a.inputs["Vector"]); l.new(a.outputs["Fac"],r.inputs["Value"]); l.new(r.outputs["Result"],p.inputs["Roughness"]); l.new(a.outputs["Fac"],b.inputs["Height"]); l.new(b.outputs["Normal"],p.inputs["Normal"])
    return m
def ground(h1,h2,h3,scale,stretch=(1,1,1),bump=.25,rough=.5,coat=.2,detail=6,distort=0):
    """A table top or ground with real variation in colour and height."""
    m=mat(h1,rough,coat=coat,name="ground"); n=m.node_tree.nodes; l=m.node_tree.links; p=n["Principled BSDF"]
    for k in list(p.inputs["Normal"].links)+list(p.inputs["Roughness"].links): l.remove(k)
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=stretch; a=n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=scale; a.inputs["Detail"].default_value=detail; a.inputs["Distortion"].default_value=distort
    cr=n.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=lin(h2); e[1].position=.7; e[1].color=lin(h3); q=e.new(.5); q.color=lin(h1)
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=bump; b.inputs["Distance"].default_value=.2
    l.new(tc.outputs["Object"],mp.inputs[0]); l.new(mp.outputs[0],a.inputs["Vector"]); l.new(a.outputs["Fac"],cr.inputs[0]); l.new(cr.outputs[0],p.inputs["Base Color"]); l.new(a.outputs["Fac"],b.inputs["Height"]); l.new(b.outputs["Normal"],p.inputs["Normal"]); return m
def wood():
    m=mat("8A5236",.38,coat=.4,name="wood"); n=m.node_tree.nodes; l=m.node_tree.links
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.35,5,1)
    nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=1.6; nz.inputs["Detail"].default_value=8
    cr=n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[0].color=lin("5B3022")
    cr.color_ramp.elements[1].position=.68; cr.color_ramp.elements[1].color=lin("A9693F")
    l.new(tc.outputs["Object"],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs["Vector"]); l.new(nz.outputs["Fac"],cr.inputs[0])
    l.new(cr.outputs[0],n["Principled BSDF"].inputs["Base Color"]); return m
# ---- the look: every episode picks its own set, rival, prize and camera
K=T.get("look",{}); KIND=T.get("kind","drop"); FOE=K.get("foe","toaster"); STAKE=K.get("stake","cake"); CAM=K.get("cam",0); MS=-1 if K.get("mirror") else 1
#        wall     detail   table    board    rival    ring     key light       world
THEMES={
"parlour":("3A2440","4A2F52","wood",  "912343","241C28","F2B8CF",(1,.88,.74),"C99AAE",.35),
"kitchen":("BFE0D2","F4FBF7","F1ECE4","2B4C8C","F4B73B","FFFFFF",(1,.97,.9), "DDEBE6",.6),
"night":  ("131A44","27316B","343B66","D08A1E","1B2150","FFE3A3",(.86,.88,1), "4A5AA8",.4),
"garden": ("86C8F0","69B25A","78BE62","F6EBD2","7A4FB5","FFFFFF",(1,.95,.8), "BFE3FF",.65),
"beach":  ("FFB07C","2E9CB8","EBCB93","E4573D","17566B","FFF1D6",(1,.8,.58), "FFC9A3",.55),
"snow":   ("A9C9EA","2F6B4F","F4F8FC","1E6B4B","22306B","FFFFFF",(.95,.97,1),"D3E4F7",.55)}
WALL,DET,TABLE,BOARD,RIVAL,RINGC,KEYC,WORLD,WS=THEMES[K.get("theme","parlour")]; THEME=K.get("theme","parlour")
PINK=mat("FF5FAE",.18,coat=1); DARK=mat(RIVAL,.16,coat=1); INK=mat("241C28",.3); ROSE=mat(BOARD,.25,coat=.8); CREAM=mat("FAF7EF",.5)
PALE=mat(RINGC,.4); BLACK=mat("140F17",.12,coat=1); GOLD=mat("E8B35A",.25,metal=1); PLUM=mat(WALL,.85,coat=0); DETAIL=mat(DET,.8,coat=0)
CHROME=mat("D9DEE6",.16,metal=1); CRUST=mat("A8642C",.8,coat=0); CRUMB=mat("F0CB8E",.85,coat=0)
RED=mat("FF3B30",.4,emit=4); GLOW=mat("FFF0B8",.4,emit=6); CYAN=mat("7FE8FF",.4,emit=4)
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

def cone(loc,r1,r2,d,m,rot=(0,0,0),bev=.05):
    bpy.ops.mesh.primitive_cone_add(vertices=64,radius1=r1,radius2=r2,depth=d,location=loc,rotation=rot)
    o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); return put(o,m,bev)
def text(body,loc,size,m,ext=.04):
    cu=bpy.data.curves.new("t","FONT"); cu.body=body; cu.size=size; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=ext; cu.bevel_depth=.008
    o=bpy.data.objects.new("t",cu); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0); cu.materials.append(m); return o
def pulse(o,a,b,period=14):
    for i,f in enumerate(range(a,b,period//2)): key(o,f,"scale",Vector((1.14,)*3 if i%2 else (.96,)*3))
B.setdefault("stakes",(B["rules"][0],B["rules"][0],0)); B.setdefault("lesson",(B["gag"][0],B["gag"][0],0))      # the short format leaves these two out
h0,h1,_=B["hook"]; s0,s1,_=B["stakes"]; ru0,ru1,ruL=B["rules"]; th0,th1,_=B["threat"]; p0,p1,pL=B["puzzle"]; r0,r1,rL=B["reveal"]; g0,g1,_=B["gag"]
span=p1-p0; drop=r0+int(rL*.18); count=r0+int(rL*.45); burst=count+4*int(rL*.09)

# ---- sets
cube((0,1.5,-.35),(30,13,.7),{"parlour":wood,"kitchen":lambda:ground("EDE6DC","B9AFA6","FBF7F0",.55,(1,1.6,1),.02,.16,.9,9,2.2),"night":lambda:ground("343B66","232848","4A5388",1.5,(.35,5,1),.12,.32,.5,8),
 "garden":lambda:ground("6DB653","4C9440","94CF66",.9,bump=.3,rough=.9,coat=0),"beach":lambda:ground("EBCB93","D3AC70","F8E2B4",.8,(.5,2.2,1),.6,.9,0,8,.6),"snow":lambda:ground("F2F7FC","D3E3F3","FFFFFF",.7,bump=.6,rough=.6,coat=.15)}[THEME](),.15)
def blades(n_,h,cols,seed,keep):      # one mesh of grass, cheap to draw
    rr=random.Random(seed); V=[]; F=[]
    while len(F)<n_:
        x,y=rr.uniform(-7,7),rr.uniform(-7.5,7)
        if keep(x,y): continue
        a=rr.uniform(0,6.28); hh=h*rr.uniform(.5,1.2); w=.035; bx,by=rr.uniform(-.12,.12),rr.uniform(-.12,.12); i=len(V)
        V+=[(x-math.cos(a)*w,y-math.sin(a)*w,0),(x+math.cos(a)*w,y+math.sin(a)*w,0),(x+bx,y+by,hh)]; F.append((i,i+1,i+2))
    me=bpy.data.meshes.new("grass"); me.from_pydata(V,[],F); o=bpy.data.objects.new("grass",me); S.collection.objects.link(o)
    for c in cols: me.materials.append(mat(c,.7,coat=0))
    for q in me.polygons: q.material_index=rr.randrange(len(cols))
if THEME=="garden": blades(16000,.3,("5FAE49","7CC25A","4A963E","9AD46C"),3,lambda x,y: math.hypot(x+2,y+2.3)<.85 or math.hypot(x-2,y+2.3)<.75 or math.hypot(x,y+2.9)<.8 or (abs(x)<3.6 and -2.2<y<1.6 and KIND=="cups"))

sky=mat(WALL,.9,coat=0,emit=0 if THEME in("parlour","kitchen") else .2)
cube((0,9.5,7),(60,.5,40),sky,0)
if THEME=="parlour":
    for x in range(-12,13,3): cube((x,9.2,7),(.18,.12,40),DETAIL,.04)
    cube((0,8.9,8.6),(24,.8,.25),wood(),.06)
    for x,h,c in ((-4.2,1.5,"912343"),(-3.7,1.9,"F2B8CF"),(-3.2,1.6,"E8B35A"),(3.4,1.8,"6C8EAD"),(3.9,1.4,"912343")): cube((x,8.8,8.73+h/2),(.4,.6,h),mat(c,.6),.05)
    for i in range(46):
        x=-11.5+i*.5; ball((x,8.6,11.2-.8*abs(math.sin(x*.7))),.09,mat(random.choice(["FFD59A","FFB6D5","FFF1D0"]),.4,emit=14))
elif THEME=="kitchen":
    for x in range(-9,10): cube((x*1.3,9.2,7),(.06,.1,30),DETAIL,0)
    for z in range(0,14): cube((0,9.2,z*1.3),(26,.1,.06),DETAIL,0)
    cube((0,8.8,9.3),(24,.9,.22),mat("C98F5A",.5),.05)
    for x,c in ((-4.4,"E4573D"),(-3.3,"F4B73B"),(3.3,"2B4C8C"),(4.4,"6BAF7A")): cyl((x,8.7,9.95),.42,1.0,mat(c,.25,coat=1),(0,0,0)); ball((x,8.7,10.5),.14,GOLD)
    for x in (-3.2,3.2): cyl((x,5,12.4),.03,5,INK,(0,0,0),0); cone((x,5,10.2),.9,.25,.8,mat("F4B73B",.4)); ball((x,5,9.8),.35,mat("FFF1D0",.4,emit=9))
elif THEME=="night":
    for i in range(130): ball((random.uniform(-10,10),9,random.uniform(2,15)),random.uniform(.02,.07),mat("FFF6D8",.4,emit=12))
    ball((3.3,8.9,11.2),1.25,mat("FFF0C4",.6,emit=1.6))
    for x,z in ((-5,4.2),(5.2,3.4)): cube((x,8,z/2),(2.6,1.5,z),mat("0E1333",.9,coat=0),.05)
    for x,z in ((-5.4,2.6),(-4.7,3.4),(5,2.2),(5.6,2.8)): cube((x,7.2,z),(.35,.05,.45),mat("FFD27A",.5,emit=5),0)
elif THEME=="garden":
    for x,y,r,c in ((-6,9,5,"5AA04D"),(5,9.5,6,"69B25A"),(0,11,5.4,"82C46B")): ball((x,y,-1.6),r,mat(c,.9,coat=0))
    ball((-3.4,9,12.2),1.1,mat("FFE27A",.5,emit=5))
    for x,z in ((1.5,11.6),(3.6,10.8),(-1.2,10.6)):
        for dx,r in ((-.7,.5),(0,.72),(.75,.52)): ball((x+dx,8.8,z),r,mat("FFFFFF",.9,coat=0,emit=.3))
    for i in range(26):
        x=random.choice((-1,1))*random.uniform(3.3,6); y=random.uniform(1,5.5); c=random.choice(("FF83BC","FFD166","FFFFFF","B58BE8"))
        cyl((x,y,.25),.03,.5,mat("3F7F3A",.8),(0,0,0),0); ball((x,y,.55),.17,mat(c,.6))
elif THEME=="beach":
    cube((0,9.1,1.8),(60,.4,4.4),mat(DET,.25,coat=1),0); ball((0,9,4.1),2.3,mat("FFE9A8",.5,emit=1.1))
    for x in (-4.4,4.5):
        for i in range(6): cyl((x+.02*i*i*(1 if x>0 else -1),6,.6+i*1.1),.2-.015*i,1.3,mat("8A5A36",.8),(0,0,0),.03)
        for a in range(7): 
            l=ball((x+(.5 if x>0 else -.5),6,7.1),1,mat("3E9B5B",.6),(1.7,.35,.12)); l.rotation_euler=(0,.45,a*math.tau/7); l.location.x+=math.cos(a*math.tau/7)*1.3; l.location.y+=math.sin(a*math.tau/7)*1.3
    for x,y in ((-3.2,2.5),(3.4,3)): ball((x,y,.1),.22,mat("FFD9C7",.5),(1,1,.5))
else:
    for x,y,k_ in ((-5.2,7,1.5),(-3.4,8.4,1.2),(4.1,8,1.35),(5.6,6.6,1.6)):
        for i in range(4): cone((x,y,(1+i*1.25)*k_),(1.5-.3*i)*k_,.05,1.7*k_,mat("2F6B4F",.8,coat=0)); 
        cone((x,y,5.9*k_),.45*k_,.02,.7*k_,mat("FFFFFF",.9,coat=0))
    for x,r in ((-5,3.4),(1,4.2),(6,3.2)): ball((x,9.6,-1.4),r,mat("FFFFFF",.9,coat=0))
    fl=mat("FFFFFF",.8,coat=0,emit=.5)
    for i in range(110):
        x,y,z=random.uniform(-6,6),random.uniform(-6,8),random.uniform(0,13); o=ball((x,y,z),random.uniform(.03,.07),fl)
        v=random.uniform(.035,.06); f=1
        while f<N:
            n_=int(z/v); key(o,f,"location",Vector((x,y,z))); key(o,min(N,f+n_),"location",Vector((x+.4,y,max(0,z-v*(min(N,f+n_)-f))))); f+=n_+1; z=13
            if f<N: key(o,f,"location",Vector((x,y,z)))
        for c_ in o.animation_data.action.fcurves:
            for q in c_.keyframe_points: q.interpolation="LINEAR"
GAME0=set(bpy.data.objects); SY=SZ=0; DARK_T=[]; NEW=KIND in("doors","vault","ttt","matches","memory","chess")
if NEW: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"games.py")).read())
elif KIND=="drop":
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
    for c in range(7):
        cyl((X(c),-.18,7.66),.27,.14,CREAM); text(str(c+1),(X(c),-.3,7.66),.38,INK)
    def disc(c,r,m):
        o=cyl((X(c),0,Z(r)),.325,.3,m,bev=.08)
        ring=torus((X(c),-.155,Z(r)),.19,.018,m); adopt(ring,o); return o,ring
    for c,col in enumerate(T["board"]):
        for r,v in enumerate(col): disc(c,r,PINK if v=="P" else DARK)

    def halo(c,r,m,a,b=None,R=.39,w=.055):
        o=torus((X(c),-.34,Z(r)),R,w,m); show(o,a,b); return o

    ac,th=T["answer"],T["threat"]; ar=len(T["board"][ac]); tr=len(T["board"][th])
    line=T["line"]; tline=T["threat_line"]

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
    for i,c in enumerate((0,1,2,3,4,5,6,5,4,3,2,1,0,3)):
        f=p0+i*span//14; key(ghost,f,"location",Vector((X(c),0,8.3))); key(ghost,f+span//28,"location",Vector((X(c),0,8.3)))
    # reveal: drop, then light the four in turn
    win,wring=disc(ac,ar,PINK); show(win,r0,None); show(wring,r0,None)
    base=Vector((X(ac),0,Z(ar)))
    key(win,r0,"location",base+Vector((0,0,8.3-base.z)))
    for df,dz in ((0,8.3-base.z),(10,0),(13,.35),(16,0),(18,.1),(20,0)): key(win,drop+df,"location",base+Vector((0,0,dz)))
    for i,(c,r) in enumerate(line):
        a=count+i*int(rL*.09)
        o=halo(c,r,GLOW,a,None,.39,.075); pulse(o,a,r1+40,12)
        n=text(str(i+1),(X(c),-.45,Z(r)),.42,INK,.02); show(n,a,r1+20)
    (ca,ra),(cb,rb)=line[0],line[-1]; bx,bz=X(cb)-X(ca),Z(rb)-Z(ra)
    beam=cube(((X(ca)+X(cb))/2,-.42,(Z(ra)+Z(rb))/2),(math.hypot(bx,bz)+.5,.07,.09),GLOW,.03)
    beam.rotation_euler=(0,-math.atan2(bz,bx),0); show(beam,r1-6)

elif KIND=="cups":
    SY,SZ=5.4,2.6; CX=(-2.25,0,2.25); cy=-1.2
    cube((0,3.1,1.3),(7.6,2.7,2.6),ROSE,.14); cube((0,1.72,2.42),(7.7,.12,.2),GOLD,.04)
    cups=[]
    for i in range(3):
        c=cone((CX[i],cy,.98),.86,.6,1.9,DARK); 
        for z,r in ((.28,.85),(1.78,.66)): adopt(torus((CX[i],cy,z),r,.05,CREAM,(0,0,0)),c)
        cups.append(c)
        cube((CX[i],-4.3,.2),(.7,.1,.4),CREAM,.04); text(str(i+1),(CX[i],-4.37,.2),.38,INK,.02)
    bl=ball((CX[T["start"]],cy,.36),.44,mat("FFD23F",.2,coat=1))
    def lift(c,x,a,b_,h=1.55):
        for f,z,t in ((a,0,0),(a+7,h,.32),(b_-6,h,.32),(b_,0,0)): key(c,f,"location",Vector((x,cy,.98+z))); key(c,f,"rotation_euler",(t,0,0))
    pos=[0,1,2]; st=T["start"]
    lift(cups[st],CX[st],2,h1-4); lift(cups[st],CX[st],ru0+16,ru1-4)
    for i in range(3): key(cups[i],ru1,"location",Vector((CX[i],cy,.98)))
    key(bl,ru1,"location",Vector((CX[st],cy,.36)))
    n=len(T["swaps"]); d=(p0-6-th0-8)/n; at=T["start"]
    for i,(a,b_) in enumerate(T["swaps"]):
        f0=th0+8+i*d
        ia=[k for k in range(3) if pos[k]==a][0]; ib=[k for k in range(3) if pos[k]==b_][0]
        for q in range(9):
            u=q/8; e=u*u*(3-2*u); f=round(f0+u*(d-1.5)); arc=math.sin(math.pi*u)*(1.8 if abs(a-b_)==2 else 1.15)
            pa=Vector((CX[a]+(CX[b_]-CX[a])*e,cy-arc,.98)); pb=Vector((CX[b_]+(CX[a]-CX[b_])*e,cy+arc*(1 if abs(a-b_)==2 else .8),.98))
            key(cups[ia],f,"location",pa); key(cups[ib],f,"location",pb)
            for idx,pp in ((ia,pa),(ib,pb)):
                if idx==st: key(bl,f,"location",Vector((pp.x,pp.y,.36)))
        pos[ia],pos[ib]=b_,a
    end=pos[st]; assert end==T["answer"],"cups answer is wrong"
    for i in range(3): key(cups[i],r0,"location",Vector((CX[pos[i]],cy,.98)))
    key(cups[st],drop,"location",Vector((CX[end],cy,.98))); key(cups[st],drop,"rotation_euler",(0,0,0))
    key(cups[st],drop+9,"location",Vector((CX[end],cy+.2,.98+1.6))); key(cups[st],drop+9,"rotation_euler",(.35,0,0))
    key(bl,drop+8,"location",Vector((CX[end],cy,.36)))
    for f,z in ((drop+13,1.0),(drop+18,.36),(drop+22,.6),(drop+26,.36)): key(bl,f,"location",Vector((CX[end],cy-.25,z)))
    o=torus((CX[end],cy-.2,.06),.75,.07,GLOW,(0,0,0)); show(o,drop+9); pulse(o,drop+9,r1+40,12)
else:
    GX=lambda i:(i%3-1)*1.98
    GZ=lambda i:7.0-(i//3)*1.42
    cube((0,.75,4.95),(6.4,.2,6.0),mat("EFE3E8" if THEME!="garden" else "FFFFFF",.7,coat=0),.05)
    for x in (-3.15,-.99,.99,3.15): cube((x,.1,4.95),(.16,1.3,6.1),ROSE,.05)
    for z in (1.95,3.4,4.82,6.24,7.95): cube((0,.1,z-.05),(6.45,1.35,.16),ROSE,.05)
    for x in (-3.0,3.0): cube((x,.1,.95),(.34,.9,1.95),ROSE,.1)
    def thing(what,x,z,odd):
        y=-.05
        if what=="ducks":
            f=-1 if odd else 1; Y=mat("FFD23F",.25,coat=1)
            return [ball((x,y,z+.3),.42,Y,(1.1,.8,.72)),ball((x+.24*f,y,z+.72),.27,Y),ball((x+.55*f,y,z+.68),.12,mat("F07F23",.4),(1.3,.9,.5)),ball((x+.33*f,y-.23,z+.8),.05,BLACK),ball((x-.42*f,y,z+.45),.14,Y)]
        if what=="clocks":
            o=[cyl((x,y,z+.52),.5,.3,mat("E4573D",.25,coat=1)),cyl((x,y-.16,z+.52),.4,.04,CREAM)]
            for ang,l in ((0,.3),(-math.pi/2 if odd else math.pi/2,.22)):
                h=cube((x+math.sin(ang)*l/2,y-.2,z+.52+math.cos(ang)*l/2),(.06,.03,l),INK,0); h.rotation_euler=(0,ang,0); o.append(h)
            return o+[ball((x+s_*.3,y,z+1.0),.13,GOLD) for s_ in (-1,1)]
        if what=="dice":
            o=[cube((x,y,z+.5),(.95,.8,.95),mat("FAF7EF",.25,coat=1),.12)]
            pips=[(-1,-1),(-1,1),(1,-1),(1,1),(0,0)] if odd else [(-1,-1),(-1,1),(1,-1),(1,1),(-1,0),(1,0)]
            return o+[cyl((x+a*.25,y-.41,z+.5+b_*.25),.085,.04,INK,bev=0) for a,b_ in pips]
        o=[cone((x,y,z+.25),.3,.42,.5,mat("5B8DD6",.6)),ball((x,y,z+.58),.44,mat("FFD9E8",.35,coat=1),(1,1,.62)),ball((x,y,z+.84),.27,mat("FFD9E8",.35,coat=1),(1,1,.7))]
        for q in range(4 if odd else 5): o.append(ball((x-.28+.14*q+(.07 if odd else 0),y-.4+abs(q-2)*.03,z+.6),.05,mat(("E4573D","2B4C8C","6BAF7A","F4B73B","7A4FB5")[q],.4)))
        return o+([] if odd else [ball((x,y,z+1.05),.12,mat("C8102E",.12,coat=1))])
    for i in range(12):
        thing(T["items"],GX(i),GZ(i)-.93,i==T["answer"])
        cyl((GX(i)-.72,-.62,GZ(i)+.1),.2,.06,CREAM,bev=.02); text(str(i+1),(GX(i)-.72,-.68,GZ(i)+.1),.24,INK,.02)
    def cell(i,m,a,b_=None,w=.06):
        o=torus((GX(i),-.75,GZ(i)-.45),.72,w,m); show(o,a,b_); return o
    for q,i in enumerate(range(12)): cell(i,CYAN,ru0+int(ruL*.3)+q*4,ru0+int(ruL*.3)+q*4+6)
    o=cell(T["guess"],RED,th0+10,p0); pulse(o,th0+10,p0)
    o=cell(T["answer"],GLOW,drop+4,None,.09); pulse(o,drop+4,r1+40,12)
LIFT=.95 if KIND in("spot","memory") else 0      # shelves stand higher, so nobody blocks the bottom row
if LIFT:
    up=empty((0,0,LIFT))
    for o in [o for o in bpy.data.objects if o not in GAME0 and o is not up and o.parent is None]: o.parent=up
    for x in (-3.0,3.0): cube((x,.1,LIFT/2),(.34,.9,LIFT+.1),ROSE,.05)
# confetti
cms=[mat(h,.35,emit=.6) for h in ("FF83BC","FFD166","7FE8FF","FAF7EF","912343")]
for i in range(150):
    o=cube((0,0,0),(.14,.03,.09),cms[i%5],0); show(o,burst,burst+70)
    v=Vector((random.uniform(-6,6),random.uniform(-4,1),random.uniform(1,8)))
    org=Vector((0,-.8,5.5))
    for s in range(0,71,7):
        t=s/FPS; key(o,burst+s,"location",org+v*(1-math.exp(-1.8*t))/1.8*1.6+Vector((0,0,-1.3*t*t)))
        key(o,burst+s,"rotation_euler",(t*random.uniform(2,8),t*random.uniform(2,8),t*3))

_before=set(bpy.data.objects)
# ---- Pinky, from the real artwork
def svg(name,depth,m):
    before=set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=f"{ROOT}/assets/{name}.svg")
    objs=list(set(bpy.data.objects)-before)
    for o in objs:
        o.data.extrude=depth; o.data.bevel_depth=depth*.5; o.data.bevel_resolution=8; put(o,m)
    return objs
PX,PY=-2.0*MS,-2.3
MOUTHS=[]; BLINK=[]; BROWS=[]
def mouth(who,x,y,z,w,side=0):
    """A smile that opens and closes with the voice."""
    cu=bpy.data.curves.new("smile","CURVE"); cu.dimensions="3D"; cu.bevel_depth=w*.085; cu.bevel_resolution=4; cu.use_fill_caps=True; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(2)
    for q,(a,b) in zip(sp.bezier_points,((-.85,.16),(0,-.2),(.85,.16))): q.co=(a*w,0,b*w); q.handle_left_type=q.handle_right_type="AUTO"
    sm=bpy.data.objects.new("smile",cu); S.collection.objects.link(sm); sm.location=(x,y-.03,z); cu.materials.append(mat("2A1018",.4))
    o=ball((x,y,z),1,mat("4A0F1C",.45,coat=.3)); tg=ball((x,y-w*.12,z-w*.2),1,mat("F4687E",.4,coat=.6)); te=cube((x,y-w*.17,z+w*.3),(w*1.0,w*.16,w*.16),mat("FFFDF6",.25,coat=1),.02)
    MOUTHS.append((who,sm,o,tg,te,w,z)); return [sm,o,tg,te]
def eye(x,y,z,r,iris,look):
    o=[ball((x,y,z),r,mat("FFFDF8",.45,coat=0),(1,.55,1.08)),ball((x+look,y-r*.42,z-r*.04),r*.6,mat(iris,.5,coat=0),(1,.32,1.05)),ball((x+look*1.15,y-r*.55,z-r*.04),r*.36,BLACK,(1,.3,1.05)),ball((x+look+r*.2,y-r*.66,z+r*.22),r*.15,mat("FFFFFF",.2,emit=3),(1,.4,1))]
    BLINK.append((o,z)); return o
body=svg("pinky_body",.0065,mat("FF7DBB",.2,coat=1)); mane=svg("pinky_mane",.0095,mat("B0357A",.28,coat=1))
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
e_=PP(188,146,.2); eyes=eye(e_.x,e_.y,e_.z,.19,"7A2B5E",-.02)
q=PP(188,146,.2); br=cube((q.x+.07,q.y-.02,q.z+.29),(.27,.07,.06),mat("8E2F63",.3),.028); br.rotation_euler=(0,-.12,0); adopt(br,pinky); BROWS.append(("pinky",br))
q=PP(150,206,.27); 
for o in mouth("pinky",q.x,q.y,q.z,.16): adopt(o,pinky)
cheek=ball(PP(178,180,.17),.11,mat("E0407F",.5,coat=0),(1,.3,.7))
for o in eyes+[cheek]: adopt(o,pinky)
cyl((PX,PY,.11),.8,.22,mat("9C3871",.25,coat=1),(0,0,0),.08); torus((PX,PY,.22),.62,.05,GOLD,(0,0,0))

# ---- who is talking when
_eyes=[]
WHO={"toaster":"crumbs","duck":"admiral","clock":"tock","cactus":"prickle","kettle":"steam","snowman":"frost","king":"king"}[FOE]
SAGA=any("lines" in b for b in T["beats"])
TALK=[(b["id"],l["who"],int(l["start"]*FPS)+1,int(l["end"]*FPS)+1,l.get("shot")) for b in T["beats"] for l in b.get("lines",[])]
# ---- the rival
TX,TY=2.0*MS,-2.3
toast=empty((TX,TY,0)); items=[]; pops=[]
IRIS={"crumbs":"3F7FB5","admiral":"3B8C5A","tock":"B5652B","prickle":"8C4FC2","steam":"2F6F8F","frost":"3D78C9","king":"7FA9D6"}[WHO]
def face(z,y,w=.28,r=.16,brow=BLACK,mo=.36,mw=.24,lips=True):
    o=[]
    for dx in (-w,w):
        o+=eye(TX+dx*1.06,y,z,r*1.24,IRIS,.03*-MS)
        b_=cube((TX+dx*1.06,y-.09,z+r*1.95),(r*1.8,.07,.07),brow,.03); b_.rotation_euler=(0,(.11 if WHO in("crumbs","prickle") else -.1)*(1 if dx<0 else -1),0); o.append(b_); BROWS.append((WHO,b_))
    return o+(mouth(WHO,TX,y-.02,z-mo-.03,mw) if lips else [])
def pop(parts,dz):
    for q in parts[1:]: adopt(q,parts[0])
    adopt(parts[0],toast); pops.append((parts[0],dz))
if FOE=="toaster":
    items=[cube((TX,TY,.82),(1.55,1.0,1.3),CHROME,.42),cube((TX,TY,.14),(1.62,1.06,.22),BLACK,.08),cube((TX-.3,TY,1.465),(.24,.66,.05),BLACK,.02),cube((TX+.3,TY,1.465),(.24,.66,.05),BLACK,.02),
     cube((TX+.84,TY,.9),(.18,.22,.1),BLACK,.04),cyl((TX+.45,TY-.53,.42),.09,.08,mat("C8102E",.2))]+face(.98,TY-.5)
    for dx in (-.3,.3): pop([cube((TX+dx,TY,1.05),(.14,.58,.62),CRUST,.06),cube((TX+dx,TY-.02,1.05),(.15,.5,.54),CRUMB,.05)],.72)
elif FOE=="duck":
    Y=mat("FFD23F",.25,coat=1); O_=mat("F07F23",.35)
    items=[ball((TX,TY,.62),.78,Y,(1.05,.95,.8)),ball((TX,TY-.05,1.55),.56,Y),ball((TX,TY-.6,1.36),.24,O_,(1.35,.9,.45)),ball((TX-.78,TY,.72),.3,Y,(.4,.9,.7)),ball((TX+.78,TY,.72),.3,Y,(.4,.9,.7))]+face(1.68,TY-.46,.23,.14,lips=False)
    beak=ball((TX,TY-.56,1.29),.2,mat("D9661A",.35),(1.25,.9,.34)); items.append(beak)
    pop([cone((TX,TY,2.25),.3,.02,.6,mat("7A4FB5",.4)),ball((TX,TY,2.56),.09,CREAM)],.55)
elif FOE=="clock":
    C_=mat("2BA6A0",.25,coat=1)
    items=[cyl((TX,TY,.98),.8,.55,C_),cyl((TX,TY-.28,.98),.67,.06,CREAM)]+[cyl((TX+d_*.5,TY,.16),.1,.36,GOLD,(0,d_*-.5,0)) for d_ in (-1,1)]+face(1.12,TY-.34,.25,.15)
    for a in range(12): items.append(ball((TX+math.sin(a*math.tau/12)*.58,TY-.33,.98+math.cos(a*math.tau/12)*.58),.035,INK))
    for d_ in (-1,1): pop([ball((TX+d_*.45,TY,1.82),.27,GOLD,(1,1,.75)),ball((TX+d_*.45,TY,2.06),.06,BLACK)],.45)
elif FOE=="cactus":
    G_=mat("3F9B57",.55,coat=.2)
    items=[cone((TX,TY,.3),.42,.58,.6,mat("D9703F",.6)),torus((TX,TY,.6),.57,.07,mat("D9703F",.6),(0,0,0)),ball((TX,TY,1.4),.56,G_,(1,.95,1.65))]
    for d_ in (-1,1): items+=[ball((TX+d_*.68,TY,1.25),.2,G_,(1.5,1,1)),ball((TX+d_*.88,TY,1.55),.2,G_,(1,1,1.9))]
    for i in range(46):
        a,z=random.uniform(-1.4,1.4),random.uniform(.8,2.1); r_=.56*math.sqrt(max(.05,1-((z-1.4)/.93)**2)); items.append(cone((TX+math.sin(a)*r_,TY-math.cos(a)*r_*.95,z),.018,.002,.13,CREAM,(math.pi/2,0,a),0))
    items+=face(1.62,TY-.5,.23,.14)
    pop([ball((TX,TY,2.36),.14,mat("FFD166",.5))]+[ball((TX+math.cos(a*math.tau/6)*.2,TY+math.sin(a*math.tau/6)*.2,2.34),.13,mat("FF6FA8",.5),(1,1,.5)) for a in range(6)],.6)
elif FOE=="kettle":
    K_=mat("D8343A",.2,coat=1)
    items=[ball((TX,TY,.8),.82,K_,(1,.95,.88)),cyl((TX,TY,.1),.66,.14,CHROME,(0,0,0)),torus((TX,TY,1.55),.55,.07,BLACK),]+face(.98,TY-.68)
    sp=cone((TX-MS*.95,TY,1.05),.2,.11,.8,K_,(0,-MS*.8,0)); items.append(sp)
    pop([cyl((TX,TY,1.5),.4,.1,CHROME,(0,0,0)),ball((TX,TY,1.63),.11,BLACK)],.6)
elif FOE=="king":
    K_=mat("8C8F9C",.35,coat=.6); E_=mat("CFE8FF",.4,emit=5)
    items=[cyl((TX,TY,.12),.72,.24,K_,(0,0,0)),cone((TX,TY,1.05),.6,.3,1.7,K_),torus((TX,TY,1.75),.36,.09,K_,(0,0,0)),cone((TX,TY,2.1),.3,.5,.6,K_)]+[ball((TX+d_*.17,TY-.4,2.12),.075,E_) for d_ in (-1,1)]
    for d_ in (-1,1): q=cube((TX+d_*.18,TY-.42,2.27),(.24,.06,.06),BLACK,.02); q.rotation_euler=(0,-.3*d_,0); items.append(q); BROWS.append((WHO,q))
    items+=mouth(WHO,TX,TY-.42,1.93,.15)
    pop([cyl((TX,TY,2.48),.46,.16,K_,(0,0,0),.03)]+[cone((TX+math.cos(a*math.tau/7)*.4,TY+math.sin(a*math.tau/7)*.4,2.7),.12,.01,.34,K_) for a in range(7)],.35)
else:
    W_=mat("FFFFFF",.75,coat=0)
    items=[ball((TX,TY,.6),.72,W_),ball((TX,TY,1.55),.52,W_),cone((TX,TY-.72,1.5),.1,.01,.55,mat("F07F23",.5),(math.pi/2,0,0)),torus((TX,TY,1.14),.42,.1,mat("C8323C",.8,coat=0),(0,0,0)),cube((TX+.3,TY-.42,.86),(.18,.1,.5),mat("C8323C",.8,coat=0),.04)]+[ball((TX,TY-.7,z),.06,BLACK) for z in (.45,.7)]+face(1.62,TY-.44,.2,.12,mo=.27,mw=.17)
    pop([cyl((TX,TY,2.02),.52,.06,INK,(0,0,0)),cyl((TX,TY,2.3),.33,.55,INK,(0,0,0)),torus((TX,TY,2.1),.335,.04,mat("C8323C",.6),(0,0,0))],.55)
for o in items: adopt(o,toast)

# ---- what they're playing for
cake=empty((0,-2.9,0)); plate=cyl((0,-2.9,.05),.75,.1,CREAM,(0,0,0),.04); P=[plate]
if STAKE=="cake":
    for z,h,m in ((.22,.22,mat("B5653A",.8,coat=0)),(.37,.08,mat("F2B8CF",.4)),(.5,.18,mat("B5653A",.8,coat=0)),(.64,.1,mat("FF83BC",.25,coat=1))): P.append(cube((0,-2.9,z),(.8,.55,h),m,.035))
    P+=[ball((.05,-2.9,.82),.13,mat("B3123B",.12,coat=1)),torus((.09,-2.9,.98),.09,.012,mat("3E6B2F",.5))]
elif STAKE=="trophy": P+=[cyl((0,-2.9,.2),.3,.2,INK,(0,0,0)),cyl((0,-2.9,.42),.08,.3,GOLD,(0,0,0)),cone((0,-2.9,.86),.2,.42,.62,GOLD)]+[torus((d_*.42,-2.9,.88),.17,.045,GOLD) for d_ in (-1,1)]
elif STAKE=="icecream":
    P+=[cone((0,-2.9,.42),.12,.36,.62,mat("D9A05B",.7))]+[ball(l,.3,mat(c,.45)) for l,c in (((-.18,-2.95,.86),"FF9CC8"),((.18,-2.95,.86),"BFE8C9"),((0,-2.9,1.2),"FFF3D6"))]+[ball((0,-2.95,1.53),.1,mat("C8102E",.12,coat=1))]
elif STAKE=="donut":
    dn=[torus((0,-2.9,.62),.36,.2,mat("D9A05B",.6)),torus((0,-2.99,.62),.36,.18,mat("FF83BC",.2,coat=1))]
    P+=dn+[ball((math.cos(a)*.36,-3.17,.62+math.sin(a)*.36),.035,mat(random.choice(("FFD166","7FE8FF","FFFFFF")),.4)) for a in [i*.45 for i in range(14)]]
elif STAKE=="photo":
    P+=[cube((0,-2.9,.75),(1.0,.05,1.15),CREAM,.02),cube((0,-2.94,.84),(.82,.03,.8),mat("8FA3B8",.6),0),ball((.12,-2.96,.74),.17,PINK,(1,.15,1.5)),ball((.12,-2.965,1.0),.1,PINK,(1,.15,1.2))]
elif STAKE=="key": P+=[torus((0,-2.9,1.05),.22,.065,GOLD),cube((0,-2.9,.5),(.11,.1,.75),GOLD,.02),cube((.14,-2.9,.22),(.2,.1,.1),GOLD,.02),cube((.12,-2.9,.4),(.16,.1,.1),GOLD,.02)]
elif STAKE=="paint": P+=[cyl((0,-2.9,.45),.4,.7,CHROME,(0,0,0),.03),cyl((0,-2.9,.81),.36,.04,PINK,(0,0,0),0),ball((.33,-3.12,.62),.09,PINK,(1,.6,3))]
elif STAKE=="lantern": P+=[cyl((0,-2.9,.17),.36,.14,INK,(0,0,0)),cyl((0,-2.9,.58),.27,.68,mat("FFC76B",.3,emit=4),(0,0,0)),cone((0,-2.9,1.05),.38,.12,.26,INK),torus((0,-2.9,1.3),.17,.03,INK)]
elif STAKE=="note":
    P+=[cube((0,-2.9,.72),(.95,.04,1.15),mat("FFF6DA",.8,coat=0),.01)]; q=text(T.get("note","3:07"),(0,-2.94,.74),.3 if len(T.get("note","3:07"))<6 else .2,INK,.005); P.append(q)
else: P+=[cyl((0,-2.9,.32),.42,.36,GOLD,(0,0,0),.03)]+[cone((math.cos(a*math.tau/7)*.38,-2.9+math.sin(a*math.tau/7)*.38,.66),.13,.01,.36,GOLD) for a in range(7)]+[ball((math.cos(a*math.tau/7)*.38,-2.9+math.sin(a*math.tau/7)*.38,.88),.05,mat("E4573D",.1,coat=1)) for a in range(7)]
for o in P: adopt(o,cake)
def toy(k_,x,y,c,turn=0):
    if k_=="die":
        o=cube((x,y,.24),(.48,.48,.48),mat(c,.2,coat=1),.07); o.rotation_euler=(0,0,turn); g=[ball((dx,-.24,dz),.05,CREAM if c!="FAF7EF" else INK,(1,.4,1)) for dx,dz in ((-.12,-.12),(.12,.12),(0,0),(-.12,.12),(.12,-.12))]+[ball((0,0,.24),.06,CREAM if c!="FAF7EF" else INK,(1,1,.4))]
        for q in g: q.parent=o
    elif k_=="pawn":
        m_=mat(c,.2,coat=1); cone((x,y,.3),.24,.1,.5,m_); cyl((x,y,.05),.28,.1,m_,(0,0,0),.03); ball((x,y,.64),.17,m_)
    elif k_=="disc": m_=mat(c,.2,coat=1); cyl((x,y,.07),.32,.14,m_,(0,0,0),.05); torus((x,y,.14),.2,.02,m_,(0,0,0))
    else: ball((x,y,.17),.17,mat(c,.05,coat=1))
if not SY and not SZ:
    rt=random.Random(int(T.get("ep",0) or 0)); cs=["FF5FAE","F4B73B","2BA6A0","E4573D","FAF7EF","5B8DD6"]; rt.shuffle(cs); ks=["die","pawn","disc","marble","pawn","die","marble","disc"]; rt.shuffle(ks)
    for i,(x,y) in enumerate(((-3.0,-4.3),(3.05,-4.4),(-1.0,-4.6),(1.05,-4.75),(-2.35,-5.5),(2.3,-5.4),(-3.3,-2.0),(3.35,-1.9))): toy(ks[i],x+rt.uniform(-.15,.15),y+rt.uniform(-.2,.2),cs[i%6],rt.uniform(-.7,.7))
stage=empty((0,0,0)); bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o not in _before and o is not stage and o.parent is None]: o.parent=stage
stage.location=(0,SY,SZ)

def hop(o,x,y,z,a,b,h,step=14):
    for i,f in enumerate(range(a,b,step//2)):
        up=i%2; key(o,f,"location",Vector((x,y,z+(h if up else 0))))
        key(o,f,"scale",Vector((.96,.96,1.07) if up else (1.05,1.05,.93)))
    key(o,b,"location",Vector((x,y,z))); key(o,b,"scale",Vector((1,1,1)))
def idle(o,a,b):
    for i,f in enumerate(range(a,b,18)): key(o,f,"scale",Vector((1,1,1.025) if i%2 else (1,1,.985)))
idle(pinky,1,B["reveal"][0]); idle(toast,1,B["gag"][0])
if not SAGA: hop(toast,TX,TY,0,h0,h0+28,.3)
if not SAGA: hop(pinky,PX,PY,.22,B["stakes"][0],B["stakes"][0]+28,.3)
for i,f in enumerate(range(s0,s1-16,16)):
    key(cake,f,"rotation_euler",(0,0,(f-s0)/(s1-s0)*math.tau))
key(cake,s1,"rotation_euler",(0,0,math.tau))
if T.get("eaten"):
    for o in P[1:]: key(o,1,"hide_render",False); key(o,g0-2,"hide_render",True)
hop(pinky,PX,PY,.22,burst,r1,.8)
key(pinky,burst,"rotation_euler",(0,0,0)); key(pinky,burst+28,"rotation_euler",(0,0,math.tau))
if not SAGA:
    for i in range(20): key(toast,g0+i*2,"rotation_euler",(0,(-1)**i*.11,0))
    key(toast,g0+42,"rotation_euler",(0,0,0))
for bid,who,a,b_,_ in TALK:   # a voice in the dark: two pale eyes
    if who=="king" and WHO!="king" and T.get("blackout"):
        for d_ in (-1,1): q=ball((d_*.26,-1.6+SY,4.3+SZ),.13,mat("DDF0FF",.4,emit=9),(1,.5,.62)); q.rotation_euler=(0,.25*d_,0); show(q,a-6)
ENV={(b["id"],int(l["start"]*FPS)+1):l.get("env") or [] for b in T["beats"] for l in b.get("lines",[])}
def lin_keys(o):
    for c in (o.animation_data.action.fcurves if o.animation_data and o.animation_data.action else []):
        for q in c.keyframe_points: q.interpolation="LINEAR"
for who,sm,o,tg,te,w,mz in MOUTHS:      # shut unless speaking, then as open as the voice is loud
    for q in (o,tg,te): key(q,1,"hide_render",True)
    key(sm,1,"hide_render",False); n_=o.location.copy(); n2=te.location.copy(); n3=tg.location.copy()
    for bid,wh,a,b_,_ in TALK:
        if wh!=who: continue
        env=ENV[(bid,a)]
        for q in (o,tg,te): key(q,a,"hide_render",False); key(q,b_+1,"hide_render",True)
        key(sm,a,"hide_render",True); key(sm,b_+1,"hide_render",False)
        for f in range(a,b_+1):
            i=f-a; e=max(env[i:i+2] or [0]); wide=.8+.2*math.sin(i*1.7+len(bid)); h=w*(.14+.62*e)
            key(o,f,"scale",Vector((w*wide,w*.22,h))); key(tg,f,"scale",Vector((w*wide*.62,w*.16,h*.42))); key(tg,f,"location",n3+Vector((0,0,w*.2-h*.48)))
            key(te,f,"scale",Vector((wide*.92,1,min(1,max(.05,e*1.1))))); key(te,f,"location",n2+Vector((0,0,h*.72-w*.3)))
if FOE=="duck":
    z0=beak.location.copy()
    for bid,wh,a,b_,_ in TALK:
        if wh=="admiral":
            for f in range(a,b_+2): e=(ENV[(bid,a)][f-a:f-a+2] or [0]); key(beak,f,"location",z0+Vector((0,0,-.13*max(e) if f<=b_ else 0)))
for i,(g_,z) in enumerate(BLINK):
    for o in g_:
        s_=o.scale.copy(); f=30+(i//2)*23
        while f<N: key(o,f,"scale",s_); key(o,f+2,"scale",Vector((s_.x,s_.y,s_.z*.06))); key(o,f+4,"scale",s_); f+=61+(f*7)%37
for who,o in BROWS:      # brows jump at the start of a line and settle
    z=o.location.copy(); r=o.rotation_euler.copy()
    for bid,wh,a,b_,_ in TALK:
        if wh==who: key(o,a-1,"location",z); key(o,a+3,"location",z+Vector((0,0,.09))); key(o,min(b_,a+14),"location",z+Vector((0,0,.03))); key(o,b_+3,"location",z)
for bid,who,a,b_,_ in TALK:   # the whole body follows the voice
    o=pinky if who=="pinky" else toast if who==WHO else None
    if o is None or (o is pinky and bid=="reveal"): continue
    env=ENV[(bid,a)]; amp=.05 if o is pinky else .06; key(o,a-3,"rotation_euler",(0,0,0)); e_=0
    for f in range(a,b_,2):
        i=f-a; e_=e_*.55+.45*max(env[i:i+2] or [0]); key(o,f,"rotation_euler",(-.05*e_,amp*math.sin(i*.23+len(bid)),.05*math.sin(i*.11)))
        if bid!="rules": key(o,f,"scale",Vector((1-.022*e_,1-.022*e_,1+.05*e_)))
    key(o,b_+4,"rotation_euler",(0,0,0)); key(o,b_+4,"scale",Vector((1,1,1)))
for o,dz in pops:
    z=o.location.copy(); pop_=g0+int((g1-g0)*.72)
    for f,d in ((1,0),(pop_,0),(pop_+6,dz*1.8),(pop_+12,dz*.85),(pop_+16,dz)): key(o,f,"location",z+Vector((0,0,d)))

# ---- camera
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera=cam
cam.data.lens=55; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=.9
target=empty((0,0,4)); focus=empty((0,0,4)); cam.data.dof.focus_object=focus
t=cam.constraints.new("TRACK_TO"); t.target=target; t.track_axis="TRACK_NEGATIVE_Z"; t.up_axis="UP_Y"
def shot(f,pos,look,foc=None):
    key(cam,f,"location",Vector(pos)); key(target,f,"location",Vector(look)); key(focus,f,"location",Vector(foc or look))
def near(f,pos,look,foc=None):   # shots of the characters: follow them if they're on the podium or swapped sides
    m=lambda v:(v[0]*MS,v[1]+SY,v[2]+SZ); shot(f,m(pos),m(look),m(foc or look))
if NEW: pass
elif KIND=="cups":
    WIDE=((0,-21,6.4),(0,0,2.9),(0,-.6,1.5)); PUSH=((0,-18.8,5.8),(0,0,2.8),(0,-.6,1.4)); TH=((0,-17.5,7.4),(0,-.4,1.9),(0,-.9,1)); TH2=((0,-16.6,7.2),(0,-.4,1.8),(0,-.9,1)); RV=((T["answer"]-1)*2.25,)
    REV=((RV[0]*.9,-14,4.2),(RV[0]*.7,-.6,1.7),(RV[0],-.9,.6)); REV2=((RV[0]*.6,-13.4,3.9),(RV[0]*.75,-.6,1.6),(RV[0],-.9,.6))
elif KIND=="spot":
    WIDE=((0,-21,4.9),(0,-.5,4.2),(0,-.6,4.4)); PUSH=((0,-19.6,4.7),(0,-.5,4.3),(0,-.6,4.4)); TH=((2.4*MS,-18.5,4.2),(.3*MS,-.5,4.1),(0,-.5,4)); TH2=((2*MS,-18,4.2),(.3*MS,-.5,4.1),(0,-.5,4))
    ax,az=GX(T["answer"]),GZ(T["answer"])-.45; REV=((ax*1.4,-11,az+.2),(ax*.8,-.3,az+.3),(ax,-.4,az)); REV2=((ax*1.2,-10.2,az+.1),(ax*.85,-.3,az+.25),(ax,-.4,az))
else:
    WIDE=((0,-21,4.9),(0,-.5,4.2),(0,-.6,3.6)); PUSH=((0,-19.5,4.6),(0,-.5,4.2),(0,-.3,4)); TH=((3,-16,4.2),(.8,0,4),(1.6,0,3.7)); TH2=((2.6,-15,4.2),(.8,0,4),(1.6,0,3.7))
    if tline[0][0]+tline[-1][0]<6: TH,TH2=[tuple((-v[0],)+v[1:] for v in q) for q in (TH,TH2)]
    REV=((-3,-17,4.6),(0,-.5,4.3),(0,-.3,4)); REV2=((-2.2,-16,4.4),(-.2,-.5,4.2),(0,-.3,4))
if LIFT:
    hi=lambda v,back=0,z=LIFT: tuple((a[0],a[1]-(back if i==0 else 0),a[2]+z) for i,a in enumerate(v))
    WIDE,PUSH=hi(WIDE,2.2,.5),hi(PUSH,2.2,.5); TH,TH2,REV,REV2=map(hi,(TH,TH2,REV,REV2))
# four different openings, so no two videos in a day start on the same picture
hm=h0+max(20,(h1-h0)//2)
if SAGA: pass
elif CAM==0:
    near(1,(5,-13,2.6),(1.5,-1,3),(1.8,-2,1.5)); near(12,(4,-13.5,3),(1.2,-.8,3.1),(1.6,-1.5,2)); near(h1-20,(2.5,-14,3.8),(1.2,0,3.4),(1.2,0,3.4))
elif CAM==1:
    near(1,(2.6,-7.6,1.5),(2,-2.3,1.55),(2,-2.9,1.2)); near(hm,(3.4,-9.5,1.8),(1.9,-2.3,1.7),(2,-2.9,1.2)); near(h1-20,(4,-11.5,2.4),(1.4,-2,2.1),(2,-2.7,1.2))
elif CAM==2:
    near(1,(-4.6,-8.6,2.2),(-1.9,-2.3,1.8),(-2,-2.6,1.6)); near(hm-6,(-4,-8.4,2.1),(-1.7,-2.3,1.8),(-2,-2.6,1.6)); near(hm+5,(1.2,-8.4,1.7),(2,-2.3,1.6),(2,-2.9,1.2)); near(h1-20,(2,-9,1.9),(1.9,-2.3,1.6),(2,-2.9,1.2))
else:
    shot(1,(6*MS,-15,10.5),(0,-1,2.4),(0,-2,1.4)); shot(h1-20,(-3*MS,-17,7.5),(0,-1,3.2),(0,-1.5,2.6))
if not SAGA: near(s0+6,(0,-14,3.2),(0,-2.5,2),(0,-3.2,.6)); near(s1-20,(-1,-13,3),(-.3,-2.5,1.9),(0,-3.2,.6)); near(s1-8,(-5,-10,2.2),(-1.8,-2.3,1.7),(-2,-2.5,1.5))
shot(ru0+(2 if SAGA else 14),*WIDE); shot(ru1,*PUSH); shot(th0+14,*TH); shot(th1,*TH2); shot(p0+14,*WIDE); shot(p1,*PUSH)
shot(drop+14,*REV); shot(count,*REV2); shot(burst+16,(1.5,WIDE[0][1]-.5,WIDE[0][2]+.1),WIDE[1],WIDE[2]); shot(B["lesson"][0 if SAGA else 1]-(.6 if SAGA else 0),(.5,WIDE[0][1]+1,WIDE[0][2]-.1),WIDE[1],WIDE[2])
if not SAGA: near(g0+14,(3.6,-11,2.5),(1.8,-2.2,1.8),(2,-2.9,1)); near(g1-6,(3,-10.5,2.4),(1.8,-2.2,1.9),(2,-2.9,1))
CUTS=[]
if SAGA:   # story beats are cut like a film: each line gets its own shot
    VIEW={"pinky":[((-4.5,-9.2,2.2),(-1.9,-2.3,1.8)),((-.9,-8.8,1.5),(-1.95,-2.3,1.85)),((-3,-10.5,3.2),(-1.7,-2.3,1.6))],
     "rival":[((3.9,-9.4,2.1),(1.9,-2.3,1.5)),((1.0,-8.4,1.3),(1.95,-2.3,1.5)),((3.2,-10.6,3.3),(1.7,-2.3,1.3))],
     "wide":[((1.2,-14,3.0),(0,-2.4,2.0)),((-1.4,-13.4,2.6),(0,-2.4,1.9))],"prize":[((.8,-8.0,1.7),(0,-2.9,.8)),((-.7,-7.6,1.5),(0,-2.9,.8))]}
    seen_={}
    def cutto(f,g,v):
        if v=="board": a=WIDE; b_=PUSH
        else:
            i=seen_.get(v,(int(T.get("ep",0))+len(v))%2); seen_[v]=i+1; pos,look=VIEW[v][i%len(VIEW[v])]
            pos=tuple(w+(q-w)*(.86 if v in("pinky","rival") else .92) for q,w in zip(pos,look)); m=lambda q:(q[0]*MS,q[1]+SY,q[2]+SZ); a=(m(pos),m(look),m(look)); p2=tuple(q*.88+w*.12 for q,w in zip(pos,look)); b_=(m(p2),m(look),m(look))
        if f==1:      # the very first picture is a fast push in, so the video starts moving at once
            far=tuple(w+(q-w)*1.45 for q,w in zip(a[0],a[1])); shot(1,far,a[1],a[2]); shot(9,*a)
        else: shot(f-.5,*a)
        shot(g-.6,*b_); CUTS.append(f)
    for i,(bid,who,a,b_,v) in enumerate(TALK):
        if bid not in("hook","stakes","lesson","gag"): continue
        nxt=TALK[i+1][2] if i+1<len(TALK) and TALK[i+1][0]==bid else {"hook":s0,"stakes":ru0,"lesson":g0,"gag":B["cta"][0]}[bid]
        st0={"hook":1,"stakes":s0,"lesson":B["lesson"][0],"gag":g0}[bid] if i==0 or TALK[i-1][0]!=bid else a
        cutto(st0,nxt,v or ("pinky" if who=="pinky" else "rival" if who==WHO else "wide"))
    shot(ru0-.5,*WIDE); CUTS.append(ru0); f=B["cta"][0]; shot(f-.5,*WIDE); shot(N,*PUSH); CUTS.append(f)
else: shot(B["cta"][0]+16,*WIDE); shot(N,*PUSH)

for loc,en,sz,col,look in (((-6.5,-8,10),2300,1.5,KEYC,(0,-1,2)),((9,-7,4),260,6,(.72,.8,1),(0,0,3)),((6,3,9),1700,1.2,(1,.45,.7) if THEME in("parlour","night") else (1,.9,.8),(0,-1,3)),((-7,3,6),1300,1.2,(.5,.65,1),(0,-1,2)),((0,3,12),900,4,(1,.6,.75) if THEME=="parlour" else KEYC,(0,9,6))):
    L=bpy.data.lights.new("a","AREA"); L.energy=en; L.size=sz; L.color=col
    o=bpy.data.objects.new("a",L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    LAMPS=globals().get("LAMPS",[]); LAMPS.append(L)
S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
bg=S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=lin(WORLD); WS*=.55; bg.inputs[1].default_value=WS
if T.get("blackout"):   # the lights go out just before the last line of the story
    q=[x for x in TALK if x[0]=="gag"][-1]; DARK_T.append((q[2]-8,B["cta"][0]-1))
for a,b_ in DARK_T:
    for o_,path,v in [(L,"energy",L.energy) for L in LAMPS]+[(bg.inputs[1],"default_value",WS)]:
        for f,k in ((a-3,1),(a,.035),(b_-3,.035),(b_,1)): setattr(o_,path,v*k); o_.keyframe_insert(path,frame=f)
        setattr(o_,path,v)
S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Punchy"; S.view_settings.exposure={"parlour":.8,"night":.85,"kitchen":.55,"garden":.45,"beach":.12,"snow":.4}[THEME]

R=S.render; R.engine="CYCLES"; C=S.cycles
Q=int(os.environ.get('QUALITY','0')); SAMPLES,SCALE,BLUR=((40,100,True),(30,100,True),(22,100,True),(16,100,True),(12,100,True),(12,85,True))[Q]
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
        fast=[(1,32),(s0-2,s0+30),(s1-20,ru0+16),(ru1-2,th0+16),(th1-2,p0+16),*([(th0,p0+4)] if KIND=='cups' else []),(r0-2,count+4),(burst-2,burst+46),(L0-2,L0+16),(g0-2,g0+46),(pop-2,pop+18),(C0-2,C0+18)]
        if SAGA: fast=[(1,3),(ru1-2,th0+16),(th1-2,p0+16),*([(th0,p0+4)] if KIND=='cups' else []),(r0-2,count+4),(burst-2,burst+46),(pop-2,pop+18)]+[(c,c+1) for c in CUTS]+[(a-4,a+2) for a,b in DARK_T]
        full=lambda f: any(a<=f<=b for a,b in fast)
        last=None; drawn=0; skipped=[]
        for f in todo:
            n=f"{ROOT}/build/frames/{f:05d}.jpg"
            if last==f-1 and f<N and not full(f) and not full(f+1): skipped.append(f)      # smooth.py draws these
            else: render(f,f"frames/{f:05d}.jpg"); last=f; drawn+=1
        json.dump(skipped,open(f"{ROOT}/build/skipped.json","w")); print("DREW",drawn,"of",N,flush=True)
    else:
        for f in todo: render(f,f"frames/{f:05d}.jpg")
