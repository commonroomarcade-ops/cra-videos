from PIL import Image,ImageDraw,ImageFont
# face centre and the width of the square to keep, in 1080x1920 pictures
P={"pinky":(450,1130,960),"tock":(560,1180,880),"duck":(560,1040,820),"toaster":(545,1120,960),"cactus":(545,1030,900),"snowman":(545,1060,900)}
RING={"tock":"5FC9BE","duck":"FFD34A","king":"A9B0DA","mitten":"8CC9E8","toaster":"B9A6F2","cactus":"8AD191","snowman":"FF9EA8","pinky":"FF86B9"}; INK=(74,39,71)
F=lambda z: ImageFont.truetype("/tmp/m/font.ttf",z)
def sq(k,d): cx,cy,w=P[k]; im=Image.open(k+".png").convert("RGB"); x=min(max(0,cx-w/2),1080-w); y=min(max(0,cy-w/2),1920-w); return im.crop((int(x),int(y),int(x+w),int(y+w))).resize((d,d),Image.LANCZOS)
def circ(n): m=Image.new("L",(n*4,n*4),0); ImageDraw.Draw(m).ellipse((0,0,n*4-1,n*4-1),fill=255); return m.resize((n,n),Image.LANCZOS)
def disc(im,k,cx,cy,d): t=d//18; D=d+2*t; im.paste(Image.new("RGB",(D,D),"#"+RING[k]),(int(cx-D/2),int(cy-D/2)),circ(D)); im.paste(sq(k,d),(int(cx-d/2),int(cy-d/2)),circ(d))
def bg(W,H):
    g=Image.linear_gradient("L").resize((W,H)); return Image.composite(Image.new("RGB",(W,H),"#FFD9C7"),Image.new("RGB",(W,H),"#CDE9E2"),g)
def lamps(im,y,sag,n,lit,x0=0,x1=None,r=13):
    import math
    W=im.width; x1=x1 or W; d=ImageDraw.Draw(im,"RGBA"); pts=[(x0+(x1-x0)*i/60,y+sag*math.sin(math.pi*i/60)) for i in range(61)]; d.line(pts,fill=INK+(255,),width=3)
    for i in range(n):
        u=(i+.5)/n; x=x0+(x1-x0)*u; yy=y+sag*math.sin(math.pi*u)+r+3
        if i<lit: [d.ellipse((x-r*q,yy-r*q,x+r*q,yy+r*q),fill=(255,214,120,a)) for q,a in((3,26),(2.1,46))]
        d.ellipse((x-r,yy-r*1.25,x+r,yy+r*1.25),fill=(255,206,96,255) if i<lit else (255,250,240,255),outline=INK+(255,),width=2)
def t(im,x,y,s,z,c=INK): ImageDraw.Draw(im).text((x,y),s,font=F(z),fill=c,anchor="mm")
W,H=2560,1440; im=bg(W,H); lamps(im,524,26,26,26,160,2400,11)
for k,x in (("pinky",-545),("tock",545),("duck",-815),("toaster",815),("cactus",-1085),("snowman",1085)): disc(im,k,W/2+x,H/2+22,226)
t(im,W/2,H/2-40,"Common Room",112); t(im,W/2,H/2+72,"Arcade",112,(214,72,128)); t(im,W/2,H/2+160,"Play a puzzle. Light a lamp.",44); im.save("youtube-banner.jpg",quality=95)
W,H=1640,924; im=bg(W,H); lamps(im,120,60,20,20,0,1640,13); t(im,W/2,330,"Common Room Arcade",112); t(im,W/2,425,"Play a puzzle. Light a lamp.",50,(214,72,128))
for i,k in enumerate(("cactus","duck","pinky","tock","toaster","snowman")): disc(im,k,W/2+(i-2.5)*214,620,178)
im.save("facebook-cover.jpg",quality=95); sq("pinky",1080).save("profile-picture.jpg",quality=96)
for n,k in (("how-to-play","toaster"),("meet-everyone","duck"),("puzzles","tock"),("behind-the-scenes","pinky")): h=bg(1080,1080); disc(h,k,540,540,600); h.save(f"highlight-{n}.jpg",quality=95)
V=Image.new("RGB",(1500,950),"white"); V.paste(Image.open("youtube-banner.jpg").crop((0,508,2560,932)).resize((1500,248)),(0,0)); V.paste(Image.open("facebook-cover.jpg").resize((1000,563)),(0,260)); p=sq("pinky",300); V.paste(p,(1030,260),circ(300)); 
for i,n in enumerate(("how-to-play","meet-everyone","puzzles","behind-the-scenes")): V.paste(Image.open(f"highlight-{n}.jpg").resize((190,190)),(1030+(i%2)*200,570+(i//2)*195))
V.save("v.jpg")
