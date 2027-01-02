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
for C_ in (Tiles,Odd):
    def made(s,p,at,_i=C_.__init__): b=set(bpy.data.objects); _i(s,p,at); s.all=[o for o in bpy.data.objects if o not in b]
    C_.__init__=made
PUZZLES=dict(tiles=Tiles,odd=Odd)
