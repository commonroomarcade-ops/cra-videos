"""puzzles.py : the puzzles, built as real things standing in the room. Each has a place to look from and moves when the answer comes."""
from kit import *
def ease(u): u=max(0,min(1,u)); return u*u*(3-2*u)
class Tiles:
    """Wooden letter tiles on a rail. At the answer they hop into order."""
    def __init__(s,p,at):
        x,y,z=at; n=len(p["show"]); s.w=.74; s.x0=x-(n-1)*s.w/2; s.y=y; s.z=z+.52; W=wood("B98254","E0B07E"); cube((x,y+.1,z+.06),(n*s.w+.5,.75,.12),W,.05); cube((x,y-.2,z+.16),(n*s.w+.5,.1,.14),W,.04)
        left=list(range(n)); s.T=[]
        for i,c in enumerate(p["show"]):
            j=next(q for q in left if p["answer"][q]==c); left.remove(j); g=empty((s.x0+i*s.w,y,s.z)); b=cube((0,0,0),(.66,.2,.78),mat("FFDFA3",.45,coat=.35,bump=.02),.07); t=text(c,(0,-.11,-.01),.62,mat("4A2747",.4,bump=0),.02)
            b.parent=t.parent=g; g.rotation_euler=(-.12,0,0); s.T.append((g,i,j))
        s.look=((x,y+.9,z+1.45),12.0); s.zoom=((x,y,z+.7),9.6); s.box=[(x-n*.42,y-.3,z),(x+n*.42,y-.3,z),(x-n*.42,y,z+2.4),(x+n*.42,y,z+2.4)]
    def at(s,t,rv):
        for k,(g,i,j) in enumerate(s.T):
            u=ease((t-rv-k*.05)/.5); g.location=(s.x0+(i+(j-i)*u)*s.w,s.y-(.3 if j!=i else 0)*math.sin(PI*u)*(1 if k%2 else -.0),s.z+.75*math.sin(PI*u)*(1 if k%2 else .55)); b=(t-rv-.75-j*.07)/.3; g.location.z+=.22*math.sin(PI*b) if 0<b<1 else 0; g.rotation_euler=(-.12,.05*math.sin(t*1.3+i*1.7)*(1-u),0)
        return round(t,3)
class Odd:
    """Twelve little things on a stand, numbered. One doesn't belong."""
    def __init__(s,p,at):
        x,y,z=at; s.y=y; s.a=p["answer"]-1; W=wood("B98254","E0B07E"); s.I=[]; sx,sz=1.02,1.34
        for r in range(3):
            zz=z+.34+(2-r)*sz; yy=y+(2-r)*.34; cube((x,yy+.1,zz-.06),(4.3,1.0,.12),W,.04); cube((x,yy+.55,zz+.5),(4.3,.06,1.2),mat("5FBFBE",.7,bump=.02),.02)
            for c in range(4):
                i=r*4+c; cx=x+(c-1.5)*sx; g=empty((cx,yy,zz)); [setattr(o,"parent",g) for o in getattr(s,p["items"])(i==s.a)]; s.I.append((g,(cx,yy,zz))); cyl((cx,yy-.43,zz-.06),.155,.03,mat("FFFFFF",.5,bump=0),(PI/2,0,0),.01); text(str(i+1),(cx,yy-.455,zz-.065),.2,mat("5A3550",.5,bump=0),.004)
        for d in (-1,1): cube((x+d*2.2,y+.4,z+2.0),(.12,1.3,4.5),W,.04)
        s.look=((x,y,z+2.1),12.3); q=s.I[s.a][1]; s.zoom=((q[0],q[1],q[2]+.45),5.2); s.box=[(x-2.2,y-.4,z),(x+2.2,y-.4,z),(x-2.2,y+.8,z+4.1),(x+2.2,y+.8,z+4.1)]
    def ducks(s,odd):
        y=mat("FFD34A",.4,coat=.3,sss=.15,bump=0); o=mat("F58A3C",.4,coat=.3,bump=0); k=mat("2B1A2C",.12,coat=1,bump=0,vary=0); L=[]
        if odd:      # a lemon, doing his best
            m=mat("FFDB45",.5,coat=.2,sss=.15,bump=.14,grain=26); L+=[ball((0,0,.42),.36,m,(.86,.82,1.1),32),cone((0,0,.83),.12,.03,.14,m,bev=.02),cone((0,0,.02),.1,.05,.08,m)]; z=.5; yy=-.27
            L+=[ball((.06,0,.93),.07,mat("7CC06B",.5,bump=0),(1.7,.5,.5),16)]
        else: L+=[ball((0,.02,.25),.33,y,(1.05,1,.78),32),ball((0,-.02,.62),.245,y,None,32),ball((0,.3,.36),.1,y,(.8,1.3,.9),16)]+[ball((d*.31,.02,.28),.13,y,(.4,1,.7),16) for d in(-1,1)]; z=.66; yy=-.22
        L+=[ball((d*.1,yy,z),.042,k,(.85,.5,1.1),16) for d in(-1,1)]+[ball((d*.1+.012,yy-.02,z+.018),.014,glow("FFFFFF",1.5),seg=10) for d in(-1,1)]+[ball((0,yy-.045,z-.09),.085,o,(1.3,.9,.42),20)]+[ball((d*.165,yy+.035,z-.06),.035,mat("FF8E9E",.8,bump=0),(1,.3,.7),12) for d in(-1,1)]
        return L
    def at(s,t,rv):
        for i,(g,p) in enumerate(s.I):
            q=t*2.2+i*1.9; g.rotation_euler=(0,.05*math.sin(q),.16*math.sin(t*.9+i*2.3)); z=0; k=1+.02*math.sin(q*1.3)
            if t>rv and i==s.a: v=(t-rv)%.62/.62 if t<rv+1.24 else 0; z=.26*math.sin(PI*v)
            g.location=(p[0],p[1],p[2]+z); g.scale=(1/k**.5,1/k**.5,k)
        return round(t,3)
PLUM="4A2747"; A_Z="ABC"
def soft(h,**k): return mat(h,**{"rough":.42,"coat":.35,"bump":.01,"vary":.03,**k})
def sign(body,loc,r,size,h="FFF8EA",ink=PLUM): return [cyl(loc,r,.06,soft(h),(PI/2,0,0),.015),text(body,(loc[0],loc[1]-.035,loc[2]-.01),size,mat(ink,.5,bump=0),.006)]
def hold(objs,g):
    for o in objs:
        if o.parent is None: o.parent=g
    return g
def mini(kind):
    """Small toys about .8 tall, standing at the origin: used in sums, trays and grids."""
    k=mat("2B1A2C",.12,coat=1,bump=0,vary=0)
    if kind=="duck": return Odd.ducks(None,False)
    if kind=="lemon": return Odd.ducks(None,True)
    if kind=="cup": return [lathe((0,0,0),[(0,0),(.24,0),(.29,.08),(.31,.55),(.27,.55),(.25,.1),(0,.09)],soft("6FB4E8")),torus((.36,0,.3),.15,.04,soft("6FB4E8"),(PI/2,0,0)),torus((0,0,.43),.302,.02,soft("FFFFFF"))]
    if kind=="star":
        V=[(math.sin(i*PI/5)*(.42 if i%2==0 else .2),0,.42+math.cos(i*PI/5)*(.42 if i%2==0 else .2)) for i in range(10)]; o=mesh("star",V,[tuple(range(10))],soft("FFC93D")); q=o.modifiers.new("s","SOLIDIFY"); q.thickness=.2; q.offset=0; b=o.modifiers.new("b","BEVEL"); b.width=.05; b.segments=4; return [o]
    if kind=="heart":
        V=[]; n=40
        for i in range(n): a=i*2*PI/n; V.append((.027*16*math.sin(a)**3,0,.42+.027*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))))
        o=mesh("heart",V,[tuple(range(n))],soft("FF6F91")); q=o.modifiers.new("s","SOLIDIFY"); q.thickness=.22; q.offset=0; b=o.modifiers.new("b","BEVEL"); b.width=.06; b.segments=4; return [o]
    if kind=="apple": m=soft("F2545B"); return [ball((0,0,.34),.34,m,(1,1,.95)),cyl((0,0,.72),.025,.18,soft("8A5A3A"),v=10),ball((.1,0,.78),.1,soft("7CC06B"),(1.3,.5,.4),14)]
    if kind=="die": return [cube((0,0,.33),(.62,.62,.62),soft("FFFFFF"),.1)]+[ball((a*.17,-.31,.33+b*.17),.055,mat(PLUM,.4,bump=0),(1,.35,1),12) for a,b in((-1,-1),(-1,1),(1,-1),(1,1),(0,0))]
    if kind=="pawn": m=soft("F486B8"); return [lathe((0,0,0),[(0,0),(.27,0),(.28,.07),(.2,.13),(.12,.22),(.09,.42),(.16,.47),(.15,.51),(0,.52)],m),ball((0,0,.64),.17,m)]
    if kind=="mushroom": return [lathe((0,0,0),[(0,0),(.16,0),(.13,.2),(.14,.4),(0,.4)],soft("FFF1DC")),ball((0,0,.42),.34,soft("F2545B"),(1,1,.72)),*[ball((math.sin(a)*.24,-math.cos(a)*.24,.5+.06*q),.055,soft("FFFFFF"),(1,1,.6),12) for q,a in enumerate((-.7,0,.7))]]
    if kind=="button": m=soft("FF9F6B"); return [cyl((0,0,.33),.33,.12,m,(PI/2,0,0),.04),torus((0,-.06,.33),.25,.03,m,(PI/2,0,0))]+[cyl((a*.08,-.065,.33+b*.08),.035,.02,mat(PLUM,.5,bump=0),(PI/2,0,0),0,16) for a in(-1,1) for b in(-1,1)]
    if kind=="book": return [cube((0,0,.4),(.5,.24,.78),soft("7E8DE0"),.04),cube((.02,-.0,.4),(.47,.2,.72),soft("FFF6E2"),.01),cube((0,-.125,.52),(.3,.02,.1),soft("FFD34A"),0)]
    if kind=="candle": return [cyl((0,0,.06),.28,.1,soft("6FC7B8")),cyl((0,0,.36),.12,.56,soft("FFF1DC")),ball((0,0,.74),.07,glow("FFB84D",4),(1,1,1.6),16)]
    raise ValueError(kind)
def stage(w,x,y,z,h,col="5FBFBE"):
    W=wood("B98254","E0B07E"); cube((x,y+.1,z+.08),(w,.9,.16),W,.05); cube((x,y+.5,z+h/2+.1),(w-.12,.08,h),soft(col,rough=.7,coat=0),.03)
class Drop:
    """Four in a row. Columns are written from the bottom up: P pink, Y yellow."""
    def __init__(s,p,at):
        x,y,z=at; u=.57; s.y=y; s.X=lambda c:x+(c-3)*u; s.Z=lambda r:z+.55+r*u; blue=soft("5E86E8"); sl=cube((x,y,s.Z(2.5)),(7*u+.18,.34,6*u+.16),blue,0); C=[cyl((s.X(c),y,s.Z(r)),.225,1,blue,(PI/2,0,0),0,36) for c in range(7) for r in range(6)]
        bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in C]; bpy.context.view_layer.objects.active=C[0]; bpy.ops.object.join(); m=sl.modifiers.new("h","BOOLEAN"); m.object=C[0]; m.operation="DIFFERENCE"; m.solver="EXACT"; bpy.context.view_layer.objects.active=sl; sl.select_set(True); bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(C[0]); b=sl.modifiers.new("b","BEVEL"); b.width=.02; b.segments=2; b.limit_method="ANGLE"
        cube((x,y+.22,s.Z(2.5)),(7*u+.1,.05,6*u+.1),soft("DCE7FF",rough=.8,coat=0),0)
        for d in(-1,1): cube((x+d*(3.5*u+.17),y,z+.25+3.1*u),(.2,.5,6.2*u+.5),blue,.06); cube((x+d*(3.5*u+.17),y,z+.06),(.45,1.1,.14),blue,.05)
        for c in range(7): sign(str(c+1),(s.X(c),y-.02,s.Z(6)+.02),.2,.3)
        M={"P":soft("FF5FA2"),"Y":soft("FFDD55")}
        def disc(c,r,v): g=empty((s.X(c),y,s.Z(r))); hold([cyl((0,0,0),.24,.2,M[v],(PI/2,0,0),.05),torus((0,-.1,0),.14,.018,M[v],(PI/2,0,0))],g); return g
        s.D={(c,r):disc(c,r,v) for c,col in enumerate(p["board"]) for r,v in enumerate(col)}; a=p["answer"]-1; r=len(p["board"][a]); s.ar=(a,r); s.D[s.ar]=s.new=disc(a,r,"P"); s.line=line4([c+("P" if i==a else "") for i,c in enumerate(p["board"])],s.ar); s.top=s.Z(6.6)
        s.halo=[torus((s.X(c),y-.19,s.Z(r)),.25,.035,glow("FFF3B0",1.6),(PI/2,0,0)) for c,r in s.line]; s.look=((x,y,z+2.1),12.2); s.zoom=((x,y,z+2.1),10.6); s.box=[(x-2.3,y-.5,z),(x+2.3,y-.5,z),(x-2.3,y+.5,z+4.6),(x+2.3,y+.5,z+4.6)]
    def at(s,t,rv):
        u=t-rv; z1=s.Z(s.ar[1]); s.new.scale=(1,1,1) if u>0 else (0,0,0); d=s.top-z1; f=(2*d/22)**.5; z=z1+max(0,d-11*u*u) if u<f else z1+max(0,.3*math.sin(min(1,(u-f)/.24)*PI)); s.new.location=(s.X(s.ar[0]),s.y,z)
        for i,(h,c) in enumerate(zip(s.halo,s.line)): v=u-.75-i*.14; h.scale=(ease(v/.15),)*3; k=1+.1*math.sin(max(0,min(1,v/.3))*PI); s.D[c].scale=(k,k,k) if u>0 else ((1,1,1) if c!=s.ar else (0,0,0))
        return round(t,3) if 0<u<1.9 else int(u>0)
def line4(B,at=None):
    """The four pink discs in a row, if there are any."""
    g={(c,r):v for c,col in enumerate(B) for r,v in enumerate(col)}
    for (c,r),v in g.items():
        for dc,dr in((1,0),(0,1),(1,1),(1,-1)):
            L=[(c+i*dc,r+i*dr) for i in range(4)]
            if v=="P" and all(g.get(q)=="P" for q in L) and(at is None or at in L): return L
class Ttt:
    """Noughts and crosses. cells: nine letters, X pink cross, O nought, . empty."""
    def __init__(s,p,at):
        x,y,z=at; u=1.16; s.y=y; P=lambda i:(x+(i%3-1)*u,z+.3+u*(2.5-i//3)); W=wood("B98254","E0B07E"); cube((x,y+.16,z+.3+1.5*u),(3*u+.3,.16,3*u+.3),soft("FFF1D6",rough=.7,coat=0),.08); cube((x,y+.1,z+.09),(3*u+.7,.9,.18),W,.05)
        for d in(-.5,.5): cube((x+d*u,y+.04,z+.3+1.5*u),(.08,.1,3*u),W,.03); cube((x,y+.04,z+.3+(1.5+d)*u),(3*u,.1,.08),W,.03)
        def cross(g): hold([cube((0,0,0),(.86,.2,.2),soft("FF5FA2"),.07,(0,q*PI/4,0)) for q in(1,-1)],g)
        for i,c in enumerate(p["cells"]):
            a,b=P(i); g=empty((a,y-.08,b))
            if c=="X": cross(g)
            elif c=="O": hold([torus((0,0,0),.31,.11,soft("38A9A4"),(PI/2,0,0))],g)
            else: hold([text(str(i+1),(0,.1,0),.5,mat("9C7450",.7,bump=0),.004)],g)
        a,b=P(p["answer"]-1); s.g=empty((a,y-.1,b)); cross(s.g); L=next(l for l in LINES3 if p["answer"]-1 in l and all(p["cells"][q]=="X" or q==p["answer"]-1 for q in l)); (a0,b0),(a1,b1)=P(L[0]),P(L[2]); s.beam=cube(((a0+a1)/2,y-.26,(b0+b1)/2),(math.hypot(a1-a0,b1-b0)+.7,.08,.11),glow("FFE27A",1.5),.04,(0,-math.atan2(b1-b0,a1-a0),0))
        s.look=((x,y,z+2.0),11.6); s.zoom=((x,y,z+2.0),10.4); s.box=[(x-2,y-.5,z),(x+2,y-.5,z),(x-2,y+.5,z+4),(x+2,y+.5,z+4)]
    def at(s,t,rv): u=t-rv; k=ease(u/.22)+.25*math.sin(PI*max(0,min(1,(u-.12)/.3))); s.g.scale=(k,k,k); s.beam.scale=(ease((u-.6)/.4),1 if u>.6 else 0,1 if u>.6 else 0); return round(t,3) if 0<u<1.3 else int(u>0)
LINES3=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
class Sums:
    """Picture sums. rows: [[toy, toy, total]...]; ask: the toy to work out. The same toy is always worth the same."""
    def __init__(s,p,at):
        x,y,z=at; s.y=y; n=len(p["rows"]); h=1.22; H=(n+1)*h+.15; stage(4.5,x,y,z,H,"6C84DC"); ink=mat("FFFFFF",.5,bump=0); s.M=[]
        for r in range(n+1):
            zz=z+.2+(n-r)*h; cube((x,y+.12,zz-.05),(4.38,.66,.07),wood("B98254","E0B07E"),.02)
            if r<n:
                a,b,v=p["rows"][r]
                for q,px in((a,-1.55),(b,-.15)): g=hold(mini(q),empty((x+px,y,zz))); s.M.append((g,zz))
                text("+",(x-.86,y+.02,zz+.38),.6,ink,.03); text("=",(x+.55,y+.02,zz+.38),.6,ink,.03); text(str(v),(x+1.4,y+.02,zz+.4),.78,ink,.04)
            else:
                g=hold(mini(p["ask"]),empty((x-.75,y,zz))); s.M.append((g,zz)); text("=",(x+.1,y+.02,zz+.38),.6,ink,.03); s.q=text("?",(x+1.0,y+.02,zz+.42),.85,mat("FFE27A",.5,bump=0,emit=.3),.04); s.v=text(str(p["answer"]),(x+1.0,y+.02,zz+.42),.95,mat("FFE27A",.5,bump=0,emit=.3),.05)
        s.look=((x,y,z+H/2-.15),12.4); s.zoom=((x,y,z+1.2),9.4); s.box=[(x-2.3,y-.5,z),(x+2.3,y-.5,z),(x-2.3,y+.5,z+H),(x+2.3,y+.5,z+H)]
    def at(s,t,rv):
        u=t-rv; a=ease(1-u/.18); b=ease((u-.15)/.2)+.3*math.sin(PI*max(0,min(1,(u-.25)/.35))); s.q.scale=(a,a,a); s.v.scale=(b,b,b)
        for i,(g,z0) in enumerate(s.M): w=t*2+i*1.6; g.rotation_euler=(0,.05*math.sin(w),.1*math.sin(t*.9+i)); k=1+.018*math.sin(w*1.3); g.scale=(1,1,k)
        g,z0=s.M[-1]; v=(u%.6)/.6 if 0<u<1.2 else 0; g.location.z=z0+.2*math.sin(PI*v); return round(t,3)
class Cups:
    """Follow the cup. start and answer are 1 to 3; swaps: pairs of places. Show it, shuffle it (the shot marked shuffle), lift it."""
    high=3.4
    def __init__(s,p,at):
        x,y,z=at; s.x,s.y,s.z=x,y,z; s.p=p; s.C=[]; s.P=lambda i:x+(i-1)*1.42
        for i in range(3): g=empty((0,0,0)); m=soft(("F486B8","FFC93D","6FB4E8")[i] if p.get("colours") else "F486B8"); hold([lathe((0,0,0),[(.56,0),(.56,.06),(.52,.08),(.42,1.12),(.36,1.2),(0,1.2)],m,64),torus((0,0,.05),.56,.05,soft("FFFFFF")),torus((0,0,.95),.44,.03,soft("FFFFFF"))],g); s.C.append(g)
        for i in range(3): sign(str(i+1),(s.P(i),y-1.05,z+.17),.17,.24)
        s.b=hold([o for o in mini(p.get("thing","button"))],empty((0,0,0))); s.b.scale=(.95,)*3; cube((x,y-.1,z+.01),(4.5,2.5,.06),felt("9ADBC9"),.03)
        s.look=((x,y-.1,z+.75),12.2); s.zoom=((s.P(p["answer"]-1)*.7+x*.3,y,z+.7),8.6); s.box=[(x-2.4,y-1.6,z),(x+2.4,y-1.6,z),(x-2.4,y+1.5,z+2.6),(x+2.4,y+1.5,z+2.6)]
    def at(s,t,rv):
        a,b=s.tl.get("shuffle",(1e9,1e9)); n=len(s.p["swaps"]); pos=[0,1,2]; st=s.p["start"]-1; a+=.25; d=(b-a-.1)/n; XY=[None]*3
        for i,(p,q) in enumerate(s.p["swaps"]):
            p-=1; q-=1; u=(t-a-i*d)/(d*.94)
            if u<=0: break
            A,B=pos.index(p),pos.index(q)
            if u>=1: pos[A],pos[B]=q,p; continue
            e=ease(u); arc=math.sin(PI*e)*(.95 if abs(p-q)==1 else 1.15); XY[A]=(s.P(p)+(s.P(q)-s.P(p))*e,s.y-arc*.75); XY[B]=(s.P(q)+(s.P(p)-s.P(q))*e,s.y+arc*.75); break
        sh=s.tl.get("show",(0,0)); l1=ease((t-sh[0]-.25)/.35)*ease((sh[1]-.15-t)/.35); l2=ease((t-rv)/.35)
        for i,g in enumerate(s.C):
            xy=XY[i] or (s.P(pos[i]),s.y); up=(l1 if t<a else l2)*1.15 if i==st else 0; g.location=(xy[0],xy[1]+.25*up,s.z+.05+up); g.rotation_euler=(-.35*up,0,0)
            if i==st: v=(t-rv-.4)%.6/.6 if rv+.4<t<rv+1.6 else 0; s.b.location=(xy[0],xy[1]-.1*up,s.z+.05+.22*math.sin(PI*v)); s.b.rotation_euler=(0,0,.5*math.sin(6*v) if v else 0)
        return round(t,3)
class Next:
    """What comes next? times: little clocks as hour or hour and a half (4.5 is half past four); options: three more; answer: A, B or C."""
    def face(s,h,r=.43,col="FF9EB8"):
        L=[cyl((0,0,0),r,.16,soft(col),(PI/2,0,0),.05),cyl((0,-.085,0),r*.82,.02,soft("FFFDF6",rough=.6,coat=0),(PI/2,0,0),0)]
        if h is None: return L+[text("?",(0,-.1,0),.56,mat(PLUM,.5,bump=0),.02)]
        for q in range(12): a=q*PI/6; L.append(ball((math.sin(a)*r*.7,-.1,math.cos(a)*r*.7),.018 if q%3 else .028,mat(PLUM,.5,bump=0),seg=10))
        for ln,w,a in((r*.4,.05,h%12/12*2*PI),(r*.62,.035,(h%1)*2*PI)): L.append(cube((math.sin(a)*ln/2,-.115,math.cos(a)*ln/2),(w,.03,ln),mat(PLUM,.5,bump=0),0,(0,a,0)))
        return L
    def __init__(s,p,at):
        x,y,z=at; s.y=y; n=len(p["times"])+1; stage(4.6,x,y,z,3.9,"BFA8F0"); u=.92 if n==5 else 1.1; s.a=A_Z.index(p["answer"]); s.to=(x+(n-1)/2*u-(n-1)*0,y-.05,z+3.1); s.gs=[]
        for i,h in enumerate(p["times"]+[None]): g=hold(s.face(h,.41),empty((x+(i-(n-1)/2)*u,y-.05,z+3.1))); s.gs.append(g)
        s.q=s.gs[-1]; s.to=tuple(s.q.location); s.o=[]
        for i,h in enumerate(p["options"]): px=x+(i-1)*1.42; g=hold(s.face(h,.52,"FFD34A"),empty((px,y-.05,z+1.3))); s.o.append((g,(px,y-.05,z+1.3))); sign(A_Z[i],(px,y-.3,z+.42),.2,.28)
        s.look=((x,y,z+2.0),12.4); s.zoom=((x,y,z+2.2),11); s.box=[(x-2.35,y-.5,z),(x+2.35,y-.5,z),(x-2.35,y+.5,z+4.1),(x+2.35,y+.5,z+4.1)]
    def at(s,t,rv):
        u=t-rv; e=ease(u/.6)
        for i,(g,p) in enumerate(s.o):
            if i==s.a: g.location=tuple(a+(b-a)*e for a,b in zip((p[0],p[1]-.25*math.sin(PI*e),p[2]),s.to)); k=1-.2*e+.18*math.sin(PI*max(0,min(1,(u-.6)/.35))); g.scale=(k,k,k)
            else: k=1-.25*ease((u-.2)/.3); g.scale=(k,k,k)
        k=1-ease((u-.35)/.2); s.q.scale=(k,k,k); return round(t,3) if 0<u<1.2 else int(u>0)
class Domino:
    """A chain with a gap. left, right: dominoes each side; options: three; answer: A, B or C."""
    def tile(s,a,b):
        L=[cube((0,0,0),(1.24,.2,.64),soft("FFF8EA"),.07),cube((0,-.105,0),(.03,.02,.5),mat("D9BFA6",.6,bump=0),0)]; C={1:"F2545B",2:"F58A3C",3:"38A9A4",4:"5E86E8",5:"9A6BE0",6:"FF5FA2",0:"FFFFFF"}
        PIP={0:[],1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(-1,1),(1,-1),(1,1)],5:[(-1,-1),(-1,1),(1,-1),(1,1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
        for d,v in((-1,a),(1,b)): L+=[cyl((d*.31+i*.16,-.1,j*.17),.058,.03,mat(C[v],.4,coat=.3,bump=0),(PI/2,0,0),.008,20) for i,j in PIP[v]]
        return L
    def __init__(s,p,at):
        x,y,z=at; s.y=y; stage(4.6,x,y,z,3.4,"F7A9A0"); zz=z+2.55; s.a=A_Z.index(p["answer"]); hold(s.tile(*p["left"]),empty((x-1.36,y-.05,zz))); hold(s.tile(*p["right"]),empty((x+1.36,y-.05,zz))); s.to=(x,y-.05,zz); s.q=hold([cube((0,.05,0),(1.24,.05,.64),soft("FFD9D2",rough=.8,coat=0),.05),text("?",(0,0,0),.5,mat(PLUM,.5,bump=0),.01)],empty(s.to)); s.o=[]
        for i,(a,b) in enumerate(p["options"]): px=x+(i-1)*1.46; g=hold(s.tile(a,b),empty((px,y-.05,z+1.15))); s.o.append((g,(px,y-.05,z+1.15))); sign(A_Z[i],(px,y-.3,z+.5),.2,.28)
        s.flip=p["options"][s.a][0]!=p["left"][1]; s.look=((x,y,z+1.85),12.4); s.zoom=((x,y,z+2.1),10.6); s.box=[(x-2.35,y-.5,z),(x+2.35,y-.5,z),(x-2.35,y+.5,z+3.7),(x+2.35,y+.5,z+3.7)]
    def at(s,t,rv):
        u=t-rv; e=ease(u/.65); g,p=s.o[s.a]; g.location=tuple(a+(b-a)*e for a,b in zip((p[0],p[1]-.3*math.sin(PI*e),p[2]),s.to)); g.rotation_euler=(0,PI*e if s.flip else 0,0); k=1+.14*math.sin(PI*max(0,min(1,(u-.62)/.35))); g.scale=(k,k,k); k=1-ease((u-.3)/.2); s.q.scale=(k,k,k); return round(t,3) if 0<u<1.2 else int(u>0)
class Changed:
    """Nine toys on a tray. A cloth comes down (the shot marked hide) and one of them is different. becomes: what it turns into."""
    def __init__(s,p,at):
        x,y,z=at; s.y=y; s.p=p; stage(4.3,x,y,z,4.1,"8FD0E6"); W=wood("B98254","E0B07E"); s.M=[]; a=p["answer"]-1
        for i,k in enumerate(p["toys"]):
            zz=z+.2+(2-i//3)*1.3; px=x+(i%3-1)*1.35
            if i%3==0: cube((x,y+.12,zz-.05),(4.2,.66,.07),W,.02)
            g=hold(mini(k),empty((px,y,zz))); sign(str(i+1),(px+.42,y-.28,zz+.1),.13,.19); s.M.append(g)
            if i==a: s.old=g; s.new=hold(mini(p["becomes"]),empty((px,y,zz)))
        s.halo=torus((x+(a%3-1)*1.35,y-.3,z+.62+(2-a//3)*1.3),.58,.05,glow("FFE27A",1.5),(PI/2,0,0)); s.cloth=curtain(x-2.25,y-.55,z+.1,z+4.3,4.5,"F486B8",1,0); s.look=((x,y,z+2.1),12.2); s.zoom=((x+(a%3-1)*.9,y,z+.9+(2-a//3)*1.0),8.2); s.box=[(x-2.35,y-.9,z),(x+2.35,y-.9,z),(x-2.35,y+.5,z+4.4),(x+2.35,y+.5,z+4.4)]; s.top=z+4.3
    def at(s,t,rv):
        a,b=s.tl["hide"]; down=ease((t-a)/.4)*ease((b-t)/.45); s.cloth.scale=(1,1,max(.001,down)); s.cloth.location=(0,0,s.top*(1-down)); s.cloth.hide_render=down<.01; swapped=t>(a+b)/2
        for g,on in((s.old,not swapped),(s.new,swapped)): g.scale=(1,1,1) if on else (0,0,0)
        u=t-rv; s.halo.scale=(ease(u/.25),)*3; return round(t,3) if a-.1<t<b+.1 or 0<u<.4 else (int(swapped),int(u>0))
class Chess:
    """One move wins. fen: the position, pink to move; piece: the square it stands on; moves: three squares; answer: A, B or C."""
    high=9.4
    def __init__(s,p,at):
        x,y,z=at; u=.53; s.y=y; s.u=u; P=lambda q:(x+(ord(q[0])-97-3.5)*u,y+(int(q[1])-4.5)*u,z+.17); cube((x,y,z+.07),(8*u+.34,8*u+.34,.14),wood("8A5A3A","B98254"),.05); boxes([(x+(i-3.5)*u,y+(j-3.5)*u,z+.15,u,u,.03,(i+j)%2) for i in range(8) for j in range(8)],[soft("7FB7A6",rough=.6,coat=.1),soft("FFF1D6",rough=.6,coat=.1)])
        pk=soft("FF6FAE"); gr=soft("6A6F8C"); prof={"p":[(.17,0),(.17,.05),(.09,.14),(.07,.3),(.12,.34),(0,.36)],"r":[(.19,0),(.19,.06),(.13,.14),(.12,.44),(.17,.48),(.17,.62),(.1,.62),(.1,.54),(0,.54)],"b":[(.19,0),(.19,.06),(.1,.16),(.08,.46),(.14,.5),(.12,.66),(.03,.8),(0,.81)],"q":[(.2,0),(.2,.06),(.11,.17),(.09,.58),(.19,.78),(.1,.8),(.06,.88),(0,.9)],"k":[(.2,0),(.2,.06),(.12,.17),(.1,.6),(.19,.76),(.12,.84),(0,.85)]}; s.G={}
        for r,row in enumerate(p["fen"].split()[0].split("/")):
            c=0
            for ch in row:
                if ch.isdigit(): c+=int(ch); continue
                q="abcdefgh"[c]+str(8-r); c+=1; m=pk if ch.isupper() else gr; k=ch.lower(); g=empty(P(q))
                if k=="n":
                    a=svg("pinky_body",.011,m)+svg("pinky_mane",.014,m); bpy.context.view_layer.update(); B=[o.matrix_world@Vector(v) for o in a for v in o.bound_box]; lo=Vector([min(v[i] for v in B) for i in range(3)]); hi=Vector([max(v[i] for v in B) for i in range(3)]); f=.66/(hi.y-lo.y); ar=empty(); [adopt(o,ar) for o in a]; ar.scale=(f,f,f); ar.rotation_euler=(PI/2-.5,0,0); ar.location=(-(lo.x+hi.x)/2*f,-.02,-lo.y*f+.1); ar.parent=g; hold([lathe((0,0,0),[(0,0),(.2,0),(.2,.06),(.15,.11),(0,.12)],m,28)],g)
                else:
                    L=[lathe((0,0,0),prof[k],m,28)]
                    if k=="p": L.append(ball((0,0,.42),.12,m,seg=18))
                    if k=="k": L+=[cube((0,0,.96),(.06,.06,.24),m,.01),cube((0,0,.98),(.18,.06,.06),m,.01)]
                    hold(L,g)
                s.G[q]=g
        s.g=s.G[p["piece"]]; s.a0=P(p["piece"]); s.a1=P(p["moves"][A_Z.index(p["answer"])]); s.cap=s.G.get(p["moves"][A_Z.index(p["answer"])]); s.L=[]
        for i,q in enumerate(p["moves"]): a,b,c=P(q); e=empty((a,b,c+.02)); hold([cyl((0,0,0),.235,.04,soft("FFD34A"),bev=.01)],e); o=text(A_Z[i],(0,-.01,.025),.4,mat(PLUM,.5,bump=0),.005,(0,0,0)); o.parent=e; s.L.append(e)
        s.ring=torus((s.a0[0],s.a0[1],s.a0[2]+.02),.27,.03,glow("FFE27A",1.4)); s.look=((x,y+.1,z+.1),7.4); s.zoom=((s.a1[0]*.6+x*.4,s.a1[1]*.6+y*.4,z+.3),6.6); s.box=[(x-2.5,y-2.5,z),(x+2.5,y-2.5,z),(x-2.5,y+2.5,z+1.3),(x+2.5,y+2.5,z+1.3)]
    def at(s,t,rv):
        u=t-rv; e=ease(u/.6); s.g.location=(s.a0[0]+(s.a1[0]-s.a0[0])*e,s.a0[1]+(s.a1[1]-s.a0[1])*e,s.a0[2]+.8*math.sin(PI*e)); k=1-ease(u/.2)
        for q in s.L: q.scale=(k,k,k)
        if s.cap: k=1-ease((u-.35)/.2); s.cap.scale=(k,k,k)
        s.ring.location=(s.g.location.x,s.g.location.y,s.a0[2]+.02); k=1+.12*math.sin(t*5); s.ring.scale=(k,k,1); return round(t,3)
import sets as _sets; curtain=_sets.curtain
PUZZLES=dict(tiles=Tiles,odd=Odd,drop=Drop,ttt=Ttt,sums=Sums,cups=Cups,next=Next,domino=Domino,changed=Changed,chess=Chess)
for C_ in PUZZLES.values():
    def made(s,p,at,_i=C_.__init__): b=set(bpy.data.objects); _i(s,p,at); s.all=[o for o in bpy.data.objects if o not in b]
    C_.__init__=made
