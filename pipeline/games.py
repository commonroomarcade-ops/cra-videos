# More games. Run inside scene.py, so it shares its helpers. Each game sets the camera shots the scene uses.
SY=SZ=0
WIDE=((0,-21,4.9),(0,-.5,4.2),(0,-.6,4.4)); PUSH=((0,-19.6,4.7),(0,-.5,4.3),(0,-.6,4.4)); TH=((1.6*MS,-18.6,4.8),(.2*MS,-.5,4.6),(0,-.5,4.6)); TH2=((1.2*MS,-17.8,4.8),(.2*MS,-.5,4.6),(0,-.5,4.6))
def closeup(x,z,d=11):
    global REV,REV2
    REV=((x*1.3,-d,z+.2),(x*.8,-.3,z+.2),(x,-.4,z)); REV2=((x*1.1,-d*.93,z+.1),(x*.85,-.3,z+.15),(x,-.4,z))
def cabinet(back=CREAM):
    cube((0,.75,4.95),(6.4,.2,6.0),back,.05)
    for x in (-3.2,3.2): cube((x,.1,4.95),(.2,1.3,6.2),ROSE,.06)
    for z in (1.9,7.95): cube((0,.1,z),(6.6,1.35,.22),ROSE,.06)
    for x in (-3.0,3.0): cube((x,.1,.9),(.34,.9,1.9),ROSE,.1)
def ring(x,y,z,r,m,a,b_=None,w=.07):
    o=torus((x,y,z),r,w,m); show(o,a,b_); pulse(o,a,b_ or r1+40,12); return o
def badge(n,x,y,z,r=.22): cyl((x,y,z),r,.06,CREAM,bev=.02); text(str(n),(x,y-.06,z),r*1.2,INK,.02)
def swing(o,path,f0,f1,v0,v1): key(o,f0,path,v0); key(o,f1,path,v1)

if KIND=="doors":
    cube((0,.95,4.95),(6.8,.2,6.2),ROSE,.05); cube((0,.0,.95),(6.9,2.0,1.9),DETAIL,.1); cube((0,-1.0,1.9),(7.0,.12,.14),GOLD,.03)
    for i in range(3):
        x=(i-1)*2.15; win=i==T["answer"]
        cube((x,.8,3.75),(1.6,.12,3.5),mat("FFE3A0",.5,emit=2.5) if win else BLACK,0)
        for dx in (-.87,.87): cube((x+dx,.6,3.8),(.16,.5,3.8),CREAM,.04)
        cube((x,.6,5.62),(1.9,.5,.16),CREAM,.04)
        h=empty((x-.78,.42,0)); d=cube((x,.42,3.72),(1.56,.14,3.6),(PINK,DARK,mat("F4B73B",.25,coat=1))[i],.05)
        ps=[d,ball((x+.58,.28,3.6),.1,GOLD)]+[cube((x,.33,z),(1.1,.05,1.2),(PINK,DARK,mat("F4B73B",.25,coat=1))[i],.04) for z in (2.9,4.5)]
        for q in ps: adopt(q,h)
        t_=text(str(i+1),(x,.27,4.5),.85,CREAM,.03); adopt(t_,h)
        cube((x,.45,6.75),(2.0,.12,1.75),CREAM,.05); text("\n".join(__import__("textwrap").wrap(T["signs"][i]["text"].replace("\n"," "),12)),(x,.36,6.75),.33,INK,.015)
        if win: swing(h,"rotation_euler",drop,drop+16,(0,0,0),(0,0,-1.9)); closeup(x,4.4,13); L_=bpy.data.lights.new("d","POINT"); L_.color=(1,.85,.5); L_.energy=0; L_.keyframe_insert("energy",frame=drop); L_.energy=350; L_.keyframe_insert("energy",frame=drop+16); o=bpy.data.objects.new("d",L_); S.collection.objects.link(o); o.location=(x,-.1,3.6)
        o=torus((x,.3,6.75),.01,.005,CYAN)
        f0=th0+int((th1-th0)*(.05+.31*i)); f1=th0+int((th1-th0)*(.36+.31*i))
        for q in (cube((x,.34,7.66),(2.05,.06,.07),CYAN,0),cube((x,.34,5.84),(2.05,.06,.07),CYAN,0)): show(q,f0,f1)
    TH=((0,-19,6.2),(0,0,5.3),(0,.3,6.4)); TH2=((0,-18.4,6.2),(0,0,5.4),(0,.3,6.4))
elif KIND=="vault":
    cabinet(mat("39404F",.4,coat=.3,metal=.4)); G_=mat("4CC36B",.3,emit=1.2); Y_=mat("FFC93C",.3,emit=1.2); N_=mat("6B7282",.6)
    for r_,c_ in enumerate(T["clues"]):
        z=7.2-r_*1.08
        for i,ch in enumerate(c_["guess"]): cube((-2.45+i*.98,.45,z),(.86,.3,.86),CREAM,.08); text(ch,(-2.45+i*.98,.28,z),.62,INK,.02)
        for i in range(3): ball((.95+i*.75,.45,z),.27,G_ if i<c_["place"] else Y_ if i<c_["place"]+c_["wrong"] else N_,(1,.5,1))
        for q in (cube((0,.3,z+.52),(6,.05,.05),CYAN,0),cube((0,.3,z-.52),(6,.05,.05),CYAN,0)): show(q,th0+int((th1-th0)*r_/len(T["clues"])),th0+int((th1-th0)*(r_+1)/len(T["clues"])))
    z=2.72
    for i,ch in enumerate(T["answer"]):
        cube((-1.3+i*1.3,.4,z),(1.15,.35,1.15),GOLD,.1); q=text("?",(-1.3+i*1.3,.19,z),.8,INK,.02); show(q,1,drop+i*7); a_=text(ch,(-1.3+i*1.3,.19,z),.85,mat("C2185B",.4),.03); show(a_,drop+i*7); pulse(a_,drop+i*7,r1+40,12)
    closeup(0,3.4,13)
elif KIND=="ttt":
    cabinet(mat("FFFFFF",.6,coat=0)); cx=lambda i:(i%3-1)*1.98; cz=lambda i:6.9-(i//3)*1.95
    for d_ in (-.99,.99): cube((d_,.55,4.95),(.12,.16,5.7),ROSE,.03); cube((0,.55,4.95+d_*.985),(5.9,.16,.12),ROSE,.03)
    def mark(who,i,m=None):
        x,z=cx(i),cz(i)
        if who=="O": return [torus((x,.45,z),.55,.14,m or DARK)]
        o=[cube((x,.45,z),(1.75,.28+.03*_,.28+.03*_),m or PINK,.1) for _ in (0,1)]; o[0].rotation_euler=(0,math.pi/4,0); o[1].rotation_euler=(0,-math.pi/4,0); return o
    for i,ch in enumerate(T["grid"]):
        if ch in "XO": mark(ch,i)
        else: q=text(str(i+1),(cx(i),.63,cz(i)),.75,mat("8E7F8C",.8,coat=0),.004); show(q,1,drop if i==T["answer"] else None)
    for q in mark("X",T["answer"]): show(q,drop)
    ring(cx(T["answer"]),.2,cz(T["answer"]),.86,GLOW,drop+3)
    for i in T.get("after",[]): ring(cx(i),.2,cz(i),.6,CYAN,burst-6)
    closeup(cx(T["answer"])*.6,cz(T["answer"])*.6+2,14)
elif KIND=="matches":
    cabinet(mat("2E2A3A",.6,coat=.2)); W_=mat("F0C987",.6,coat=.1); H_=mat("E23B2E",.4); LEN=1.12
    SEG={"a":(0,1,0),"b":(.5,.5,1),"c":(.5,-.5,1),"d":(0,-1,0),"e":(-.5,-.5,1),"f":(-.5,.5,1),"g":(0,0,0)}
    DIG=dict(zip("0123456789",("abcdef","bc","abged","abgcd","fgbc","afgcd","afgedc","abc","abcdefg","abcdfg")))
    CX=dict(A=-2.25,B=.2,C=2.35)
    def place(slot):
        w,s_=slot
        if w in "ABC": x,z,v=SEG[s_]; return (CX[w]+x*LEN*1.06,.42,5+z*LEN*1.06),v
        return ((-1.03,.42,5),1 if s_=="v" else 0)
    def stick(slot,l=None):
        (x,y,z),v=place(slot); l=l or (LEN*.94 if slot[0] in "ABC" else .72)
        e=empty((x,y,z)); a=cube((x,y,z),(l,.15,.15),W_,.03); q=ball((x+l/2,y,z),.115,H_,(1.25,1,1)); adopt(a,e); adopt(q,e); key(e,1,"rotation_euler",(0,-math.pi/2 if v else 0,0)); return e
    a,op,b_,c=T["equation"]; have=[("A",s_) for s_ in DIG[a]]+[("B",s_) for s_ in DIG[b_]]+[("C",s_) for s_ in DIG[c]]+[("op","h")]+([("op","v")] if op=="+" else [])
    st_={sl:stick(sl) for sl in have}
    for dz in (.17,-.17): cube((1.28,.42,5+dz),(.55,.13,.13),W_,.03)
    fr,to=map(tuple,T["move"]); e=st_[fr]; p1_,v1=place(to); p0_=e.location.copy()
    key(e,drop,"location",p0_); key(e,drop,"rotation_euler",(0,-math.pi/2 if place(fr)[1] else 0,0))
    key(e,drop+9,"location",(p0_+Vector(p1_))/2+Vector((0,-1.6,.5))); key(e,drop+20,"location",Vector(p1_)); key(e,drop+20,"rotation_euler",(0,-math.pi/2 if v1 else 0,0))
    ring(p0_.x,.3,p0_.z,.5,RED,drop-4,drop+8); ring(p1_[0],.3,p1_[2],.72,GLOW,drop+18)
    closeup(0,5,17)
elif KIND=="memory":
    cabinet(mat("EFE3E8" if THEME!="garden" else "FFFFFF",.7,coat=0)); gx=lambda i:(i%3-1)*2.05; gz=lambda i:6.05-(i//3)*1.98
    for x in (-1.03,1.03): cube((x,.1,4.95),(.14,1.3,6),ROSE,.05)
    for z in (3.93,5.91): cube((0,.1,z),(6.4,1.3,.14),ROSE,.05)
    def item(w,x,z):
        y=-.05; m=lambda h,r=.35:mat(h,r,coat=1); s_=1.15
        if w=="duck": Y=m("FFD23F"); return [ball((x,y,z+.36),.48,Y,(1.1,.8,.75)),ball((x+.26,y,z+.88),.3,Y),ball((x+.6,y,z+.84),.13,m("F07F23"),(1.3,.9,.5)),ball((x+.36,y-.26,z+.96),.05,BLACK)]
        if w=="die": return [cube((x,y,z+.52),(1,.9,1),CREAM,.13)]+[cyl((x+a*.27,y-.46,z+.52+b_*.27),.09,.04,INK,bev=0) for a,b_ in ((-1,-1),(-1,1),(1,-1),(1,1),(0,0))]
        if w=="crown": return [cyl((x,y,z+.3),.5,.45,GOLD,(0,0,0),.03)]+[cone((x+math.cos(a*math.tau/7)*.45,y+math.sin(a*math.tau/7)*.45,z+.72),.15,.01,.42,GOLD) for a in range(7)]+[ball((x+math.cos(a*math.tau/7)*.45,y+math.sin(a*math.tau/7)*.45,z+.97),.06,m("E4573D")) for a in range(7)]
        if w=="candle":
            fm=mat("FFB347",.4,emit=7); q=fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; d0,d1=th0+int((th1-th0)*.45),th1-2      # the flame goes out with the lights, or it gives the answer away
            for f,v in ((d0-4,7),(d0-1,0),(d1-3,0),(d1,7)): q.default_value=v; q.keyframe_insert("default_value",frame=f)
            return [cyl((x,y,z+.08),.42,.12,GOLD,(0,0,0),.03),cyl((x,y,z+.55),.2,.85,CREAM,(0,0,0),.03),ball((x,y,z+1.12),.12,fm,(.8,.8,1.6))]
        if w=="books": return [cube((x+dx,y,z+.13+i*.25),(1.15-.1*i,.8,.23),m(c),.03) for i,(dx,c) in enumerate(((0,"912343"),(.08,"2B4C8C"),(-.05,"F4B73B"),(.05,"3F9B57")))]
        if w=="mug": return [cyl((x-.08,y,z+.48),.4,.9,m("2BA6A0"),(0,0,0)),torus((x+.4,y,z+.5),.24,.07,m("2BA6A0"))]
        if w=="cactus": G=m("3F9B57"); return [cone((x,y,z+.2),.28,.38,.4,m("D9703F")),ball((x,y,z+.75),.3,G,(1,1,1.5)),ball((x+.34,y,z+.8),.12,G,(1,1,1.8)),ball((x-.34,y,z+.65),.12,G,(1,1,1.8))]
        if w=="ball": return [ball((x,y,z+.52),.5,m("E4573D")),torus((x,y,z+.52),.49,.05,CREAM),torus((x,y,z+.52),.49,.05,CREAM,(0,0,0))]
        if w=="tree": return [cone((x,y,z+.35+i*.3),.5-.12*i,.04,.5,m("2F6B4F",.8)) for i in range(3)]+[ball((x,y,z+1.25),.1,GOLD)]
        if w=="cake": return [cube((x,y,z+.2),(1,.7,.32),m("B5653A",.8),.04),cube((x,y,z+.42),(1,.7,.12),m("FF83BC"),.04),cube((x,y,z+.62),(1,.7,.28),m("B5653A",.8),.04),cube((x,y,z+.82),(1,.7,.12),m("FF83BC"),.04),ball((x,y,z+.98),.13,m("B3123B"))]
        if w=="trophy": return [cyl((x,y,z+.12),.34,.22,INK,(0,0,0)),cyl((x,y,z+.36),.08,.3,GOLD,(0,0,0)),cone((x,y,z+.82),.2,.46,.65,GOLD)]+[torus((x+d_*.46,y,z+.85),.18,.05,GOLD) for d_ in (-1,1)]
        if w=="photo": return [cube((x,y,z+.55),(1.1,.1,1.1),GOLD,.04),cube((x,y-.06,z+.55),(.9,.04,.9),m("BFE0D2"),0),ball((x,y-.08,z+.45),.2,PINK,(1,.2,1.3))]
        return [torus((x-.25,y,z+.55),.24,.07,GOLD),cube((x+.25,y,z+.55),(.7,.1,.12),GOLD,.02),cube((x+.45,y,z+.42),(.1,.1,.22),GOLD,.02),cube((x+.28,y,z+.44),(.1,.1,.18),GOLD,.02)]
    sw=th1-4; DARK_T.append((th0+int((th1-th0)*.45),th1-2))
    for i,w in enumerate(T["items"]):
        for q in item(w,gx(i),gz(i)-.03):
            if i==T["answer"]: show(q,1,sw)
        badge(i+1,gx(i)-.74,-.62,gz(i)+1.5,.2)
    for q in item(T["swap"],gx(T["answer"]),gz(T["answer"])-.03): show(q,sw)
    ring(gx(T["answer"]),-.75,gz(T["answer"])+.6,.85,GLOW,drop+3,None,.09); closeup(gx(T["answer"]),gz(T["answer"])+.6)
elif KIND=="chess":
    SY,SZ=6.9,2.2; C_=.8; ox=lambda f:(f-3.5)*C_; oy=lambda r:(r-3.5)*C_-1.0
    cube((0,4.6,1.1),(7.6,2.7,2.2),ROSE,.14); cube((0,3.22,2.02),(7.7,.12,.2),GOLD,.04)
    cube((0,-1.0,.06),(8*C_+.4,8*C_+.4,.12),INK,.05); A_,B_=mat("F6E7D8",.35,coat=.6),mat(BOARD,.35,coat=.6)
    for f_ in range(8):
        for r_ in range(8): cube((ox(f_),oy(r_),.14),(C_,C_,.06),B_ if (f_+r_)%2==0 else A_,0)
    def piece(p,f_,r_):
        x,y,z=ox(f_),oy(r_),.17; m=PINK if p.isupper() else INK; t=p.lower(); V=(0,0,0); e=empty((x,y,0)); h={"p":.5,"r":.6,"n":.55,"b":.8,"q":1.0,"k":1.05}[t]
        o=[cyl((x,y,z+.06),.3,.12,m,V,.03),cone((x,y,z+.1+h/2),.24,.11,h,m,V,.02)]; top=z+.1+h
        if t=="p": o.append(ball((x,y,top+.08),.17,m))
        if t=="r": o+=[cyl((x,y,top+.04),.23,.2,m,V,.02)]+[cube((x+math.cos(a*math.tau/5)*.17,y+math.sin(a*math.tau/5)*.17,top+.2),(.1,.1,.14),m,.01) for a in range(5)]
        if t=="n": o+=[ball((x,y,top+.12),.2,m,(.8,1,1.5)),ball((x,y-.2,top+.22),.13,m,(.8,1.6,.8)),cone((x,y+.05,top+.45),.07,.01,.16,m,V,0)]
        if t=="b": o+=[ball((x,y,top+.12),.17,m,(1,1,1.4)),ball((x,y,top+.4),.06,GOLD)]
        if t=="q": o+=[cone((x,y,top+.08),.13,.25,.22,m,V,.01),ball((x,y,top+.27),.1,GOLD)]+[ball((x+math.cos(a*math.tau/6)*.22,y+math.sin(a*math.tau/6)*.22,top+.22),.05,m) for a in range(6)]
        if t=="k": o+=[cone((x,y,top+.08),.13,.23,.22,m,V,.01),cube((x,y,top+.38),(.08,.08,.36),GOLD,.01),cube((x,y,top+.42),(.24,.08,.08),GOLD,.01)]
        for q in o: adopt(q,e)
        return e
    sq=lambda s_:("abcdefgh".index(s_[0]),int(s_[1])-1); men={}
    for r_,row in enumerate(T["fen"].split("/")):
        f_=0
        for ch in row:
            if ch.isdigit(): f_+=int(ch)
            else: men[(f_,7-r_)]=(piece(ch,f_,7-r_),ch); f_+=1
    mv=T["move"]; a_,b_=sq(mv[:2]),sq(mv[2:4]); e=men[a_][0]
    if b_ in men: key(men[b_][0],drop+9,"scale",Vector((1,1,1))); key(men[b_][0],drop+12,"scale",Vector((0,0,0)))
    P1=Vector((ox(b_[0]),oy(b_[1]),0)); P0_=e.location.copy()
    key(e,drop,"location",P0_); key(e,drop+7,"location",(P0_+P1)/2+Vector((0,0,1.2))); key(e,drop+14,"location",P1)
    k_=[v for v in men.values() if v[1]=="k"][0][0]; key(k_,burst,"rotation_euler",(0,0,0)); key(k_,burst+12,"rotation_euler",(0,1.45,0))
    for L_,s_ in zip("ABC",T["options"]):
        f_,r_=sq(s_); d_=cyl((ox(f_),oy(r_),.2),.33,.05,mat("FFD23F",.4,emit=.6),(0,0,0),.02); show(d_,ru0,drop); p_=cyl((ox(f_),oy(r_),.6),.03,.8,CREAM,(0,0,0),0); show(p_,ru0,drop); d_=cyl((ox(f_),oy(r_),1.2),.32,.08,mat("FFD23F",.4,emit=.5),(math.radians(52),0,0),.02); show(d_,ru0,drop)
        t_=text(L_,(ox(f_),oy(r_)-.04,1.235),.42,INK,.015); t_.rotation_euler=(math.radians(52),0,0); show(t_,ru0,drop)
    o=torus((P0_.x,P0_.y,.2),.4,.05,CYAN,(0,0,0)); show(o,ru0,drop); pulse(o,ru0,drop)
    o=torus((P1.x,P1.y,.2),.42,.06,GLOW,(0,0,0)); show(o,drop+12); pulse(o,drop+12,r1+40,12)
    WIDE=((0,-16.8,13.4),(0,.4,2.3),(0,-1,.6)); PUSH=((0,-15.8,12.7),(0,.35,2.2),(0,-1,.6)); TH=((3*MS,-14.5,11),(.2,0,1.2),(0,-1,.5)); TH2=((2*MS,-14,10.6),(.2,0,1.2),(0,-1,.5))
    REV=((P1.x*.5+2,-11.5,7.5),(P1.x*.6,P1.y*.5,.8),(P1.x,P1.y,.4)); REV2=((P1.x*.5+1.2,-11,7.2),(P1.x*.6,P1.y*.5,.8),(P1.x,P1.y,.4))
