import bpy,json,math,sys,os
from mathutils import Vector
timing,part,parts=sys.argv[sys.argv.index("--")+1:]
T=json.load(open(timing)); FPS=T["fps"]; N=T["frames"]
B={b["id"]:(int(b["start"]*FPS)+1,int(b["end"]*FPS)+1) for b in T["beats"]}
ROOT=os.getcwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable("io_curve_svg",default_set=True)
S=bpy.context.scene
def lin(h): return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(h,rough=.3,emit=0,coat=.5):
    m=bpy.data.materials.new(h); m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=lin(h); p.inputs["Roughness"].default_value=rough
    p.inputs["Coat Weight"].default_value=coat
    p.inputs["Emission Color"].default_value=lin(h); p.inputs["Emission Strength"].default_value=emit
    return m
PINK,DARK,ROSE,CREAM,PALE=mat("FF83BC"),mat("29252A"),mat("912343"),mat("FAF7EF",.7,coat=0),mat("F2B8CF")
def put(o,m,bev=0):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev:
        b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=5
    return o
def cube(loc,size,m,bev=.1):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object
    o.scale=[s/2 for s in size]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return put(o,m,bev)
def cyl(loc,r,d,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=loc,rotation=rot)
    bpy.ops.object.shade_smooth(); return put(bpy.context.object,m,.05)
def ball(loc,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=loc)
    bpy.ops.object.shade_smooth(); return put(bpy.context.object,m)
def key(o,f,path,val):
    setattr(o,path,val); o.keyframe_insert(path,frame=f)
def empty(loc):
    e=bpy.data.objects.new("e",None); S.collection.objects.link(e); e.location=loc; return e
def adopt(child,parent):
    bpy.context.view_layer.update(); child.parent=parent; child.matrix_parent_inverse=parent.matrix_world.inverted()

# floor, wall and board (cream empty holes; board raised clear of the characters)
cube((0,0,-.25),(60,60,.5),CREAM,0); cube((0,9,8),(60,.5,30),PALE,0)
X=lambda c:(c-3)*.8
Z=lambda r:2.95+r*.8
cube((0,.3,Z(2.5)),(6.1,.3,5.2),ROSE,.25)
for x in (-2.7,2.7): cube((x,.3,1.3),(.3,.3,2.6),ROSE,.08)
for c in range(7):
    for r in range(6): cyl((X(c),.12,Z(r)),.345,.08,CREAM)
def disc(c,r,m): return cyl((X(c),-.05,Z(r)),.34,.22,m)
for c,col in enumerate(T["board"]):
    for r,v in enumerate(col): disc(c,r,PINK if v=="P" else DARK)

# winning disc: hidden, then drops with a bounce
ac=T["answer"]-1; ar=len(T["board"][ac]); r0=B["reveal"][0]
win=disc(ac,ar,PINK)
key(win,1,"hide_render",True); key(win,r0,"hide_render",False)
for df,dz in ((0,4),(9,0),(12,.45),(15,0),(17,.12),(19,0)):
    key(win,r0+df,"location",Vector((X(ac),-.05,Z(ar)+dz)))
glow=mat("FFE4F0",emit=0)
e=glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f,v in ((r0+18,0),(r0+24,5),(r0+34,1.5),(r0+44,5)):
    e.default_value=v; e.keyframe_insert("default_value",frame=f)
for i in range(4):
    ring=cyl((X(i),-.2,Z(i)),.2,.04,glow)
    key(ring,1,"hide_render",True); key(ring,r0+18+i*2,"hide_render",False)

# Pinky, built from the real artwork silhouette
def svg(name,depth,y,m):
    before=set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=f"{ROOT}/assets/{name}.svg")
    objs=list(set(bpy.data.objects)-before)
    for o in objs:
        o.data.extrude=depth; o.data.bevel_depth=depth*.35; o.data.bevel_resolution=4
        put(o,m)
    return objs
parts_=svg("pinky_body",.004,0,PINK)+svg("pinky_mane",.0052,0,mat("C4548C"))
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(c) for o in parts_ for c in o.bound_box]
lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)])
k=2.6/(hi.y-lo.y)
pinky=empty((-1.7,-2.2,0))
art=empty((0,0,0))
for o in parts_: adopt(o,art)
art.scale=(k,k,k); art.rotation_euler=(math.pi/2,0,0)
art.location=(-(lo.x+hi.x)/2*k, 0, -lo.y*k)
bpy.context.view_layer.update()
art.parent=pinky
# place eyes using the artwork's own coordinates
def P(sx,sy,off):
    u=(sx-117)/(365-117); w=(376-sy)/376
    return Vector((-1.7+(-.5+u)*(hi.x-lo.x)*k, -2.2-off, max(0,(376-sy)/(376-40))*2.6))
for o in (ball(P(186,144,.18),.11,DARK),ball(P(182,139,.28),.035,CREAM),ball(P(143,189,.14),.09,mat("E974A3"))):
    adopt(o,pinky)
ped=cyl((-1.7,-2.2,.1),.85,.2,mat("9C3871"),(0,0,0))

# the smug toaster
toast=empty((1.7,-2.2,0))
items=[cube((1.7,-2.2,.75),(1.5,.9,1.2),mat("C9CDD3",.18),.35),
 cube((1.4,-2.2,1.36),(.22,.6,.08),DARK,.02),cube((2.0,-2.2,1.36),(.22,.6,.08),DARK,.02),
 ball((1.45,-2.68,.9),.1,DARK),ball((1.95,-2.68,.9),.1,DARK),
 cube((1.45,-2.7,1.07),(.34,.05,.07),DARK,.02),cube((1.95,-2.7,1.07),(.34,.05,.07),DARK,.02),
 cube((1.75,-2.68,.55),(.45,.05,.07),DARK,.02)]
for o in items: adopt(o,toast)
bread=cube((2.0,-2.2,1.0),(.16,.55,.7),mat("D9A05B",.8,coat=0),.12); adopt(bread,toast)

def hop(o,x,a,b,h,step=12):
    for i,f in enumerate(range(a,b,step//2)):
        key(o,f,"location",Vector((x,-2.2,h if i%2 else 0)))
    key(o,b,"location",Vector((x,-2.2,0)))
hop(pinky,-1.7,*B["hook"],.35); hop(toast,1.7,*B["story"],.3)
hop(pinky,-1.7,r0+20,B["reveal"][1],.9)
key(pinky,r0+20,"rotation_euler",(0,0,0)); key(pinky,B["reveal"][1],"rotation_euler",(0,0,math.tau))
g=B["gag"][0]
for i in range(16): key(toast,g+i*2,"rotation_euler",(0,(-1)**i*.12,0))
key(toast,g+34,"rotation_euler",(0,0,0))
key(bread,g,"location",bread.location.copy()); key(bread,g+30,"location",bread.location.copy())
key(bread,g+40,"location",bread.location+Vector((0,0,2.2))); key(bread,g+52,"location",bread.location.copy())

# camera: snap push-in for the hook, slow moves after
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera=cam
cam.data.lens=55; cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=1.4
target=empty((0,-1,2.6)); cam.data.dof.focus_object=target
t=cam.constraints.new("TRACK_TO"); t.target=target; t.track_axis="TRACK_NEGATIVE_Z"; t.up_axis="UP_Y"
def shot(f,pos,look):
    key(cam,f,"location",Vector(pos)); key(target,f,"location",Vector(look))
shot(1,(-3,-8,2),(-1.6,-2.2,1.8)); shot(14,(-2,-11,3),(-1.2,-2.2,2))
shot(B["story"][0]+10,(2.5,-11,2.5),(1.1,-2.2,1.6))
shot(B["puzzle"][0]+12,(0,-19,4.4),(0,-.5,4.2)); shot(B["puzzle"][1],(0,-18,4.2),(0,-.5,4.2))
shot(r0+30,(-2,-16,4.5),(0,-.5,4.2))
shot(g+12,(1.8,-10,2.2),(1.3,-2.2,1.5))
shot(B["cta"][0]+14,(0,-20,4.4),(0,-.5,4.2)); shot(N,(0,-19,4.4),(0,-.5,4.2))

for loc,en,sz,col in (((-6,-7,9),900,4,(1,.95,.92)),((7,-5,4),350,5,(1,.7,.85)),((0,4,9),700,3,(1,.55,.75))):
    L=bpy.data.lights.new("a","AREA"); L.energy=en; L.size=sz; L.color=col
    o=bpy.data.objects.new("a",L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,-1,2))-Vector(loc)).to_track_quat("-Z","Y").to_euler()
S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
bg=S.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=lin("FAF7EF"); bg.inputs[1].default_value=.35

R=S.render; R.engine="CYCLES"; C=S.cycles
C.samples=24; C.use_denoising=True; C.use_adaptive_sampling=True
R.resolution_x,R.resolution_y=1080,1920; R.fps=FPS; R.use_persistent_data=True
R.use_motion_blur=True; R.image_settings.file_format="JPEG"; R.image_settings.quality=95
p,n=int(part),int(parts)
for f in range(1+p,N+1,n):
    S.frame_set(f); R.filepath=f"{ROOT}/build/frames/{f:05d}.jpg"; bpy.ops.render.render(write_still=True)
