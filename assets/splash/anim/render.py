import os,random,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageEnhance
random.seed(7)
W,H=800,480; FPS=24; F="/usr/share/fonts/truetype/dejavu/"
def fnt(n,s): return ImageFont.truetype(F+n,s)
MONO="DejaVuSansMono.ttf"; MONOB="DejaVuSansMono-Bold.ttf"; SANSB="DejaVuSans-Bold.ttf"
# CRT scanline+vignette overlay (precomputed, multiplied in)
ov=Image.new("L",(W,H),255); od=ImageDraw.Draw(ov)
for y in range(0,H,3): od.line([(0,y),(W,y)],fill=205)
vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
vd.ellipse([-180,-120,W+180,H+120],fill=255); vig=vig.filter(ImageFilter.GaussianBlur(120))
def finish(img):
    img=ImageChops.multiply(img,Image.merge("RGB",(ov,ov,ov)))
    bloom=img.resize((W//3,H//3)).filter(ImageFilter.GaussianBlur(3)).resize((W,H))
    img=ImageChops.add(img,ImageEnhance.Brightness(bloom).enhance(0.55))
    img=ImageChops.multiply(img,Image.merge("RGB",(vig,vig,vig)))
    return img

G=(90,240,140); GD=(45,150,90); OKC=(170,255,195); AM=(255,176,0); AMB=(255,214,110)
RED=(255,70,60); CY=(70,220,255)

# ---- P1 terminal ----
LINES=[("> COLD BOOT","",G),
       ("CPU  SH-4A 400MHz ........ ","ONLINE",OKC),
       ("MEM  131072K ............. ","OK",OKC),
       ("BUS  init ................ ","OK",OKC),
       ("SEC  signature check ..... ","DISABLED",AM),
       ("SEC  crypto lock ......... ","NONE",AM),
       ("FS   mount /core ......... ","OK",OKC),
       ("NET  link ................ ","UP",OKC),
       ("SYS  ","ACCESS GRANTED",OKC)]
def p1(img,p):
    d=ImageDraw.Draw(img); fm=fnt(MONO,20)
    shown=int(p*len(LINES)*1.15)
    y=70
    for i,(a,b,c) in enumerate(LINES):
        if i>shown: break
        col=G if i<shown else G
        d.text((44,y),a,font=fm,fill=(G if a.startswith('>') else G))
        if b: d.text((44+d.textlength(a,font=fm),y),b,font=fm,fill=c)
        y+=38
    if (int(p*18)%2==0):
        xx=44+d.textlength(LINES[min(shown,len(LINES)-1)][0]+LINES[min(shown,len(LINES)-1)][1],font=fm)+6
        d.rectangle([xx,y-38,xx+12,y-38+24],fill=OKC)

# ---- P2 matrix ----
COLS=list(range(0,W,18)); mstate=None
def p2(img,p,first):
    global mstate
    if first or mstate is None:
        mstate=[dict(y=random.randint(-H,0),v=random.uniform(10,26),ln=random.randint(8,26),
                     ch=[random.choice("0123456789ABCDEF#%$<>/\\|") for _ in range(30)]) for _ in COLS]
    d=ImageDraw.Draw(img); fc=fnt(MONO,16)
    for ci,x in enumerate(COLS):
        s=mstate[ci]; s['y']+=s['v']
        if s['y']-s['ln']*18>H: s['y']=random.randint(-H//2,0); s['v']=random.uniform(10,26)
        for k in range(s['ln']):
            yy=int(s['y']-k*18)
            if 0<=yy<H:
                if k==0: col=(220,255,230)
                else:
                    b=max(20,int(230*(1-k/s['ln']))); col=(0,b,int(b*0.45))
                d.text((x,yy),s['ch'][(yy//18+k)%30],font=fc,fill=col)

# ---- P3 HUD targeting ----
def p3(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2
    col=AM if p<0.8 else (RED if int(p*20)%2 else AM)
    # concentric rings pulsing
    for i,r in enumerate((60,120,190)):
        rr=int(r+8*math.sin(p*8+i)); d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline=col,width=2)
    # crosshair
    d.line([(cx-240,cy),(cx-20,cy)],fill=col,width=1); d.line([(cx+20,cy),(cx+240,cy)],fill=col,width=1)
    d.line([(cx,cy-180),(cx,cy-18)],fill=col,width=1); d.line([(cx,cy+18),(cx,cy+180)],fill=col,width=1)
    # closing corner brackets
    off=int(210-150*min(1,p*1.3)); L=46
    for sx,sy in ((-1,-1),(1,-1),(-1,1),(1,1)):
        x=cx+sx*off; y=cy+sy*off
        d.line([(x,y),(x+sx*L,y)],fill=OKC if p>0.75 else AMB,width=3)
        d.line([(x,y),(x,y+sy*L)],fill=OKC if p>0.75 else AMB,width=3)
    # vertical scan sweep
    sy=int((p*2%1)*H); d.line([(0,sy),(W,sy)],fill=(255,230,150),width=1)
    fm=fnt(MONO,18); fb=fnt(MONOB,30)
    d.text((40,30),"SCANNING",font=fm,fill=col)
    d.text((W-250,30),f"X:{random.randint(0,0xFFFF):04X}  Y:{random.randint(0,0xFFFF):04X}",font=fm,fill=col)
    d.text((40,H-46),f"RANGE {int((1-p)*9999):04d}",font=fm,fill=col)
    if p>0.78:
        t="TARGET LOCKED"; d.text((cx-d.textlength(t,font=fb)/2,H-70),t,font=fb,fill=OKC)

# ---- P4 radar / defense grid ----
BLIPS=[(random.randint(80,W-80),random.randint(70,H-70)) for _ in range(7)]
def p4(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2+10; R=200
    for r in range(50,R+1,50): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(20,120,80),width=1)
    d.line([(cx-R,cy),(cx+R,cy)],fill=(20,120,80),width=1); d.line([(cx,cy-R),(cx,cy+R)],fill=(20,120,80),width=1)
    # sweep wedge
    ang=p*6.0; 
    for k in range(40):
        a=ang-k*0.03; al=max(0,1-k/40)
        x=cx+R*math.cos(a); y=cy+R*math.sin(a)
        d.line([(cx,cy),(x,y)],fill=(int(40+160*al),int(120+120*al),int(80+100*al)),width=1)
    # arcs between blips lighting up
    nshow=int(p*len(BLIPS))
    for i in range(nshow):
        bx,by=BLIPS[i]
        mx,my=(cx+bx)//2,(cy+by)//2-60
        pts=[]
        for t in [j/18 for j in range(19)]:
            xx=(1-t)**2*cx+2*(1-t)*t*mx+t*t*bx; yy=(1-t)**2*cy+2*(1-t)*t*my+t*t*by
            pts.append((xx,yy))
        d.line(pts,fill=CY,width=2)
        br=4+int(3*abs(math.sin(p*10+i))); d.ellipse([bx-br,by-br,bx+br,by+br],fill=(120,230,255))
    fm=fnt(MONO,18); fb=fnt(MONOB,28)
    d.text((40,30),"DEFENSE NET",font=fm,fill=(90,220,150))
    t="LINK ESTABLISHED" if p>0.5 else "ESTABLISHING LINK"
    d.text((cx-d.textlength(t,font=fb)/2,30),t,font=fb,fill=CY if p>0.5 else (90,200,160))

# ---- P5 power-up ----
def hexpts(cx,cy,r,rot=math.pi/6):
    return [(cx+r*math.cos(rot+i*math.pi/3),cy+r*math.sin(rot+i*math.pi/3)) for i in range(6)]
def p5(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2-20
    s=min(1,p*1.6); r=int(150*s)
    if r>8:
        d.polygon(hexpts(cx,cy,r),outline=CY,width=4)
        d.polygon(hexpts(cx,cy,int(r*0.78)),outline=(40,120,150),width=2)
        # central triangle
        tr=[(cx,cy-int(r*0.5)),(cx-int(r*0.45),cy+int(r*0.35)),(cx+int(r*0.45),cy+int(r*0.35))]
        d.polygon(tr,outline=(230,250,255),width=3)
        for a in range(0,360,30):
            aa=math.radians(a); x=cx+r*math.cos(aa); y=cy+r*math.sin(aa)
            d.line([(x,y),(cx+(r+18)*math.cos(aa),cy+(r+18)*math.sin(aa))],fill=CY,width=2)
    if p>0.5:
        fb=fnt(MONOB,34); t="SYSTEM ONLINE"
        d.text((cx-d.textlength(t,font=fb)/2,cy+r+30),t,font=fb,fill=(220,250,255))

B=[0,76,148,225,300,345]
prevphase=-1
for fi in range(B[-1]):
    img=Image.new("RGB",(W,H),(4,7,6))
    if fi<B[1]: ph,lp=0,(fi-B[0])/(B[1]-B[0])
    elif fi<B[2]: ph,lp=1,(fi-B[1])/(B[2]-B[1])
    elif fi<B[3]: ph,lp=2,(fi-B[2])/(B[3]-B[2])
    elif fi<B[4]: ph,lp=3,(fi-B[3])/(B[4]-B[3])
    else: ph,lp=4,(fi-B[4])/(B[5]-B[4])
    if ph==0: img=Image.new("RGB",(W,H),(3,6,4)); p1(img,lp)
    elif ph==1: p2(img,lp,ph!=prevphase)
    elif ph==2: p3(img,lp)
    elif ph==3: p4(img,lp)
    else: p5(img,lp)
    img=finish(img)
    # transition flash (first 2 frames of a new phase)
    if ph!=prevphase and ph>0:
        fl=Image.new("RGB",(W,H),(255,255,255)); img=Image.blend(img,fl,0.5)
    prevphase=ph
    img.save(f"frames/f{fi:04d}.png")
print("frames:",B[-1])
