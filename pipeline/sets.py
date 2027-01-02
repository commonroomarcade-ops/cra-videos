"""sets.py : the places. Each is a table-top sized set with the cast's floor at z=0. Camera looks along +y."""
from kit import *
TIMES={  #      sky top, horizon, sky light | sun or moon colour, strength | soft fill colour, strength | lamps | windows lit | exposure
"dawn":  ("8FA9DD","FFC3A0",1.1,(1,.78,.6),1500,(.95,.92,1),.9,.5,.25,.25),
"day":   ("8ED0F5","F1FAFF",1.6,(1,.96,.88),1700,(.93,.97,1),1.3,.0,.0,.08),
"golden":("FF9E66","FFD68C",1.25,(1,.76,.48),1900,(1,.93,.84),1.0,.5,.3,.18),
"dusk":  ("5A6BB8","FFAE9E",.95,(1,.74,.72),700,(.82,.82,1),.85,1,.7,.5),
"night": ("26356F","6A7FC4",.7,(.72,.8,1),520,(.86,.82,1),.8,1,.55,.62)}
LAMPS=[]      # (light, full strength): dimmed together by the "lamp" action
GLOWS=[]      # (emission socket, full strength)
def light(loc,look,en,size,col,kind="AREA",lamp=False):
    L=bpy.data.lights.new("l",kind); L.energy=en; L.color=col
    if kind=="AREA": L.size=size
    elif kind=="SUN": L.angle=size
    else: L.shadow_soft_size=size
    o=bpy.data.objects.new("l",L); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    if lamp: LAMPS.append((L,en))
    return o
def litmat(h,e):
    m=bpy.data.materials.new("lit"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=lin(h); p.inputs["Emission Color"].default_value=lin(h); p.inputs["Emission Strength"].default_value=e; p.inputs["Roughness"].default_value=.9; GLOWS.append((p.inputs["Emission Strength"],e)); return m
def sky(T,stars=False,y=70):
    top,hor,st=T[0],T[1],T[2]; m=bpy.data.materials.new("sky"); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.remove(n["Principled BSDF"]); e=n.new("ShaderNodeEmission"); e.inputs[1].default_value=st
    tc=n.new("ShaderNodeTexCoord"); sx=n.new("ShaderNodeSeparateXYZ"); cr=n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.5; cr.color_ramp.elements[0].color=lin(hor); cr.color_ramp.elements[1].position=.78; cr.color_ramp.elements[1].color=lin(top)
    nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=5; nz.inputs["Detail"].default_value=7; mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,3.4); l.new(tc.outputs["Generated"],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs["Vector"]); cl=n.new("ShaderNodeValToRGB"); cl.color_ramp.elements[0].position=.5; cl.color_ramp.elements[1].position=.72; cl.color_ramp.elements[1].color=(.42,.42,.42,1); l.new(nz.outputs["Fac"],cl.inputs[0])
    mx=n.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[7].default_value=tuple(min(1,a*1.15+.06) for a in lin(hor)[:3])+(1,); l.new(tc.outputs["Generated"],sx.inputs[0]); l.new(sx.outputs["Z"],cr.inputs[0]); l.new(cl.outputs[0],mx.inputs[0]); l.new(cr.outputs[0],mx.inputs[6]); l.new(mx.outputs[2],e.inputs[0]); l.new(e.outputs[0],n["Material Output"].inputs[0])
    cube((0,y,0),(160,.1,110),m,0)
    if stars:
        rr=random.Random(5); g=glow("FFF6DC",5)
        for i in range(150): ball((rr.uniform(-34,34),y-2,rr.uniform(7,46)),rr.uniform(.035,.1),g,seg=8)
def house(x,y,z,w,d,h,wall,roof,lit,rr,B,R,W):
    B.append((x,y,z+h/2,w,d,h,wall)); i=len(R[0]); t=z+h; o=.12*w; rh=w*rr.uniform(.45,.7)
    R[0].extend([(x-w/2-o,y-d/2-o,t-.05),(x+w/2+o,y-d/2-o,t-.05),(x+w/2+o,y+d/2+o,t-.05),(x-w/2-o,y+d/2+o,t-.05),(x-w/2-o,y,t+rh),(x+w/2+o,y,t+rh)]); R[1].extend([(i,i+1,i+5,i+4),(i+3,i+4,i+5,i+2),(i,i+4,i+3),(i+1,i+2,i+5)]); R[2].extend([roof]*4)
    B.append((x+w*rr.uniform(-.3,.3),y+.1,t+rh*.9,w*.13,w*.13,rh*1.1,rr.randrange(3)))
    for a in (-.26,.26):
        for b in ([.3,.7] if h>w*.9 else [.5]):
            if rr.random()<.85: W.append((x+a*w,y-d/2-.02,z+h*b,w*.2,.05,h*.2,1 if rr.random()<lit else 0))
def town(T,snow=False,ox=0,oy=0,oz=0):
    """The little town going down the hill to the sea."""
    rr=random.Random(11); B=[]; R=([],[],[]); W=[]; lit=T[8]
    for row in range(7):
        y=16+row*4.2
        for i in range(9):
            x=-15+i*2.55+rr.uniform(-.5,.5)+(row%2)*1.2; z=-5.6+row*1.0-max(0,x+2)*.5+rr.uniform(-.2,.2)
            if x<7.5-row*.3: w=rr.uniform(1.4,2.1); house(x+ox,y+oy,z+oz,w,w,rr.uniform(1.2,2.4),rr.randrange(4),rr.randrange(3),lit,rr,B,R,W)
    boxes(B,[paint(h,wear=0) for h in ("E9DCC5","C9D3CF","DDB79F","A9B7C4")]); sn=mat("F3F6FA",.9,bump=.3)
    mesh("roofs",R[0],R[1],[sn]*3 if snow else [mat(h,.8,bump=.3) for h in ("7C3F33","4F5866","8A5A3E")],R[2]); boxes(W,[mat("3A4150",.2,coat=.8),litmat("FFC671",3.2)])
    V=[]; F=[]; N=30
    for j in range(N):
        for i in range(N): x=-26+i*52/(N-1); y=11+j*40/(N-1); V.append((x+ox,y+oy,oz-6+(y-16)/4.2-max(0,x+2)*.5+noise.noise(Vector((x*.2,y*.2,0)))*.7-max(0,x-8)*.5))
    for j in range(N-1):
        for i in range(N-1): a=j*N+i; F.append((a,a+1,a+N+1,a+N))
    mesh("hillside",V,F,sn if snow else mat("5E7B52" if T[2]>.8 else "3E5547",.95,bump=.4),smooth=True)
    sea=mat("2E5B77" if T[2]>.8 else "1B2C4E",.16,coat=.6,bump=.5,grain=.9,vary=.1); cube((ox,60+oy,-5.2+oz),(150,70,.2),sea,0)
    lathe((9.2+ox,40+oy,-5+oz),[(1,0),(.75,5),(.85,5.05),(.85,5.3),(.5,5.35),(.5,6.1),(.7,6.15),(0,6.9)],paint("F0E9DD",wear=0)); ball((9.2+ox,39.6+oy,.75+oz),.5,litmat("FFE2A0",14 if T[7] else 3))
    rr=random.Random(4); tr=mat("3F6247" if not snow else "E8EEF4",.95,bump=.5)
    for i in range(26):
        x=rr.uniform(-15,6); y=rr.uniform(14,40); z=-6+(y-16)/4.2-max(0,x+2)*.5; r=rr.uniform(.5,.9); ball((x+ox,y+oy,z+r+oz),r,tr,(1,1,1.25),seg=16)
def books(x,y,z,n,rr,up=True,lean=0):
    C=["F08A84","7CC4C0","F6CB6A","9AA3DD","F2B48C","F3E3C8","9ACB94","F49AB6"]
    for i in range(n):
        w=rr.uniform(.16,.3); h=rr.uniform(1.0,1.5); c=paint(rr.choice(C),rough=.7,coat=0); 
        if up: o=cube((x+w/2,y,z+h/2),(w,.95,h),c,.03); cube((x+w/2,y-.485,z+h*.75),(w*.8,.02,.04),BRASS,0); x+=w+.015
        else: cube((x+rr.uniform(-.06,.06),y,z+w/2),(h,.95,w),c,.03,(0,0,rr.uniform(-.14,.14))); cube((x+.02,y-.01,z+w/2),(h*.97,.92,w*.8),mat("EFE5CF",.9),0); z+=w
    return z
def mug(x,y,z,h): lathe((x,y,z),[(0,0),(.24,0),(.27,.05),(.27,.5),(.24,.5),(.24,.08),(0,.07)],paint(h,coat=.7,rough=.3)); torus((x+.33,y,z+.26),.14,.035,paint(h,coat=.7,rough=.3),(PI/2,0,0))
def plant(x,y,z,rr,s=1):
    lathe((x,y,z),[(0,0),(.26*s,0),(.36*s,.5*s),(.4*s,.5*s),(.4*s,.62*s),(.32*s,.6*s),(0,.55*s)],mat("B9623C",.85,bump=.3)); g=mat("5A8A4C",.6,bump=.1,sss=.1)
    for i in range(16):
        a=i*2.4; r=rr.uniform(.35,.8)*s; h=rr.uniform(.5,1.3)*s; tube([(x,y,z+.55*s),(x+math.cos(a)*r*.5,y+math.sin(a)*r*.5,z+.6*s+h*.8),(x+math.cos(a)*r,y+math.sin(a)*r,z+.6*s+h*.7)],.02*s,g); ball((x+math.cos(a)*r,y+math.sin(a)*r,z+.6*s+h*.68),.15*s,g,(1,.7,.35),14).rotation_euler=(rr.uniform(-.5,.5),rr.uniform(-.5,.5),a)
def lamp(x,y,z,s=1,T=None):
    b=BRASS; lathe((x,y,z),[(0,0),(.52*s,0),(.54*s,.07*s),(.4*s,.14*s),(.12*s,.24*s),(.08*s,.5*s),(.14*s,.8*s),(.07*s,1.05*s),(.06*s,1.9*s),(0,1.9*s)],b); sh=lathe((x,y,z+1.55*s),[(.86*s,0),(.52*s,1.12*s)],litmat("FFD596",2.6),48); sh.modifiers.new("s","SOLIDIFY").thickness=.03
    for r,h in ((.865,0),(.525,1.12)): torus((x,y,z+(1.55+h)*s),r*s,.025*s,felt("C98B4A"))
    light((x,y-.05,z+1.35*s),(x,y,z),210*s,.35*s,(1,.66,.34),"POINT",True); light((x,y-.1,z+2.8*s),(x,y,z+5),60*s,.3*s,(1,.66,.34),"POINT",True)
def chess(x,y,z,s=1,rot=0):
    """The unfinished game. One white knight is missing."""
    g=empty((x,y,z)); P=[cube((0,0,.07),(3.0,3.0,.14),wood("3B2117","5E3A24"),.04)]; A=[]
    for i in range(8):
        for j in range(8): A.append(((i-3.5)*.33,(j-3.5)*.33,.15,.33,.33,.02,(i+j)%2))
    P.append(boxes(A,[wood("4A2C1C","6B4128"),wood("D9B98A","EBD3A8")])); w=paint("EFE2C6",coat=.5); k=paint("4B4A52",coat=.5)
    prof={"p":[(.11,0),(.11,.03),(.05,.1),(.04,.2),(.07,.22),(.065,.29),(0,.33)],"r":[(.13,0),(.13,.04),(.08,.1),(.07,.3),(.1,.33),(.1,.42),(0,.42)],"b":[(.13,0),(.13,.04),(.06,.12),(.05,.33),(.09,.36),(.07,.47),(.02,.55),(0,.56)],"q":[(.14,0),(.14,.04),(.07,.13),(.055,.42),(.12,.52),(.04,.55),(.04,.6),(0,.62)],"k":[(.14,0),(.14,.04),(.08,.13),(.06,.45),(.12,.55),(.03,.58),(.03,.7),(0,.7)]}
    for t,i,j,m in (("r",0,0,w),("b",2,2,w),("q",3,1,w),("k",6,0,w),("p",0,1,w),("p",3,3,w),("p",4,3,w),("p",6,1,w),("p",7,2,w),("r",0,7,k),("k",4,7,k),("b",3,4,k),("p",1,6,k),("p",2,5,k),("p",5,5,k),("p",7,6,k),("q",5,6,k)): P.append(lathe(((i-3.5)*.33,(j-3.5)*.33,.16),prof[t],m,20))
    for o in P: adopt2(o,g)
    g.scale=(s,s,s); g.rotation_euler=(0,0,rot); return g
def adopt2(o,g): o.parent=g
def die(x,y,z,s,rot,h="EFE2C6",n=5):
    o=cube((x,y,z+s/2),(s,s,s),paint(h,coat=.6),s*.14,(0,0,rot))
    for dx,dz in {1:[(0,0)],5:[(-1,-1),(-1,1),(1,-1),(1,1),(0,0)],3:[(-1,-1),(0,0),(1,1)]}[n]: q=ball((dx*s*.26,-s*.5,dz*s*.26),s*.085,INK,(1,.35,1),14); q.parent=o
    q=ball((0,0,s*.5),s*.1,INK,(1,1,.35),14); q.parent=o
BULB=[None]; LITUP=[1]
def fairy(x0,x1,y,z,n,sag,h="FFD38A",e=9):
    """The string of lamps. The further the story has come, the more of them are on, and one more comes on in every film."""
    tube([(x0+(x1-x0)*i/8,y,z-sag*math.sin(PI*i/8)) for i in range(9)],.012,INK); g=litmat(h,7); off=mat("E9DDC8",.25,coat=1,bump=0); m=litmat(h,7); BULB[0]=(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"],7); GLOWS.pop()
    order=[n//2+(-1)**i*((i+1)//2) for i in range(n)]
    for k,i in enumerate(q for q in order if 0<=q<n): u=(i+.5)/n; b_=(x0+(x1-x0)*u,y,z-sag*math.sin(PI*u)-.1); ball(b_,.085,m if k==LITUP[0] else g if k<LITUP[0] else off,(1,1,1.35),16); cyl((b_[0],b_[1],b_[2]+.1),.035,.06,BRASS,v=12,bev=0)
def curtain(x,y,z0,z1,w,h,side,pinch_=.45):
    V=[]; F=[]; n=40; m=12
    for j in range(m):
        v=j/(m-1); pinch=1-pinch_*math.exp(-((v-.36)/.16)**2)
        for i in range(n): u=i/(n-1); V.append((x+side*u*w*pinch,y+math.sin(u*26)*.1+math.sin(u*9+j*.3)*.04,z0+(z1-z0)*v))
    for j in range(m-1):
        for i in range(n-1): a=j*n+i; F.append((a,a+1,a+n+1,a+n))
    o=mesh("curtain",V,F,felt(h,sss=.1),smooth=True); o.modifiers.new("s","SOLIDIFY").thickness=.03; return o
def room_fill(T,x=-5,key=1.0):
    c,e=T[5],T[6]; light((x,-9,7),(0,-1,1.4),900*e*key,5,c); light((6,-8,3.5),(0,0,1.5),240*e*key,4,c); light((3.5,-8.5,4.5),(0,-1,1.3),190 if T[7] else 60,2.5,(1,.74,.48))
# ---------------- the sets
def window(sc,T,rr):
    """A table in front of the big window on the hill. The lamp stands here."""
    W=wood("B98254","E0B07E"); cube((0,-5.4,-.2),(20,16.6,.4),W,.08)
    for i in range(11): cube((0,-12.3+i*1.45,.003),(20,.012,.01),INK,0)
    wall=paint("B9D8C6" if T[7] else "C9E6D5",rough=.7,coat=0); x0,z0,z1=2.55,1.0,8.4
    for s in (-1,1): cube((s*(x0+4),3.1,5),(8,.4,14),wall,0); [cube((s*(x0+.9+i*.95),2.88,5),(.05,.06,14),paint("A3C7B3"),.02) for i in range(7)]
    cube((0,3.1,.3),(6,.4,1.4),wall,0); cube((0,3.1,11.4),(6,.4,6),wall,0); fr=paint("EADFC8",wear=.8)
    for s in (-1,1): cube((s*x0,2.9,4.7),(.26,.6,7.6),fr,.05)
    cube((0,2.9,z1),(5.5,.6,.26),fr,.05); cube((0,2.65,z0),(6.0,1.1,.2),fr,.05); cube((0,2.98,4.7),(.13,.2,7.4),fr,.03)
    for z in (3.4,5.9): cube((0,2.98,z),(5.1,.2,.11),fr,.03)
    curtain(-2.35,2.5,1.15,8.7,1.15,"F2A585",-1); curtain(2.35,2.5,1.15,8.7,1.15,"F2A585",1); cyl((0,2.45,8.75),.06,8.4,BRASS,(0,PI/2,0))
    sky(T,T[7]==1 and T[2]<.6); town(T,sc.get("weather")=="snow")
    L=(1.95,2.45,1.1); P=sc.get("props",[])
    if "lamp" in P: lamp(*L,.72)
    if "board" in P: chess(-1.35,1.05,0,.9,.22)
    if "books" in P: books(3.0,.7,0,3,rr,False); mug(3.05,.5,.72,"E5D9C3")
    fairy(-2.5,2.5,2.3,8.0,13,.55); plant(-2.1,2.6,1.1,rr,.62); die(2.55,-2.9,0,.34,.5); die(-2.2,-3.4,0,.3,-.4,"B23A3F",3)
    c,e=T[3],T[4]; light((-5,13,10),(0,-1,1),e*3.2,5,c); light((3,8,8),(0,-1,1),e*1.1,3,c); room_fill(T)
    return {"wide":((-.1,-1.2,3.1),13.2)}
def gate(sc,T,rr):
    """On top of the garden wall outside, with the street going down the hill."""
    st=mat("D2C0AD",.95,bump=.2,vary=.12); sn=mat("F5F8FC",.85,bump=.5,sss=.2,fine=30,vary=.04)
    L=[]
    for r in range(5):
        x=-9+(r%2)*.6
        while x<9: w=rr.uniform(.9,1.5); L.append((x+w/2,-.1+rr.uniform(-.05,.05),-.55-r*.62,w-.06,2.2,.56,0)); x+=w
    boxes(L,[st],.07); V=[]; F=[]; n=90
    for j in range(8):
        for i in range(n): x=-9+18*i/(n-1); y=-1.25+j*.34; e=min(j,7-j)/3.5; V.append((x,y,-.34+.33*min(1,e*1.5)**.5+.05*noise.noise(Vector((x*1.3,y*2,0)))))
    for j in range(7):
        for i in range(n-1): a=j*n+i; F.append((a,a+1,a+n+1,a+n))
    mesh("snow",V,F,sn,smooth=True).modifiers.new("s","SUBSURF"); iron=paint("5E7FA8")
    for i in range(-9,10):
        if i!=1: cyl((i*.75,.75,1.15),.045,2.5,iron); cone((i*.75,.75,2.5),.1,.0,.28,iron); ball((i*.75,.75,2.62),.075,sn,(1,1,.6),16)
    for z in (.45,1.95): cube((0,.75,z),(14.5,.09,.09),iron,.02)
    for i in range(-9,9): ball((i*.75+.37,.75,2.02),.07,sn,(3.4,.9,.5),12)
    snow=True; sky(T,T[7]==1 and T[2]<.6); town(T,True,2,-5,2.4)
    # the old games room across the lane, lit up
    B=paint("F0988A",rough=.85,coat=0,bump=.15); cube((-4.6,13,2.2),(6.2,3,7.5),B,.05); cube((-4.6,11.45,2.3),(3.6,.3,2.5),paint("EADFC8"),.05); cube((-4.6,11.28,2.3),(3.2,.1,2.1),litmat("FFBE66",3.4),0)
    for x in (-5.4,-4.6,-3.8): cube((x,11.2,2.3),(.08,.1,2.1),paint("EADFC8"),0)
    cube((-4.6,11.3,4.35),(4.2,.25,.7),paint("4FA79B"),.04); text("GAMES ROOM",(-4.6,11.14,4.35),.5,litmat("FFE0A6",1.6)); cube((-4.6,13,6.1),(7,4,.5),sn,.2)
    cyl((3.35,5,3.2),.09,9,iron); lathe((3.35,5,7.1),[(.1,0),(.36,.12),(.42,.9),(.5,.95),(.1,1.35),(0,1.5)],litmat("FFCF86",2.6)); light((3.35,4.4,7.4),(0,0,0),900,.4,(1,.68,.36),"POINT",True)
    light((-4.6,10,2.6),(0,0,1),900,2.4,(1,.66,.34),"AREA",True); c,e=T[3],T[4]; light((-7,-7,9),(0,0,1.2),e*1.9,5,c); light((5,-9,5),(0,0,1.3),420,4,(1,.86,.72)); light((2,9,10),(0,0,1),e*1.6,4,T[5])
    return {"wide":((-.2,0,2.35),11.6)}
def stove(sc,T,rr):
    """The corner where it's always warm."""
    ir=paint("F6E3C6",coat=.6); cube((0,-.9,-.16),(5.6,3.2,.32),ir,.1); cube((0,-.9,-2.3),(5.1,2.8,4),ir,.1)
    for r in (.95,.72,.16): torus((0,-.9,.0),r,.028,metal("55545A",.35))
    fl=litmat("FF2E00",.55); fl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0,0,0,1); cube((0,-2.33,-1.6),(1.7,.05,1.0),fl,0); [cube((x,-2.38,-1.6),(.07,.06,1.1),ir,.02) for x in (-.6,-.3,0,.3,.6)]; cube((0,-.9,-4.4),(30,14,.3),wood("3B2117","6B4128"),0)
    A=[]
    for i in range(-9,10):
        for j in range(-7,13): A.append((i*.78+(j%2)*.39,2.0,j*.78,.75,.12,.75,rr.choice((0,0,0,1,2))))
    boxes(A,[mat(h,.25,coat=.9,bump=.12,vary=.2) for h in ("FFF3E0","F9E2CF","A9DCD2")],.04); cube((0,2.1,2),(30,.1,24),mat("E8D6BE",.9),0)
    W=wood("B98254","E0B07E"); cube((0,1.45,4.55),(7.4,1.1,.16),W,.04)
    for x,h in ((-2.5,"E5D9C3"),(-1.75,"B93A36"),(-1.05,"2F6074")): mug(x,1.35,4.63,h)
    for x,h,c in ((.2,1.1,"D8A441"),(.9,1.4,"8A5A3E"),(1.6,1.0,"7F9A5E")): cyl((x,1.45,4.63+h*.36),.27,h*.72,mat(c,.8,bump=.5)); cyl((x,1.45,4.63+h/2),.3,h,clear("F4FBFF"),bev=.05); cyl((x,1.45,4.63+h+.07),.3,.14,wood("7A5030","A87A4E"))
    for i,x in enumerate((-2.3,-1.5,-.7,.9,1.7,2.4)): torus((x,.95,4.12),.1,.02,BRASS,(0,PI/2,0)); L=rr.uniform(.9,1.3); cube((x,.95,4.05-L/2),(.07,.04,L),CHROME if i%2 else BRASS,.01); ball((x,.95,4.05-L),.2,CHROME if i%2 else BRASS,(1,.3,1.3),20)
    if "cups" in sc.get("props",[]): mug(2.1,-.2,0,"E5D9C3"); cube((-2.2,-.1,.05),(.9,.9,.1),felt("C79A3E"),.04)
    if "die" in sc.get("props",[]): die(2.0,-1.9,0,.34,.5)
    o=curtain(3.4,1.2,-.5,3.8,.9,"F2A585",1); light((0,-3.4,-1.4),(0,-1.4,1.5),190,1.6,(1,.45,.16),"AREA",True); light((-3.2,-3.6,-1.0),(-1,-1,1.4),260,1.5,(1,.5,.2),"AREA",True)
    light((2.4,.2,6.6),(0,-1,0),420,.5,(1,.7,.4),"POINT",True); light((-5,-7,6),(0,-1,1),520,4,(1,.8,.62)); light((6,-5,5),(0,-1,1),300*T[6]+90,4,T[5]); light((-4,1,7),(0,-1,1),260,2,(.6,.72,1))
    return {"wide":((0,-.9,2.0),11.4)}
def shelf(sc,T,rr):
    """A bookcase in the games room, with the light from the window falling across it."""
    W=wood("B98254","E0B07E",(.5,7,7)); V=wood("AD7749","D6A471",(7,7,.5)); cube((0,.1,-.16),(11,3.4,.32),W,.06); cube((0,.1,-2.75),(11,3.4,.3),W,.06); books(-4.0,.3,-2.6,18,rr); books(.9,.3,-2.6,3,rr,False); books(2.6,.3,-2.6,6,rr); cube((0,.3,5.9),(11,3,.3),W,.06); cube((0,1.9,2.9),(11,.2,12),paint("BFE0E2",rough=.8,coat=0),0)
    for s in (-1,1): cube((s*4.3,.3,3),(.34,3,13),V,.05)
    books(-4.0,.85,0,6,rr); z=books(3.15,.75,0,4,rr,False); mug(3.1,.7,z,"2F6074"); books(-3.9,.8,6.06,11,rr); books(1.1,.8,6.06,6,rr); ball((.2,.7,6.5),.45,metal("B98B48"))
    cube((-.15,1.5,2.25),(2.1,.12,2.6),wood("7A4E2C","B07F4D"),.05); cube((-.15,1.42,2.25),(1.7,.03,2.2),mat("C7D6D2",.8),0); cube((-.15,1.4,1.62),(1.7,.03,.95),mat("5E7B52",.9),0); ball((.28,1.39,2.75),.24,mat("F2D48A",.8),(1,.1,1)); cube((-.5,1.37,2.12),(.5,.03,.42),mat("B9623C",.9),0); cone((-.5,1.37,2.47),.38,.02,.3,mat("7C3F33",.9),(0,0,0),0,4)
    fairy(-4.1,4.1,-.75,5.72,17,.35)
    if T[7]: lamp(3.35,-.55,0,.0001)
    if "card" in sc.get("props",[]): cube((2.75,-.2,.42),(.95,.03,.72),mat("F3E6C8",.9,bump=.1),.01,(-.2,0,-.22)); text("SAVE ME\nA SEAT",(2.745,-.235,.44),.17,INK,.002,(PI/2-.2,0,-.22))
    if "die" in sc.get("props",[]): die(-2.75,-1.0,0,.36,.45); die(-2.35,-.55,0,.3,-.3,"B23A3F",3)
    c,e=T[3],T[4]
    if T[7]<1:      # sunshine through window panes: a real shadow pattern across the shelf
        g=mat("000000",1,bump=0); o=Vector((-9,-9,9)); aim=Vector((.3,0,2)); d=(aim-o).normalized(); q=d.to_track_quat("-Z","Y"); m=o+d*6.4
        for a,b,sx,sy in ((0,0,.3,9),(-2,0,.25,9),(2,0,.25,9),(0,0,9,.28),(0,2,9,.25),(0,-2,9,.25),(0,5.6,12,3.4),(0,-5.6,12,3.4),(-5.6,0,3.4,12),(5.6,0,3.4,12)): b_=cube((0,0,0),(sx,sy,.05),g,0); b_.location=m+q@Vector((a,b,0)); b_.rotation_mode="QUATERNION"; b_.rotation_quaternion=q; b_.visible_camera=False
        light(o,aim,e*9,.35,c,"SPOT").data.spot_size=.9
    else: light((3.2,-1.4,4.6),(0,-.5,1),330,.4,(1,.68,.38),"POINT",True); light((-7,-6,7),(0,0,1.5),e*1.3,2,c)
    room_fill(T,4,.95); light((-4,-7,4),(0,0,1.5),150,3,(1,.85,.7)); return {"wide":((-.05,-.6,2.55),11.8)}
SETS=dict(window=window,gate=gate,stove=stove,shelf=shelf)
# ---------------- weather: a few big groups of flakes or drops that loop
class Weather:
    def __init__(s,kind,inside):
        s.g=[]; s.kind=kind; rr=random.Random(9); H=22; s.H=H; y0=4.5 if inside else -4.5
        if kind in("snow","rain","petals"):
            for k in range(5):
                if kind=="snow": L=[(rr.uniform(-9,9),y0+rr.random()*(18 if inside else 22),rr.uniform(0,H),rr.uniform(.03,.065)) for i in range(190)]; m=mat("FFFFFF",.9,emit=.55)
                elif kind=="petals": L=[(rr.uniform(-9,9),y0+rr.random()*20,rr.uniform(0,H),.09) for i in range(50)]; m=mat("F6BCD0",.8,sss=.3)
                else: L=[(rr.uniform(-9,9),y0+rr.random()*14,rr.uniform(0,H),.5) for i in range(150)]; m=mat("B9CCE8",.3,emit=.5)
                V=[]; F=[]
                for x,y,z,r in L:
                    for dz in (0,H):
                        i=len(V); z_=z+dz
                        if kind=="rain": V+=[(x-.008,y,z_),(x+.008,y,z_),(x+.03,y,z_+r),(x+.014,y,z_+r)]; F.append((i,i+1,i+2,i+3))
                        else: V+=[(x+r,y,z_),(x-r,y,z_),(x,y+r,z_),(x,y-r,z_),(x,y,z_+r),(x,y,z_-r)]; F+=[tuple(i+j for j in f) for f in ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
                o=mesh("fall",V,F,m,smooth=kind!="rain"); s.g.append((o,{"snow":rr.uniform(1.0,1.7),"petals":rr.uniform(.8,1.3),"rain":rr.uniform(15,20)}[kind],rr.uniform(0,6)))
        if kind=="rain" and inside:      # drops on the pane
            V=[]; gl=clear("EAF2FF",1.0)
            for i in range(150): ball((rr.uniform(-2.4,2.4),2.86,rr.uniform(1.2,8.2)),rr.uniform(.018,.05),gl,(1,.5,1.25),10)
            s.run=[(ball((rr.uniform(-2.3,2.3),2.85,0),.045,gl,(1,.5,1.7),12),rr.uniform(0,9),rr.uniform(.5,1.3)) for i in range(16)]
        else: s.run=[]
    def at(s,t):
        for o,v,p in s.g: o.location=(0 if s.kind=="rain" else .5*math.sin(t*.5+p),0,-8-((t*v+p*3)%s.H))
        for o,p,v in s.run: o.location.z=8.2-((p+t*v*(1 if math.sin(t*1.7+p)>-.2 else .15))%7.2)
