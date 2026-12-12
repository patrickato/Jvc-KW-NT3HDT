import random,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageEnhance
random.seed(5)
W,H=800,480; Fp="/usr/share/fonts/truetype/dejavu/"
def fnt(n,s): return ImageFont.truetype(Fp+n,s)
MONOB="DejaVuSansMono-Bold.ttf"
vig=Image.new("L",(W,H),0); ImageDraw.Draw(vig).ellipse([-120,-80,W+120,H+80],fill=255); vig=vig.filter(ImageFilter.GaussianBlur(120))
GB=ImageFilter.GaussianBlur
def ctext(d,cx,y,s,f,fill): d.text((cx-d.textlength(s,font=f)/2,y),s,font=f,fill=fill)
def grade(img,extra_bloom=0.6):
    b=img.resize((W//3,H//3)).filter(GB(3)).resize((W,H)); img=ImageChops.add(img,ImageEnhance.Brightness(b).enhance(extra_bloom))
    r,g,bl=img.split(); img=Image.merge("RGB",(ImageChops.offset(r,2,0),g,ImageChops.offset(bl,-2,0)))
    n=(np.random.rand(H,W)*34).astype(np.uint8); gi=Image.fromarray(n); img=ImageChops.add(img,Image.merge("RGB",(gi,gi,gi)))
    img=ImageChops.multiply(img,Image.merge("RGB",(vig,vig,vig)))
    d=ImageDraw.Draw(img); d.rectangle([0,0,W,70],fill=(0,0,0)); d.rectangle([0,H-70,W,H],fill=(0,0,0))
    return img
def flare(img,fx,fy,amt):
    if amt<=0: return img
    lay=Image.new("RGB",(W,H),(0,0,0)); dl=ImageDraw.Draw(lay); c=int(255*min(1,amt))
    dl.line([(0,fy),(W,fy)],fill=(c,int(c*0.5),int(c*0.3)),width=2)
    rr=int(26*amt); dl.ellipse([fx-rr,fy-rr,fx+rr,fy+rr],fill=(c,c,c))
    for k,fr in enumerate([-0.6,0.4,0.9,1.5]):
        lx=int(W/2+(fx-W/2)*fr); ly=int(H/2+(fy-H/2)*fr); r2=int(8*amt*(1+k))
        dl.ellipse([lx-r2,ly-r2,lx+r2,ly+r2],outline=(int(c*0.5),int(c*0.3),int(c*0.6)),width=2)
    return ImageChops.add(img,lay.filter(GB(3)))
# icosahedron
P=(1+5**0.5)/2
VERT=[(-1,P,0),(1,P,0),(-1,-P,0),(1,-P,0),(0,-1,P),(0,1,P),(0,-1,-P),(0,1,-P),(P,0,-1),(P,0,1),(-P,0,-1),(-P,0,1)]
EDG=[(0,1),(0,5),(0,7),(0,10),(0,11),(1,5),(1,7),(1,8),(1,9),(2,3),(2,4),(2,6),(2,10),(2,11),(3,4),(3,6),(3,8),(3,9),(4,5),(4,9),(4,11),(5,9),(5,11),(6,7),(6,8),(6,10),(7,8),(7,10),(8,9),(10,11)]
def proj(v,a,b,sc,dist=4.6):
    x,y,z=v; x,z=x*math.cos(a)-z*math.sin(a),x*math.sin(a)+z*math.cos(a); y,z=y*math.cos(b)-z*math.sin(b),y*math.sin(b)+z*math.cos(b)
    f=sc/(dist-z); return (W/2+x*f,H/2+y*f,z)
stars=[[random.uniform(-1,1),random.uniform(-1,1),random.uniform(0.15,1.0)] for _ in range(240)]
CY=(120,225,255)
B=[0,58,142,240,312]
for fi in range(B[-1]):
    img=Image.new("RGB",(W,H),(2,3,5)); d=ImageDraw.Draw(img); fx=fy=W//2
    if fi<B[1]:  # spark
        q=fi/B[1]
        for s in stars[:80]:
            x=int(W/2+s[0]*300); y=int(H/2+s[1]*180); b=int(40+60*q*random.random()); d.point((x,y),fill=(b,b,int(b*1.2)))
        cr=int(4+30*q); d.ellipse([W//2-cr,H//2-cr,W//2+cr,H//2+cr],fill=(int(120+120*q),)*2+(255,))
        img=flare(img,W//2,H//2,0.25+0.5*q)
    elif fi<B[2]:  # warp
        q=(fi-B[1])/(B[2]-B[1]); spd=0.02+0.12*q
        for s in stars:
            z0=s[2]; s[2]-=spd
            if s[2]<0.05: s[0],s[1],s[2]=random.uniform(-1,1),random.uniform(-1,1),1.0; continue
            f1=380/s[2]; f0=380/z0; x1=W/2+s[0]*f1; y1=H/2+s[1]*f1; x0=W/2+s[0]*f0; y0=H/2+s[1]*f0
            b=int(min(255,120+140*(1-s[2]))); d.line([(x0,y0),(x1,y1)],fill=(int(b*0.7),int(b*0.85),b),width=1)
        if q>0.9: img=Image.blend(img,Image.new("RGB",(W,H),(255,255,255)),(q-0.9)/0.1*0.8)
        img=flare(img,W//2,H//2,0.2)
    elif fi<B[3]:  # forge
        q=(fi-B[2])/(B[3]-B[2]); a=fi*0.055; b=fi*0.032; sc=160+40*min(1,q*1.4)
        pts=[proj(v,a,b,sc) for v in VERT]; ne=int(len(EDG)*min(1,q*1.5))
        for ang in range(0,360,18):
            aa=math.radians(ang); d.line([(W/2,H/2),(W/2+260*math.cos(aa),H/2+260*math.sin(aa))],fill=(14,34,46),width=1)
        for ei,(i,j) in enumerate(EDG):
            if ei>=ne: break
            d.line([pts[i][:2],pts[j][:2]],fill=CY,width=2)
        for i in range(ne if ne<12 else 12):
            d.ellipse([pts[i][0]-3,pts[i][1]-3,pts[i][0]+3,pts[i][1]+3],fill=(210,245,255))
        for k in range(24):
            oa=k/24*math.tau+fi*0.06; orr=210; d.ellipse([W/2+orr*math.cos(oa)-2,H/2+orr*math.sin(oa)*0.5-2,W/2+orr*math.cos(oa)+2,H/2+orr*math.sin(oa)*0.5+2],fill=(70,160,210))
        img=flare(img,W//2,H//2,0.15+0.2*q)
    else:  # ignition
        q=(fi-B[3])/(B[4]-B[3]); a=fi*0.045; b=fi*0.028
        pts=[proj(v,a,b,195) for v in VERT]
        for i,j in EDG: d.line([pts[i][:2],pts[j][:2]],fill=CY,width=2)
        if q<0.5:
            sr=int(60+420*q*2); al=int(255*(1-q*2)); d.ellipse([W//2-sr,H//2-sr,W//2+sr,H//2+sr],outline=(al,al,al),width=3)
        amt=1.1*math.exp(-((q-0.08)**2)/0.004)+0.25
        img=flare(img,W//2,H//2,amt)
        if q>0.35:
            tf=fnt(MONOB,34); al=min(1,(q-0.35)/0.25); 
            ctext(img and ImageDraw.Draw(img),W//2,356,"SYSTEM ONLINE",tf,(int(230*al),int(248*al),255))
    img=grade(img, 0.7 if fi<B[2] else 0.6)
    img.save(f"framesc/f{fi:04d}.png")
print("frames",B[-1])
