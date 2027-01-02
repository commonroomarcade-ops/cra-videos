"""kit.py : materials, shapes, characters and small props for the films. Everything is built to look made by hand."""
import bpy,bmesh,json,math,os,random
from mathutils import Vector,noise
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable("io_curve_svg",default_set=True)
S=bpy.context.scene; PI=math.pi; ROOT=os.getcwd()
def lin(h,a=1): return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(a,)
_M={}
def mat(h,rough=.45,coat=0,metal=0,emit=0,grain=9,bump=.03,wear=0,vary=.06,sss=0,sheen=0,fine=0,knit=0):
    """Painted, dyed or glazed by hand: uneven colour, uneven shine, a little relief, and paler edges where it has been handled."""
    k=(h,rough,coat,metal,emit,grain,bump,wear,vary,sss,sheen,fine,knit)
    if k in _M: return _M[k]
    m=bpy.data.materials.new(h); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n["Principled BSDF"]; c=lin(h)
    p.inputs["Base Color"].default_value=c; p.inputs["Roughness"].default_value=rough; p.inputs["Coat Weight"].default_value=coat; p.inputs["Coat Roughness"].default_value=.12; p.inputs["Metallic"].default_value=metal
    if sss: p.inputs["Subsurface Weight"].default_value=sss; p.inputs["Subsurface Radius"].default_value=(.5,.25,.2); p.inputs["Subsurface Scale"].default_value=.25
    if sheen: p.inputs["Sheen Weight"].default_value=sheen; p.inputs["Sheen Roughness"].default_value=.5
    if emit: p.inputs["Emission Color"].default_value=c; p.inputs["Emission Strength"].default_value=emit
    else:
        tc=n.new("ShaderNodeTexCoord"); a=n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=grain; a.inputs["Detail"].default_value=2; l.new(tc.outputs["Object"],a.inputs["Vector"])
        big=n.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value=1.7; big.inputs["Detail"].default_value=0; l.new(tc.outputs["Object"],big.inputs["Vector"])
        r=n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value=max(.04,rough*.7); r.inputs["To Max"].default_value=min(1,rough*1.35); l.new(a.outputs["Fac"],r.inputs["Value"]); l.new(r.outputs["Result"],p.inputs["Roughness"])
        hs=n.new("ShaderNodeHueSaturation"); hs.inputs["Color"].default_value=c; v=n.new("ShaderNodeMapRange"); v.inputs["From Min"].default_value=.3; v.inputs["From Max"].default_value=.7; v.inputs["To Min"].default_value=1-vary; v.inputs["To Max"].default_value=1+vary*.6; l.new(big.outputs["Fac"],v.inputs["Value"]); l.new(v.outputs["Result"],hs.inputs["Value"]); col=hs.outputs["Color"]
        if wear:
            g=n.new("ShaderNodeNewGeometry"); w=n.new("ShaderNodeValToRGB"); w.color_ramp.elements[0].position=.53; w.color_ramp.elements[1].position=.6; mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[7].default_value=tuple(min(1,x*.5+.3) for x in c[:3])+(1,)
            mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=wear; l.new(g.outputs["Pointiness"],w.inputs[0]); l.new(w.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],mx.inputs[0]); l.new(col,mx.inputs[6]); col=mx.outputs[2]
        l.new(col,p.inputs["Base Color"])
        if bump:
            b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=bump; b.inputs["Distance"].default_value=.04; l.new(a.outputs["Fac"],b.inputs["Height"]); last=b
            if fine:
                f=n.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value=fine; f.inputs["Detail"].default_value=0; l.new(tc.outputs["Object"],f.inputs["Vector"]); b2=n.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=.5; b2.inputs["Distance"].default_value=.02; l.new(f.outputs["Fac"],b2.inputs["Height"]); l.new(b.outputs["Normal"],b2.inputs["Normal"]); last=b2
            if knit:      # rows of stitches
                wv=[]
                for ax,sc_ in (("X",knit),("Z",knit*.8)): q=n.new("ShaderNodeTexWave"); q.bands_direction=ax; q.inputs["Scale"].default_value=sc_; q.inputs["Distortion"].default_value=.6; l.new(tc.outputs["Object"],q.inputs["Vector"]); wv.append(q)
                mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; l.new(wv[0].outputs["Fac"],mu.inputs[0]); l.new(wv[1].outputs["Fac"],mu.inputs[1]); b3=n.new("ShaderNodeBump"); b3.inputs["Strength"].default_value=.22; b3.inputs["Distance"].default_value=.05; l.new(mu.outputs[0],b3.inputs["Height"]); l.new(last.outputs["Normal"],b3.inputs["Normal"]); last=b3
            l.new(last.outputs["Normal"],p.inputs["Normal"])
    _M[k]=m; return m
def paint(h,**k): return mat(h,**{"rough":.38,"coat":.35,"bump":.03,**{a:b for a,b in k.items() if a!="wear"}})
def felt(h,**k): return mat(h,**{"rough":.95,"bump":.06,"sheen":.8,"vary":.08,**k})
def metal(h,rough=.24,**k): return mat(h,**{"rough":rough,"metal":1,"bump":.05,"vary":.1,**k})
def glow(h,e): return mat(h,emit=e)
def wood(h1="6E4128",h2="A76E45",stretch=(.5,7,7),rough=.45,coat=.15):
    k=("w",h1,h2,stretch,rough)
    if k in _M: return _M[k]
    m=bpy.data.materials.new("wood"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; p=n["Principled BSDF"]; p.inputs["Coat Weight"].default_value=coat; p.inputs["Coat Roughness"].default_value=.25
    tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=stretch; a=n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=1.3; a.inputs["Detail"].default_value=4; a.inputs["Distortion"].default_value=.7
    cr=n.new("ShaderNodeValToRGB"); e=cr.color_ramp.elements; e[0].position=.3; e[0].color=lin(h1); e[1].position=.72; e[1].color=lin(h2); r=n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value=rough*.75; r.inputs["To Max"].default_value=rough*1.4
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.3; b.inputs["Distance"].default_value=.04
    l.new(tc.outputs["Object"],mp.inputs[0]); l.new(mp.outputs[0],a.inputs["Vector"]); l.new(a.outputs["Fac"],cr.inputs[0]); l.new(cr.outputs[0],p.inputs["Base Color"]); l.new(a.outputs["Fac"],b.inputs["Height"]); l.new(b.outputs["Normal"],p.inputs["Normal"]); l.new(a.outputs["Fac"],r.inputs["Value"]); l.new(r.outputs["Result"],p.inputs["Roughness"]); _M[k]=m; return m
def clear(h="FFFFFF",shine=.9,tint=.97):
    """Thin glass: see-through, brighter towards the edges, no costly bending of light."""
    m=bpy.data.materials.new("glass"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.remove(n["Principled BSDF"]); o=n["Material Output"]; t=n.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value=tuple(x*tint for x in lin(h)[:3])+(1,)
    g=n.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=.03; f=n.new("ShaderNodeLayerWeight"); f.inputs[0].default_value=.22; mu=n.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=shine; l.new(f.outputs["Fresnel"],mu.inputs[0]); x=n.new("ShaderNodeMixShader"); l.new(mu.outputs[0],x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(g.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
INK=mat("1B1418",.35,coat=.4); BLACK=mat("120D12",.16,coat=1,bump=0); CREAM=paint("F3E8D2"); BRASS=metal("C99A4B",.28); CHROME=metal("D3D5D8",.2); WHITE=mat("FFFDF6",.35,coat=.6,bump=.03,vary=.03)

# ---- shapes
def put(o,m,bev=0,seg=3):
    o.data.materials.clear(); o.data.materials.append(m)
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=seg; b.limit_method="ANGLE"
    return o
def cube(loc,size,m,bev=.05,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=[s/2 for s in size]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=rot
    for p in o.data.polygons: p.use_smooth=bool(bev)
    return put(o,m,bev)
def cyl(loc,r,d,m,rot=(0,0,0),bev=.03,v=56):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=loc,rotation=rot); o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=.7); return put(o,m,bev)
def cone(loc,r1,r2,d,m,rot=(0,0,0),bev=.03,v=48):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r1,radius2=r2,depth=d,location=loc,rotation=rot); o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=.7); return put(o,m,bev)
def ball(loc,r,m,scale=None,seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=loc); o=bpy.context.object; bpy.ops.object.shade_smooth()
    if scale: o.scale=scale
    return put(o,m)
def torus(loc,R,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=loc,rotation=rot,major_radius=R,minor_radius=r,major_segments=56,minor_segments=14); o=bpy.context.object; bpy.ops.object.shade_smooth(); return put(o,m)
def mesh(name,V,F,mats,idx=None,smooth=False,loc=(0,0,0)):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); o.location=loc
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if idx: me.polygons.foreach_set("material_index",idx)
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(F))
    me.update(); return o
def lathe(loc,prof,m,seg=48,wob=0):
    """Turned on a wheel: a list of (radius, height) points spun round."""
    V=[]; F=[]; n=len(prof)
    for i in range(seg):
        a=i*2*PI/seg
        for r,z in prof: q=1+wob*noise.noise(Vector((math.cos(a)*1.3,math.sin(a)*1.3,z*1.5+loc[0]))); V.append((math.cos(a)*r*q,math.sin(a)*r*q,z))
    for i in range(seg):
        for j in range(n-1): a=i*n+j; b=((i+1)%seg)*n+j; F.append((a,b,b+1,a+1))
    o=mesh("turned",V,F,m,loc=loc); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=.75); o.select_set(False); return o
def boxes(L,mats,bev=0):
    """Many plain boxes as one object: (x,y,z centre, sx,sy,sz, material number)."""
    V=[]; F=[]; I=[]
    for x,y,z,a,b,c,k in L:
        i=len(V); a/=2; b/=2; c/=2; V+=[(x+p*a,y+q*b,z+r*c) for p in (-1,1) for q in (-1,1) for r in (-1,1)]
        F+=[tuple(i+j for j in f) for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]; I+=[k]*6
    o=mesh("boxes",V,F,mats,I)
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=2; o.data.polygons.foreach_set("use_smooth",[True]*len(F))
    return o
def text(body,loc,size,m,ext=.015,rot=(PI/2,0,0),font=None):
    cu=bpy.data.curves.new("t","FONT"); cu.body=body; cu.size=size; cu.align_x="CENTER"; cu.align_y="CENTER"; cu.extrude=ext
    if font: cu.font=font
    o=bpy.data.objects.new("t",cu); S.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; cu.materials.append(m); return o
def tube(pts,r,m,closed=False):
    cu=bpy.data.curves.new("tube","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True; sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1); sp.use_cyclic_u=closed
    for q,p in zip(sp.bezier_points,pts): q.co=p; q.handle_left_type=q.handle_right_type="AUTO"
    o=bpy.data.objects.new("tube",cu); S.collection.objects.link(o); cu.materials.append(m); return o
def empty(loc=(0,0,0)): e=bpy.data.objects.new("e",None); S.collection.objects.link(e); e.location=loc; return e
def adopt(c,p): bpy.context.view_layer.update(); c.parent=p; c.matrix_parent_inverse=p.matrix_world.inverted()
def cards(points,size,mats,rr,flat=0):
    """Thousands of leaves or petals as one object."""
    V=[]; F=[]; I=[]
    for p in points:
        a=Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1)*(1-flat))).normalized(); b=a.cross(Vector((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(0,1)))).normalized(); s=size*rr.uniform(.6,1.3); p=Vector(p); i=len(V)
        V+=[p-a*s,p-b*s*.55,p+a*s,p+b*s*.55]; F.append((i,i+1,i+2,i+3)); I.append(rr.randrange(len(mats)))
    return mesh("cards",V,F,mats,I)

def cap(r,ang,m,dx=0,dz=0):
    """A round patch lying on a ball of radius r, facing -y: irises, pupils and the light in an eye."""
    V=[(0,-r,0)]; F=[]; n=32; R=5
    for j in range(1,R+1):
        for i in range(n): a=i*2*PI/n; q=ang*j/R; V.append((r*math.sin(q)*math.cos(a),-r*math.cos(q),r*math.sin(q)*math.sin(a)))
    for i in range(n): F.append((0,1+(i+1)%n,1+i))
    for j in range(R-1):
        for i in range(n): a=1+j*n+i; b=1+j*n+(i+1)%n; F.append((a,b,b+n,a+n))
    o=mesh("cap",V,F,m,smooth=True); o.rotation_euler=(-dz,0,dx); return o
# ---- characters. Each stands on z=0 at the origin and faces the camera (-y).
#            brow slope, brow height, eyes shut, mouth, beaming (eyes closed in a smile)
MOODS={"calm":(-.02,0,0,"smile",0),"happy":(-.04,.05,0,"smile",0),"beam":(-.06,.07,1,"smile",1),"soft":(-.16,.03,0,"smile",0),"sad":(-.34,.02,0,"sad",0),"worried":(-.3,.05,0,"flat",0),"flat":(0,0,0,"flat",0),"cross":(.26,-.04,0,"flat",0),"wide":(-.06,.1,-.12,"o",0),"asleep":(-.06,-.01,1,"flat",0)}
class Char:
    def __init__(s,name): s.name=name; s.root=empty(); s.body=empty(); s.body.parent=s.root; s.parts=[]; s.mouths=[]; s.lids=[]; s.iris=[]; s.brows=[]; s.h=2.0; s.head=1.3; s.w=1.7; s.base=0; s.extra={}
    def own(s,*o):
        for q in o:
            if isinstance(q,(list,tuple)): s.own(*q)
            else: s.parts.append(q)
        return o[0] if len(o)==1 else o
    def done(s):
        for o in s.parts:
            if o.parent is None: adopt(o,s.body)
        return s
    def eye(s,x,y,z,r,iris,lid,side=-1,sd=0):
        """A big dark shiny bead with light in it. It closes to a soft curved line. side 1 is the far side of Pinky."""
        e=empty((x,y,z)); e.scale=(1,-side,1); s.own(e); g=empty(); g.parent=e; R=r*1.12
        bead=ball((0,0,0),R,mat("2B1A2C",.12,coat=1,bump=0,vary=0),(.84,.42,1.08)); holder=empty(); holder.scale=(.84,.42,1.08); holder.parent=g; glowc=cap(R*1.012,.5,mat(iris,.15,coat=1,bump=0,vary=0),0,-.62); glowc.parent=holder; glowc.scale=(1.15,1,.72)
        h1=ball((R*.26,-R*.4,R*.42),R*.29,glow("FFFFFF",1.6),(1,.3,1.1),20); h2=ball((-R*.3,-R*.4,-R*.36),R*.14,glow("FFFFFF",1.1),(1,.3,1),16)
        for q in (bead,h1,h2): q.parent=g
        ink=mat("2B1A2C",.4,bump=0); up=tube([(-R*.78,0,-R*.18),(0,0,R*.32),(R*.78,0,-R*.18)],R*.13,ink); dn=tube([(-R*.78,0,R*.12),(0,0,-R*.3),(R*.78,0,R*.12)],R*.13,ink)
        for q in (up,dn): q.parent=e; q.location=(0,-R*.3,0)
        s.lids.append((g,up,dn,sd,R)); return e
    def brow(s,x,y,z,w,m,sgn):
        b=tube([(-w*.62,0,-w*.1),(0,0,w*.1),(w*.62,0,-w*.1)],w*.13,m); b.location=(x,y,z); s.own(b); s.brows.append((b,Vector((x,y,z)),sgn)); return b
    def mouth(s,x,y,z,w,back=False):
        w*=.82; g=empty((x,y,z)); g.rotation_euler=(0,0,PI if back else 0); s.own(g); sh={}; ink=mat("3A1B2C",.45,bump=0)
        for k,P in {"smile":((-.8,.2),(0,-.24),(.8,.2)),"flat":((-.42,0),(0,.02),(.42,0)),"sad":((-.55,-.14),(0,.12),(.55,-.14))}.items(): o=tube([(a*w,0,b*w) for a,b in P],w*.095,ink); o.location=(0,-.03,0); o.parent=g; sh[k]=o
        o=ball((0,-.02,0),w*.24,mat("5A2136",.5,bump=0),(1,.3,1.1)); o.parent=g; sh["o"]=o
        n=28; V=[(0,0,0)]+[(math.cos(PI+i*PI/n),0,math.sin(PI+i*PI/n)) for i in range(n+1)]; V=[(a,0,(b-.04 if b<0 else 0)) for a,_,b in V]; F=[(0,i,i+1) for i in range(1,n+1)]      # an open smile: flat on top, round underneath
        hole=mesh("open",V,F,mat("5A2136",.5,bump=0)); m=hole.modifiers.new("s","SOLIDIFY"); m.thickness=.12; bv=hole.modifiers.new("b","BEVEL"); bv.width=.05; bv.segments=3
        tg=ball((0,0,0),1,mat("FF8FA0",.45,coat=.3,bump=0),seg=24)
        for q in (hole,tg): q.parent=g
        s.mouths.append((sh,hole,tg,w)); return g
def cap2(r,m): return ball((0,0,0),r,m,seg=24)
def blush(c,x,y,z,r,h="FF8E9E"): return c.own(ball((x,y,z),r,mat(h,.8,bump=0,vary=0),(1,.16,.62),20))
def face(c,z,y,gap,r,iris,lid,brow,mz,mw,x=0,mouth=True,my=0,by=0,bz=1.75,bl=True):
    for d in (-1,1):
        c.eye(x+d*gap,y,z,r,iris,lid,sd=d); c.brow(x+d*gap*1.05,y-r*.42+by,z+r*bz,r*.72,brow,d)
        if bl: blush(c,x+d*(gap+r*1.05),y+.07+by*.6,z-r*1.25,r*.62)
    if mouth: c.mouth(x,y-.03-my,mz,mw)
    c.head=z
def svg(name,depth,m):
    before=set(bpy.data.objects); bpy.ops.import_curve.svg(filepath=f"{ROOT}/assets/{name}.svg"); L=list(set(bpy.data.objects)-before)
    for o in L: o.data.extrude=depth; o.data.bevel_depth=depth*.62; o.data.bevel_resolution=8; put(o,m)
    return L
def pinky():
    c=Char("pinky"); pk=paint("FF86B9",sss=.1,coat=.4); a=svg("pinky_body",.0085,pk)+svg("pinky_mane",.0118,paint("E0528F")); bpy.context.view_layer.update()
    P=[o.matrix_world@Vector(q) for o in a for q in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); k=2.45/(hi.y-lo.y); art=empty()
    for o in a: adopt(o,art)
    art.scale=(k,k,k); art.rotation_euler=(PI/2,0,0); art.location=(-(lo.x+hi.x)/2*k,0,-lo.y*k+.22); c.own(art)
    def at(sx,sy): u=(sx-117)/(365-117); return (-.5+u)*(hi.x-lo.x)*k,.22+max(0,(376-sy)/336)*2.45
    for sd in (-1,1):
        x,z=at(188,146); c.eye(x,.25*sd,z,.2,"B03A7A",pk,sd); c.brow(x+.02,.27*sd,z+.34,.15,paint("8E2F63"),.8)
        x,z=at(150,206); c.mouth(x,.275*sd,z,.16,sd>0); x,z=at(180,183); c.own(ball((x,.205*sd,z-.02),.13,mat("FF8FB4",.8,bump=0),(1,.2,.62)))
    c.own(lathe((0,0,0),[(0,0),(.82,0),(.84,.07),(.8,.15),(.7,.2),(.62,.24),(0,.25)],paint("8A2D60")),torus((0,0,.23),.63,.045,BRASS)); c.h=2.7; c.head=2.0; c.w=1.7; c.profile=True; return c.done()
def tock():
    c=Char("tock"); t=paint("4FBDB0",coat=.5); c.own(cyl((0,0,1.02),.86,.62,t,(PI/2,0,0),.1),torus((0,-.31,1.02),.74,.07,BRASS,(PI/2,0,0)),cyl((0,-.3,1.02),.72,.05,mat("F6EBD3",.55,bump=.05,vary=.1),(PI/2,0,0)))
    for a in range(12):
        q=a*PI/6; b=a%3==0; c.own(cube((math.sin(q)*.6,-.335,1.02+math.cos(q)*.6),(.04 if b else .025,.02,.1 if b else .06),mat("D9BFA6",.6,bump=0),0,(0,q,0)))
    for d in (-1,1): c.own(cyl((d*.52,0,.17),.09,.42,BRASS,(0,-d*.45,0)),ball((d*.6,0,.06),.11,BRASS),lathe((d*.46,0,1.78),[(.33,0),(.33,.05),(.3,.16),(.2,.27),(.06,.32),(0,.33)],BRASS),cyl((d*.46,0,2.14),.04,.1,BRASS))
    c.own(tube([(-.3,0,2.1),(0,0,2.42),(.3,0,2.1)],.045,BRASS),cyl((0,0,2.0),.05,.28,BRASS))
    face(c,1.16,-.4,.27,.165,"C07A35",t,INK,.8,.17); H=[]
    for L,w in ((.3,.045),(.5,.032)):
        e=empty((0,-.345,1.02)); o=cone((0,0,L/2),w,.012,L,BRASS,bev=0,v=12); o.parent=e; c.own(e); H.append(e)
    c.own(ball((0,-.35,1.02),.05,BRASS,(1,.5,1))); c.extra["hands"]=H; c.h=2.45; c.head=1.2; return c.done()
def crumbs():
    c=Char("crumbs"); b=mat("B9A6F2",.35,coat=.6,bump=0); c.own(cube((0,0,.88),(1.75,1.1,1.42),b,.4),cube((0,0,.15),(1.8,1.14,.22),mat("FFF3DC",.4,coat=.4,bump=0),.08),cube((.95,0,.95),(.2,.24,.1),INK,.04),cyl((.52,-.57,.42),.1,.08,paint("B3262B"),(PI/2,0,0)))
    for d in (-.32,.32): c.own(cube((d,0,1.585),(.26,.74,.04),BLACK,.02)); c.own(cube((d,0,1.5),(.15,.62,.6),mat("B97A3E",.9,bump=.5,vary=.3),.06))
    face(c,1.06,-.56,.3,.2,"3F74A0",b,INK,.6,.22); c.h=1.85; c.head=1.0; c.w=2; return c.done()
def admiral():
    c=Char("admiral"); y=mat("FFD34A",.4,coat=.3,sss=.15,bump=0); o_=mat("E0721F",.4,coat=.3,sss=.1)
    c.own(ball((0,.05,.66),.84,y,(1.06,1,.8)),ball((0,-.02,1.6),.6,y),ball((0,.75,.95),.24,y,(.8,1.3,.9)))
    for d in (-1,1): c.own(ball((d*.8,.08,.78),.34,y,(.38,1,.68)))
    up=c.own(ball((0,-.62,1.44),.25,o_,(1.3,.95,.38))); lo=c.own(ball((0,-.58,1.35),.2,mat("B9541A",.45),(1.25,.9,.32))); c.extra["beak"]=lo
    face(c,1.76,-.5,.25,.165,"35705A",y,mat("8A5A12",.6),1.3,.2,mouth=False,by=.13,bz=1.42)
    n=mat("22345E",.8,bump=.2,fine=60); c.own(lathe((0,.02,2.09),[(.46,0),(.47,.1),(.44,.13),(.56,.3),(.55,.37),(.3,.42),(0,.43)],n),torus((0,.02,2.16),.47,.04,BRASS),ball((0,-.48,2.33),.07,BRASS,(1,.5,1))); c.h=2.5; c.head=1.65; return c.done()
def prickle():
    c=Char("prickle"); g=mat("74BE7B",.6,bump=.03,sss=.05); rr=random.Random(7); tc=mat("E58A5E",.7,bump=.03)
    c.own(lathe((0,0,0),[(0,0),(.42,0),(.58,.5),(.66,.5),(.67,.68),(.6,.69),(.57,.6),(0,.58)],tc,wob=.02)); V=[]; n=14
    prof=[(0,2.35),(.25,2.3),(.45,2.1),(.56,1.75),(.58,1.35),(.53,.95),(.45,.6)]
    b=lathe((0,0,0),prof[::-1],g,112); 
    for v in b.data.vertices: a=math.atan2(v.co.y,v.co.x); q=1+.055*math.cos(a*n); v.co.x*=q; v.co.y*=q
    c.own(b)
    for d in (-1,1): c.own(ball((d*.72,.05,1.2),.19,g,(1.5,1,1)),ball((d*.93,.05,1.5),.19,g,(1,1,1.9)))
    for i in range(150):
        a,z=rr.uniform(-PI,PI),rr.uniform(.8,2.25); r=.58*math.sqrt(max(.03,1-((z-1.35)/1.02)**2)); 
        if abs(a)<.75 and 1.1<z<2.0: continue
        c.own(cone((math.sin(a)*r,-math.cos(a)*r,z),.012,.001,.15,CREAM,(PI/2,0,a),0,5))
    face(c,1.66,-.5,.24,.165,"7A4AA8",g,mat("2F5E3A",.7),1.25,.18)
    F=[c.own(ball((math.cos(a*PI/4)*.17,math.sin(a*PI/4)*.17,2.4),.14,mat("F3A9C4",.6,sss=.2),(1,1,.45))) for a in range(8)]+[c.own(ball((0,0,2.44),.1,mat("F2C14E",.7,bump=.4)))]
    c.extra["flower"]=F; c.h=2.5; c.head=1.5; c.w=1.9; return c.done()
def steam():
    c=Char("steam"); r=paint("F0685C",coat=.7,rough=.3)
    c.own(lathe((0,0,0),[(0,.04),(.62,.04),(.8,.2),(.93,.55),(.92,.9),(.78,1.25),(.55,1.47),(.5,1.52)],r,64),lathe((0,0,1.5),[(.52,0),(.5,.08),(.3,.2),(.08,.25),(.06,.33),(.13,.4),(.12,.5),(0,.54)],CREAM),cyl((0,0,.05),.66,.1,INK))
    c.own(tube([(.72,0,.75),(1.1,0,.92),(1.22,0,1.3),(1.42,0,1.46)],.13,r)); c.own(tube([(-.7,0,1.28),(-.62,0,2.0),(0,0,2.3),(.62,0,2.0),(.7,0,1.28)],.055,BRASS)); c.own(tube([(-.32,0,2.24),(0,0,2.3),(.32,0,2.24)],.095,wood("4A2A1A","8A5636")))
    face(c,1.04,-.8,.28,.19,"2F6074",r,INK,.6,.2,my=.13,by=.13,bz=1.5); c.h=2.35; c.head=.95; c.w=2; return c.done()
def snowman(c,k,z0):
    w=mat("FAFCFF",.85,bump=.08,sss=.25); P=[ball((0,0,z0+.5*k),.66*k,w),ball((0,-.02,z0+1.4*k),.5*k,w),cone((0,-.66*k,z0+1.39*k),.085*k,.008,.5*k,mat("E07B2C",.7,bump=.3),(PI/2,0,0)),torus((0,0,z0+.97*k),.4*k,.11*k,felt("B23A3F")),cube((.26*k,-.42*k,z0+.76*k),(.18*k,.1*k,.5*k),felt("B23A3F"),.03)]
    P+=[ball((0,-.64*k,z0+q*k),.06*k,INK) for q in (.42,.68)]+[cyl((0,.03*k,z0+1.9*k),.5*k,.06*k,felt("2A2630")),cyl((0,.03*k,z0+2.16*k),.32*k,.5*k,felt("2A2630")),torus((0,.03*k,z0+1.96*k),.33*k,.045*k,felt("B23A3F"))]
    c.own(*P)
    for d in (-1,1): c.own(tube([(d*.55*k,0,z0+.75*k),(d*.85*k,-.05,z0+.98*k),(d*1.02*k,-.1,z0+1.22*k)],.03*k,wood("3A2618","5E4028")))
    face(c,z0+1.52*k,-.43*k,.2*k,.14*k,"3D6FA6",w,INK,z0+1.2*k,.14*k,by=.06*k,bz=1.38)
def frost():
    c=Char("frost"); bw=wood("4A2A1A","84512F",(3,3,9)); c.own(lathe((0,0,0),[(0,0),(1.05,0),(1.08,.1),(.98,.2),(.92,.36),(.98,.44),(.9,.5),(0,.5)],bw),torus((0,0,.47),.93,.05,BRASS)); snowman(c,.86,.55)
    c.own(ball((0,0,.42),.9,mat("F4F7FA",.9,bump=.6,sss=.2,fine=30,vary=.05),(1,1,.34)),ball((0,0,1.5),1.2,clear(),None,72)); rr=random.Random(3); F=[]
    for i in range(90):
        a,r,z=rr.uniform(0,2*PI),math.sqrt(rr.random()),rr.uniform(-1,1); R=1.08*math.sqrt(1-z*z*.96)*r; o=ball((0,0,0),rr.uniform(.014,.03),glow("FFFFFF",.9),seg=8); o.parent=c.body; F.append((o,a,R,z,rr.uniform(.6,1.4)))
    c.extra["flakes"]=F; c.h=2.75; c.head=1.75; c.w=2.4; return c.done()
def king():
    c=Char("king"); k=mat("8C8FA6",.45,coat=.3); c.own(lathe((0,0,0),[(0,0),(.82,0),(.84,.1),(.74,.2),(.78,.3),(.6,.42),(.44,.8),(.36,1.35),(.4,1.55),(.56,1.62),(.56,1.74),(.44,1.8),(.44,1.9),(.62,2.35),(.6,2.42),(.34,2.52),(0,2.6)],k,64,.01),cube((0,0,2.8),(.12,.12,.42),k,.03),cube((0,0,2.84),(.34,.12,.12),k,.03))
    face(c,2.2,-.5,.2,.135,"88A9C4",k,mat("26262C",.6),1.98,.14); c.h=3.0; c.head=2.1; return c.done()
def mitten():
    c=Char("mitten"); m=felt("6DB3D6",bump=.2,knit=6); L=[ball((0,0,1.12),.72,m,(1,.56,1.12)),ball((.72,0,.98),.3,m,(.8,.9,1.45))]; L[1].rotation_euler=(0,.6,0)
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=L[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); r=o.modifiers.new("r","REMESH"); r.mode="VOXEL"; r.voxel_size=.05; r.use_smooth_shade=True; q=o.modifiers.new("s","SMOOTH"); q.factor=.7; q.iterations=9; c.own(o)
    cu=felt("F0E4CF",bump=.5)
    for i in range(22): a=i*2*PI/22; c.own(cyl((math.cos(a)*.52,math.sin(a)*.34,.27),.082,.5,cu,bev=.04,v=12))
    c.own(ball((0,0,.3),.5,cu,(1,.64,.5)))
    for i in range(7): c.own(ball((-.42+i*.14,-.385+abs(i-3)*.018,.66),.03,cu,(1,.5,1)))
    face(c,1.26,-.36,.22,.155,"5B3A2A",m,mat("1F4658",.9),.92,.16,by=.07); c.h=1.95; c.head=1.15; c.w=1.6; return c.done()
def pip():
    c=Char("pip"); p=mat("F1E7CF",.9,bump=.1,vary=.08); V=[(-1.15,0,.75),(1.15,0,.75),(0,-.42,.62),(0,.42,.62),(-.55,0,0),(.55,0,0),(0,-.02,1.75),(-.62,0,.55),(.62,0,.55)]; o=mesh("boat",V,[(0,4,5,1,2),(0,3,1,5,4),(7,8,6)],p); s_=o.modifiers.new("s","SOLIDIFY"); s_.thickness=.03; c.own(o)
    for i in range(4): c.own(cube((-.05,-.33,.5-i*.09),(.9-.12*i,.012,.018),mat("5A6E9E",.8),0,(.35,0,0)))
    face(c,1.08,-.1,.17,.13,"4A6FA5",p,mat("8C7F66",.8),.8,.13); c.h=1.8; c.head=1.0; return c.done()
MAKE=dict(pinky=pinky,tock=tock,crumbs=crumbs,admiral=admiral,prickle=prickle,steam=steam,frost=frost,king=king,mitten=mitten,pip=pip)
