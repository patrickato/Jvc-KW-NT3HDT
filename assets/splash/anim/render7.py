import os,random,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageEnhance
random.seed(11)
W,H=800,480; FPS=24; Fp="/usr/share/fonts/truetype/dejavu/"
def fnt(n,s): return ImageFont.truetype(Fp+n,s)
MONO="DejaVuSansMono.ttf"; MONOB="DejaVuSansMono-Bold.ttf"
# CRT overlays
ov=Image.new("L",(W,H),255); od=ImageDraw.Draw(ov)
for y in range(0,H,3): od.line([(0,y),(W,y)],fill=210)
vig=Image.new("L",(W,H),0); ImageDraw.Draw(vig).ellipse([-160,-110,W+160,H+110],fill=255)
vig=vig.filter(ImageFilter.GaussianBlur(110))
def finish(img,bloom=0.55):
    img=ImageChops.multiply(img,Image.merge("RGB",(ov,ov,ov)))
    b=img.resize((W//3,H//3)).filter(ImageFilter.GaussianBlur(3)).resize((W,H))
    img=ImageChops.add(img,ImageEnhance.Brightness(b).enhance(bloom))
    return ImageChops.multiply(img,Image.merge("RGB",(vig,vig,vig)))
def glitch(img,amt=8):
    r,g,b=img.split()
    img=Image.merge("RGB",(ImageChops.offset(r,-amt,0),g,ImageChops.offset(b,amt,0)))
    a=np.array(img)
    for _ in range(6):
        y=random.randint(0,H-12); h=random.randint(3,12); dx=random.randint(-30,30)
        a[y:y+h]=np.roll(a[y:y+h],dx,axis=1)
    return Image.fromarray(a)
def ctext(d,cx,y,s,f,fill): d.text((cx-d.textlength(s,font=f)/2,y),s,font=f,fill=fill)

G=(70,240,135); OKC=(170,255,200); AM=(255,176,0); RED=(255,55,45); CY=(70,220,255)
HUDG=(30,255,140); NVG=(90,255,120); MAG=(255,60,170)

def p_terminal(img,p):
    d=ImageDraw.Draw(img); fm=fnt(MONO,20)
    L=[("> COLD BOOT",OKC),("CPU SH-4A 400MHz ...... ONLINE",G),("MEM 131072K ........... OK",G),
       ("SEC crypto lock ....... NONE",AM),("SEC signature ......... BYPASSED",AM),
       ("NET link .............. UP",G),("SYS ACCESS GRANTED",OKC)]
    n=int(p*len(L)*1.2); y=84
    for i,(s,c) in enumerate(L):
        if i>n: break
        d.text((44,y),s,font=fm,fill=c); y+=40
    if int(p*16)%2==0: d.rectangle([44,y,56,y+22],fill=OKC)

def p_knight(img,p):
    d=ImageDraw.Draw(img); cells=14; cw=46; x0=(W-cells*cw)//2; cy=150
    head=(math.sin(p*math.tau*2.2)*0.5+0.5)*(cells-1)
    for i in range(cells):
        dist=abs(i-head); b=max(0,1-dist/2.2)
        c=(int(255*b),int(30*b),int(25*b)); d.rectangle([x0+i*cw+3,cy,x0+i*cw+cw-3,cy+30],fill=c)
    d.rectangle([x0-4,cy-5,x0+cells*cw+4,cy+35],outline=(120,20,16),width=2)
    # voice modulator bars
    bars=28; bw=20; bx=(W-bars*bw)//2; byc=330
    for i in range(bars):
        hh=int((abs(math.sin(p*14+i*0.5))*0.7+0.15)*90)
        d.rectangle([bx+i*bw+3,byc-hh,bx+i*bw+bw-3,byc+hh],fill=(220,40,34))
    fm=fnt(MONOB,24); ctext(d,W//2,40,"SCANNER ACTIVE",fm,RED); ctext(d,W//2,392,"VOICE SYNTH ONLINE",fnt(MONO,18),(200,60,55))

MST=None
def p_matrix(img,p,first):
    global MST
    if first or MST is None:
        MST=[dict(y=random.randint(-H,0),v=random.uniform(11,26),ln=random.randint(9,26),
                  ch=[random.choice("0123456789ABCDEF#%$<>/|") for _ in range(30)]) for _ in range(0,W,18)]
    d=ImageDraw.Draw(img); fc=fnt(MONO,16)
    for ci,x in enumerate(range(0,W,18)):
        s=MST[ci]; s['y']+=s['v']
        if s['y']-s['ln']*18>H: s['y']=random.randint(-H//2,0)
        for k in range(s['ln']):
            yy=int(s['y']-k*18)
            if 0<=yy<H:
                col=(220,255,230) if k==0 else (0,max(20,int(230*(1-k/s['ln']))),int(110*(1-k/s['ln'])))
                d.text((x,yy),s['ch'][(yy//18+k)%30],font=fc,fill=col)

def rot(cx,cy,x,y,a):
    s,c=math.sin(a),math.cos(a); dx,dy=x-cx,y-cy; return (cx+dx*c-dy*s, cy+dx*s+dy*c)
def p_jet(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2; fm=fnt(MONO,17); fb=fnt(MONOB,20)
    bank=math.radians(10*math.sin(p*3.2)); pitch=int(26*math.sin(p*2.1))
    # heading tape
    d.line([(140,40),(660,40)],fill=HUDG,width=1)
    hd=int(p*120)%360
    for i in range(-5,6):
        hx=cx+i*48-(int(p*120)%48); val=((hd+i*10)//10*10)%360
        d.line([(hx,34),(hx,46)],fill=HUDG,width=1); ctext(d,hx,48,f"{val:03d}",fnt(MONO,13),HUDG)
    d.polygon([(cx-6,30),(cx+6,30),(cx,40)],fill=HUDG)
    # boresight
    d.line([(cx-40,cy),(cx-14,cy)],fill=HUDG,width=2); d.line([(cx+14,cy),(cx+40,cy)],fill=HUDG,width=2)
    d.ellipse([cx-5,cy-5,cx+5,cy+5],outline=HUDG,width=2)
    # pitch ladder (rolled)
    for ang in range(-20,21,5):
        yy=cy-ang*6+pitch
        if ang==0:
            a,b=rot(cx,cy,cx-220,yy,bank),rot(cx,cy,cx+220,yy,bank); d.line([a,b],fill=HUDG,width=2)
        else:
            x1=cx-120 if ang>0 else cx-120
            for side in(-1,1):
                a=rot(cx,cy,cx+side*60,yy,bank); b=rot(cx,cy,cx+side*150,yy,bank)
                d.line([a,b],fill=HUDG,width=1)
                t=rot(cx,cy,cx+side*150,yy+(6 if ang>0 else -6),bank); d.line([b,t],fill=HUDG,width=1)
            lp=rot(cx,cy,cx+160,yy,bank); d.text(lp,f"{abs(ang)}",font=fnt(MONO,12),fill=HUDG)
    # speed/alt boxes
    d.rectangle([80,cy-18,150,cy+18],outline=HUDG,width=1); ctext(d,115,cy-9,f"{420+int(40*math.sin(p*5))}",fm,HUDG)
    d.rectangle([W-150,cy-18,W-80,cy+18],outline=HUDG,width=1); ctext(d,W-115,cy-9,f"{8800+int(300*math.sin(p*3))}",fm,HUDG)
    ctext(d,115,cy-34,"SPD",fnt(MONO,12),HUDG); ctext(d,W-115,cy-34,"ALT",fnt(MONO,12),HUDG)
    # flight path marker
    fx=cx+int(70*math.sin(p*2.0)); fy=cy+40
    d.ellipse([fx-8,fy-8,fx+8,fy+8],outline=HUDG,width=2); d.line([(fx-8,fy),(fx-18,fy)],fill=HUDG,width=2)
    d.line([(fx+8,fy),(fx+18,fy)],fill=HUDG,width=2); d.line([(fx,fy-8),(fx,fy-16)],fill=HUDG,width=2)
    # target box -> lock
    if p<0.6: tx=int(560-240*p/0.6); ty=cy-70+int(30*math.sin(p*6))
    else: tx,ty=cx,cy-70
    bs=34; col=OKC if p>0.6 else HUDG
    for sx,sy in((-1,-1),(1,-1),(-1,1),(1,1)):
        d.line([(tx+sx*bs,ty+sy*bs),(tx+sx*bs-sx*12,ty+sy*bs)],fill=col,width=2)
        d.line([(tx+sx*bs,ty+sy*bs),(tx+sx*bs,ty+sy*bs-sy*12)],fill=col,width=2)
    if p>0.62: ctext(d,tx,ty-60,"LOCK",fb,OKC)
    ctext(d,W//2,H-40,"G 1.0    M 0.82    HDG "+f"{hd:03d}",fnt(MONO,15),HUDG)

def p_nv(img,p):
    cx,cy=W//2,H//2; Rr=210
    yy,xx=np.ogrid[:H,:W]; mask=(xx-cx)**2+(yy-cy)**2<=Rr*Rr
    noise=np.random.randint(0,60,(H,W)).astype(np.uint8)
    base=np.zeros((H,W,3),np.uint8)
    glow=(60+noise).clip(0,255)
    base[...,1]=np.where(mask,glow,0); base[...,0]=np.where(mask,glow//5,0); base[...,2]=np.where(mask,glow//3,0)
    img.paste(Image.fromarray(base),(0,0))
    d=ImageDraw.Draw(img)
    d.ellipse([cx-Rr,cy-Rr,cx+Rr,cy+Rr],outline=(10,60,20),width=40)
    d.ellipse([cx-Rr,cy-Rr,cx+Rr,cy+Rr],outline=NVG,width=2)
    d.line([(cx-40,cy),(cx+40,cy)],fill=(180,255,200),width=1); d.line([(cx,cy-40),(cx,cy+40)],fill=(180,255,200),width=1)
    for a in range(0,360,45):
        aa=math.radians(a); d.line([(cx+(Rr-26)*math.cos(aa),cy+(Rr-26)*math.sin(aa)),(cx+(Rr-14)*math.cos(aa),cy+(Rr-14)*math.sin(aa))],fill=NVG,width=2)
    fm=fnt(MONOB,22); d.text((cx-Rr+30,cy-Rr+30),"NV / IR",font=fm,fill=NVG); d.text((cx-Rr+30,cy+Rr-54),f"GAIN {int(40+30*math.sin(p*6))}",font=fnt(MONO,16),fill=NVG)

def p_scope(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2; gg=(14,80,40)
    for gx in range(cx-250,cx+251,50): d.line([(gx,cy-160),(gx,cy+160)],fill=gg,width=1)
    for gy in range(cy-150,cy+151,50): d.line([(cx-250,gy),(cx+250,gy)],fill=gg,width=1)
    d.line([(cx-250,cy),(cx+250,cy)],fill=(20,110,55),width=1); d.line([(cx,cy-160),(cx,cy+160)],fill=(20,110,55),width=1)
    pts=[]
    ph=p*math.tau
    for i in range(400):
        t=i/400*math.tau
        x=cx+230*math.sin(3*t+ph); y=cy+150*math.sin(2*t)
        pts.append((x,y))
    d.line(pts,fill=(120,255,160),width=2)
    ctext(d,W//2,36,"SCOPE  CH1  2.00V/div",fnt(MONO,18),(120,255,160))

BLP=[(random.randint(90,W-90),random.randint(80,H-90)) for _ in range(7)]
def p_radar(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2+6; R=200
    for r in range(50,R+1,50): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(18,110,75),width=1)
    d.line([(cx-R,cy),(cx+R,cy)],fill=(18,110,75)); d.line([(cx,cy-R),(cx,cy+R)],fill=(18,110,75))
    ang=p*6.2
    for k in range(44):
        a=ang-k*0.03; al=max(0,1-k/44); d.line([(cx,cy),(cx+R*math.cos(a),cy+R*math.sin(a))],fill=(int(30+150*al),int(120+120*al),int(80+120*al)))
    for i in range(int(p*len(BLP))):
        bx,by=BLP[i]; mx,my=(cx+bx)//2,(cy+by)//2-60
        pts=[((1-t)**2*cx+2*(1-t)*t*mx+t*t*bx,(1-t)**2*cy+2*(1-t)*t*my+t*t*by) for t in [j/16 for j in range(17)]]
        d.line(pts,fill=CY,width=2); d.ellipse([bx-5,by-5,bx+5,by+5],fill=(140,235,255))
    ctext(d,W//2,34,"LINK ESTABLISHED" if p>0.5 else "ESTABLISHING LINK",fnt(MONOB,26),CY)

def p_synth(img,p):
    d=ImageDraw.Draw(img); hz=250
    for i,c in enumerate([(30,8,45),(55,10,70),(90,16,95),(130,24,110)]):
        d.rectangle([0,i*hz//4,W,(i+1)*hz//4],fill=c)
    sx,sy,sr=W//2,hz-30,90
    for yy in range(sy-sr,sy+sr,2):
        import math as m
        dx=int(m.sqrt(max(0,sr*sr-(yy-sy)**2)))
        cutoff = (yy>sy-10) and (int((sy-yy)/6)%2==0)
        if not cutoff: d.line([(sx-dx,yy),(sx+dx,yy)],fill=(255,120,60) if yy>sy-sr+30 else (255,180,80))
    d.rectangle([0,hz,W,H],fill=(6,4,16))
    vp=(W//2,hz)
    for gx in range(-12,13):
        x=W//2+gx*70; d.line([vp,(x,H)],fill=(190,40,140),width=1)
    yy=hz; step=10
    while yy<H:
        d.line([(0,yy),(W,yy)],fill=(70,220,235),width=1); step*=1.32; yy+=step
    ctext(d,W//2,40,"OUTRUN",fnt(MONOB,28),(255,120,200))

def p_finale(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2-16
    if p<0.45:
        n=int(p/0.45*18)
        for i in range(n):
            a=i*2.39996; r=20+i*11
            x,y=cx+r*math.cos(a),cy+r*math.sin(a)
            d.line([(cx,cy),(x,y)],fill=CY,width=1); d.ellipse([x-3,y-3,x+3,y+3],fill=(150,235,255))
        return
    q=(p-0.45)/0.55; r=int(150*min(1,q*1.5))
    def hx(rr): return [(cx+rr*math.cos(math.pi/6+i*math.pi/3),cy+rr*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)]
    if r>8:
        d.polygon(hx(r),outline=CY,width=4); d.polygon(hx(int(r*0.78)),outline=(40,120,150),width=2)
        d.polygon([(cx,cy-int(r*0.5)),(cx-int(r*0.45),cy+int(r*0.35)),(cx+int(r*0.45),cy+int(r*0.35))],outline=(235,250,255),width=3)
        for a in range(0,360,30):
            aa=math.radians(a); d.line([(cx+r*math.cos(aa),cy+r*math.sin(aa)),(cx+(r+18)*math.cos(aa),cy+(r+18)*math.sin(aa))],fill=CY,width=2)
    if q>0.5: ctext(d,W//2,cy+r+34,"SYSTEM ONLINE",fnt(MONOB,34),(225,250,255))


def p_brute2(img,p):
    d=ImageDraw.Draw(img); cs="ABCDEF0123456789@#$%&*!?-/<>"; DG=(22,85,52)
    ctext(d,W//2,28,"BRUTE FORCE  //  CRACKING",fnt(MONOB,24),G)
    ctext(d,W//2,58,f"ATTEMPTS  {int(p*9999999*1.2):010d}",fnt(MONO,18),(120,210,150))
    tgt="7H3-K3Y-1S-0WN3D-1138"; nl=int(p*len(tgt)*1.25)
    for r in range(6):
        ctext(d,W//2,94+r*24," ".join(random.choice(cs) for _ in range(len(tgt))),fnt(MONO,14),DG)
    big=fnt(MONOB,26); x0=W//2-len(tgt)*20//2; y=262
    for i,ch in enumerate(tgt):
        if i<nl: col=(255,255,255) if (i==nl-1 and p<0.95) else OKC; c2=ch
        else: col=(70,180,110); c2=random.choice(cs)
        d.text((x0+i*20,y),c2,font=big,fill=col)
    bw=460; bx=W//2-bw//2; by=324
    d.rectangle([bx,by,bx+bw,by+14],outline=DG,width=1); d.rectangle([bx+2,by+2,bx+2+int((bw-4)*min(1,p*1.2)),by+12],fill=G)
    if p>0.85:
        lx,ly=W//2-130,374; d.rounded_rectangle([lx-16,ly,lx+16,ly+26],radius=4,fill=OKC); d.arc([lx-11,ly-24,lx+11,ly-2],200,350,fill=OKC,width=4)
        d.text((lx+34,ly+1),"ACCESS GRANTED",font=fnt(MONOB,24),fill=OKC)

def p_decrypt2(img,p):
    d=ImageDraw.Draw(img); cs="ABCDEF0123456789@#$%&*/<>"
    ctext(d,W//2,26,"DECRYPTING  0x1138",fnt(MONOB,24),AM)
    msg=["INTERCEPT ...... CAPTURED","KEY EXCHANGE ... VERIFIED","CIPHER ......... AES-256 BROKEN","PAYLOAD ........ EXTRACTED","ARCHIVE ........ OPEN"]
    rows=8; nres=int(p*rows*1.25)
    for r in range(rows):
        y=72+r*30
        if r<len(msg) and r<nres: d.text((64,y),"> "+msg[r],font=fnt(MONO,17),fill=OKC)
        elif r<len(msg): d.text((64,y),"> "+"".join(random.choice(cs) for _ in range(24)),font=fnt(MONO,17),fill=(135,98,20))
        else: d.text((64,y),"  "+"".join(random.choice(cs) for _ in range(28)),font=fnt(MONO,15),fill=(92,68,16))
    cx,cy=W-128,H//2
    for rad,spd,n in [(78,1,20),(52,-1.6,14)]:
        for i in range(n):
            a=math.radians(i/n*360)+p*spd*math.tau
            d.text((cx+rad*math.cos(a)-5,cy+rad*math.sin(a)-8),random.choice(cs),font=fnt(MONO,13),fill=OKC if p>0.85 else AM)
        d.ellipse([cx-rad-10,cy-rad-10,cx+rad+10,cy+rad+10],outline=(120,90,20),width=1)
    d.ellipse([cx-14,cy-14,cx+14,cy+14],fill=OKC if p>0.85 else (120,90,20))
    bx,by=64,H-54; d.rectangle([bx,by,bx+380,by+14],outline=(120,90,20),width=1); d.rectangle([bx+2,by+2,bx+2+int(376*min(1,p*1.2)),by+12],fill=AM)
    if p>0.86: ctext(d,W//2,H-96,"DECRYPTED",fnt(MONOB,26),OKC)

def p_globe2(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2+6; R=148; DC=(28,100,130)
    for lat in range(-60,61,20):
        ry=int(R*math.cos(math.radians(lat))); yy=cy-int(R*math.sin(math.radians(lat)))
        if ry>2: d.ellipse([cx-ry,yy-max(4,int(ry*0.16)),cx+ry,yy+max(4,int(ry*0.16))],outline=DC,width=1)
    for k in range(9):
        ph=p*math.tau+k*math.pi/9; w=abs(math.cos(ph))*R
        if w>2: d.ellipse([cx-int(w),cy-R,cx+int(w),cy+R],outline=CY if math.sin(ph)>0 else DC,width=1)
    d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=CY,width=2)
    for rx,ry2,spd,ph0 in [(R+44,58,1.4,0),(R+74,112,-1.0,2.0)]:
        d.ellipse([cx-rx,cy-ry2,cx+rx,cy+ry2],outline=(110,110,190),width=1)
        a=p*math.tau*spd+ph0; sx=cx+rx*math.cos(a); sy=cy+ry2*math.sin(a); d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=(185,230,255))
    bx,by=40,H-58
    for i in range(6):
        h=8+i*7; d.rectangle([bx+i*16,by+30-h,bx+i*16+10,by+30],fill=CY if i<int(p*7) else (30,60,75))
    d.text((40,by-6),"SIGNAL",font=fnt(MONO,14),fill=CY)
    ctext(d,W//2,32,"UPLINK ACQUIRED" if p>0.55 else "ACQUIRING UPLINK",fnt(MONOB,24),CY)

def p_swarm2(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2-6; random.seed(99); m=min(1,p*1.25); m2=min(1,max(0,(p-0.05))*1.25)
    for i in range(150):
        a=i/150*math.tau
        if i%3==0: tx,ty=cx+106*math.cos(a),cy+106*math.sin(a)
        else: ang=math.radians(90+(i%3-1)*120); tx,ty=cx+86*math.cos(ang),cy+86*math.sin(ang)
        sx=cx+math.cos(a*7)*(340*(1-m)); sy=cy+math.sin(a*7)*(270*(1-m))
        x=sx+(tx-sx)*m; y=sy+(ty-sy)*m; px=sx+(tx-sx)*m2; py=sy+(ty-sy)*m2
        d.line([(px,py),(x,y)],fill=(50,120,160),width=1); d.ellipse([x-2,y-2,x+2,y+2],fill=CY)
    random.seed()
    if p>0.64:
        q=(p-0.64)/0.36
        d.polygon([(cx,cy-86),(cx-74,cy+44),(cx+74,cy+44)],outline=(222,250,255),width=2)
        d.ellipse([cx-106,cy-106,cx+106,cy+106],outline=CY,width=2)
        pr=int(106+46*math.sin(min(1,q)*math.pi)); d.ellipse([cx-pr,cy-pr,cx+pr,cy+pr],outline=(int(120*(1-min(1,q))),int(220*(1-min(1,q))),int(255*(1-min(1,q)))),width=2)
        ctext(d,W//2,cy+148,"SYSTEM ONLINE",fnt(MONOB,30),(225,250,255))

B=[0,72,144,216,296]
PH=[p_brute2,p_decrypt2,p_globe2,p_swarm2]
prev=-1
for fi in range(B[-1]):
    ph=max(i for i in range(len(B)-1) if fi>=B[i]); lp=(fi-B[ph])/(B[ph+1]-B[ph]); fn=PH[ph]
    img=Image.new("RGB",(W,H),(3,5,6)); fn(img,lp); img=finish(img,0.5)
    if ph!=prev and ph>0:
        if fn is p_swarm2: img=Image.blend(img,Image.new("RGB",(W,H),(255,255,255)),0.5)
        else: img=glitch(img,9)
    prev=ph; img.save(f"frames7/f{fi:04d}.png")
print("frames",B[-1])
