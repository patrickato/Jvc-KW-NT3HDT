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


def p_reactor(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2; C=(90,215,255); O=(255,170,70)
    for ri,(rad,spd,col) in enumerate([(150,1.0,C),(112,-1.7,O),(74,2.5,C)]):
        segs=24
        for s in range(segs):
            if (s+ri)%2: continue
            a0=math.radians(s/segs*360)+p*spd*math.tau
            d.arc([cx-rad,cy-rad,cx+rad,cy+rad],math.degrees(a0),math.degrees(a0)+10,fill=col,width=5)
    cr=int(26+9*math.sin(p*12)+p*14); b=int(120+135*min(1,p*1.3))
    d.ellipse([cx-cr,cy-cr,cx+cr,cy+cr],fill=(b,b,255))
    hp=[(cx+182*math.cos(math.pi/6+i*math.pi/3),cy+182*math.sin(math.pi/6+i*math.pi/3)) for i in range(6)]
    d.polygon(hp,outline=(30,90,120),width=2)
    ctext(d,cx,40,"REACTOR CORE",fnt(MONOB,24),C); ctext(d,cx,H-54,f"OUTPUT {int(min(100,p*130)):3d}%",fnt(MONOB,22),O)

def p_brute(img,p):
    d=ImageDraw.Draw(img); fm=fnt(MONO,18); fb=fnt(MONOB,30); cs="ABCDEF0123456789@#$%&*-"
    ctext(d,W//2,34,"BRUTE FORCE",fb,G)
    tgt="7H3-K3Y-1S-0WN3D"; nlock=int(p*len(tgt)*1.25)
    for r in range(7):
        y=86+r*30; s=" ".join(random.choice(cs) for _ in range(len(tgt)))
        ctext(d,W//2,y,s,fm,(25,90,55))
    big=fnt(MONOB,24); x=W//2-170; y=H//2+66
    for i,ch in enumerate(tgt):
        col=OKC if i<nlock else (110,250,150)
        d.text((x,y),(ch if i<nlock else random.choice(cs)),font=big,fill=col); x+=22
    if p>0.85: ctext(d,W//2,H-58,"ACCESS GRANTED",fb,OKC)

def p_crt(img,p):
    d=ImageDraw.Draw(img)
    if p<0.5:
        q=p/0.5; n=(np.random.rand(H,W)*255*(1-q*0.6)).astype(np.uint8)
        img.paste(Image.fromarray(np.stack([n,n,n],2)),(0,0))
        if p>0.28: ctext(d,W//2,H//2-16,"NO SIGNAL",fnt(MONOB,28),(205,205,205))
        return
    q=(p-0.5)/0.5
    if q<0.3:
        hh=int(H*(1-q/0.3)); d.rectangle([0,H//2-hh//2,W,H//2+hh//2],fill=(10,12,10)); d.line([(0,H//2),(W,H//2)],fill=(240,255,240),width=3); return
    qq=(q-0.3)/0.7; bars=[(200,40,40),(220,160,40),(200,200,40),(40,180,60),(40,120,200),(120,60,180),(210,210,210)]
    for i,col in enumerate(bars):
        d.rectangle([i*W//7,H//2-120,(i+1)*W//7,H//2+40],fill=tuple(int(c*min(1,qq*1.6)) for c in col))
    ctext(d,W//2,H//2+66,"CH 03",fnt(MONOB,30),(240,255,240))

def p_thermal(img,p):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    f=np.zeros((H,W),np.float32)
    for bx,by,br,amp in [(W*0.4,H*0.56,120,1.0),(W*0.63,H*0.4,92,0.85),(W*0.5+40*math.sin(p*6),H*0.5,70,0.9)]:
        f+=amp*np.exp(-(((xx-bx)**2+(yy-by)**2)/(2*br*br)))
    f=np.clip(f,0,1.4)/1.4
    r=np.clip(f*2.0,0,1); g=np.clip(f*2.0-0.8,0,1); b=np.clip(f*3.0-2.2,0,1)
    img.paste(Image.fromarray((np.stack([r,g,b],2)*255).astype(np.uint8)),(0,0))
    d=ImageDraw.Draw(img)
    if p<0.7: tx,ty=int(W*0.3+W*0.33*p/0.7),int(H*0.5+40*math.sin(p*8))
    else: tx,ty=int(W*0.63),int(H*0.4)
    col=(255,255,255) if p>0.7 else (255,220,120)
    for k in range(3):
        a=math.radians(90+k*120); x=tx+34*math.cos(a); y=ty+34*math.sin(a)
        d.line([(tx,ty),(x,y)],fill=col,width=1); d.ellipse([x-4,y-4,x+4,y+4],outline=col,width=2)
    d.line([(tx-16,ty),(tx+16,ty)],fill=col,width=1); d.line([(tx,ty-16),(tx,ty+16)],fill=col,width=1)
    ctext(d,W//2,34,"THERMAL" if p<0.7 else "TARGET ACQUIRED",fnt(MONOB,24),(255,230,180))

def p_tree(img,p):
    d=ImageDraw.Draw(img); cx=W//2
    d.rectangle([cx-30,60,cx-26,320],fill=(40,40,40)); d.rectangle([cx+26,60,cx+30,320],fill=(40,40,40))
    d.ellipse([cx-10,70,cx+10,90],fill=(230,230,230)); d.ellipse([cx-10,96,cx+10,116],fill=(230,230,230))
    for i,yy in enumerate((150,196,242)):
        on = p>0.15 and i < int((p-0.15)/0.2)
        d.ellipse([cx-22,yy-22,cx+22,yy+22],fill=(255,170,0) if on else (60,40,0))
    go=p>0.80; d.ellipse([cx-24,290-24,cx+24,290+24],fill=(0,230,60) if go else (0,50,15))
    ctext(d,cx,H-46,"GO!" if go else "STAGE",fnt(MONOB,30),(0,230,60) if go else (255,170,0))

def p_sonar(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2-110,H//2
    for r in range(60,241,60): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(0,70,40),width=1)
    for k in range(4):
        rp=((p*2+k*0.25)%1); r=int(rp*230); al=int(220*(1-rp))
        if r>4: d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(0,al,int(al*0.6)),width=2)
    d.ellipse([cx-4,cy-4,cx+4,cy+4],fill=(120,255,180))
    if p>0.4:
        bx,by=cx+108,cy-66; br=5+int(3*math.sin(p*12)); d.ellipse([bx-br,by-br,bx+br,by+br],fill=(140,255,200))
    wf=(np.random.rand(H,120)*np.linspace(0.2,1,120)*120).astype(np.uint8)
    img.paste(Image.fromarray(np.stack([wf*0,wf,wf//2],2).astype(np.uint8)),(W-120,0))
    ctext(d,cx,34,"SONAR",fnt(MONOB,24),(0,230,150)); d.text((W-116,H-38),"CONTACT 045" if p>0.4 else "SCANNING",font=fnt(MONO,15),fill=(120,255,180))

def p_decrypt(img,p):
    d=ImageDraw.Draw(img); fm=fnt(MONO,18); fb=fnt(MONOB,26); cs="ABCDEF0123456789@#$%&*/<>"
    ctext(d,W//2,30,"DECRYPTING",fb,AM)
    msg=["> INTERCEPT 0x1138","> KEY EXCHANGE .. OK","> PAYLOAD UNLOCKED","> ARCHIVE OPEN"]; rows=9; nres=int(p*rows*1.2)
    for r in range(rows):
        y=74+r*32
        if r<len(msg) and r<nres: d.text((110,y),msg[r],font=fm,fill=OKC)
        else: d.text((110,y),"".join(random.choice(cs) for _ in range(26)),font=fm,fill=(120,90,20) if r<nres else (85,62,14))
    cx,cy=W-120,H//2
    for i in range(16):
        a=math.radians(i/16*360)+p*math.tau; d.text((cx+66*math.cos(a)-5,cy+66*math.sin(a)-8),random.choice(cs),font=fnt(MONO,14),fill=AM)
    d.ellipse([cx-48,cy-48,cx+48,cy+48],outline=AM,width=2)
    if p>0.85: ctext(d,W//2,H-42,"DECRYPTED",fb,OKC)

def p_globe(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2+8; R=150; C=(90,215,255)
    for lat in range(-60,61,30):
        ry=int(R*math.cos(math.radians(lat))); yy=cy-int(R*math.sin(math.radians(lat)))
        if ry>2: d.ellipse([cx-ry,yy-max(4,int(ry*0.17)),cx+ry,yy+max(4,int(ry*0.17))],outline=(30,110,140),width=1)
    for k in range(6):
        ph=p*math.tau+k*math.pi/6; w=abs(math.cos(ph))*R
        if w>2: d.ellipse([cx-int(w),cy-R,cx+int(w),cy+R],outline=C if math.sin(ph)>0 else (30,110,140),width=1)
    d.ellipse([cx-R,cy-R,cx+R,cy+R],outline=C,width=2)
    d.ellipse([cx-R-40,cy-70,cx+R+40,cy+70],outline=(120,120,200),width=1)
    sa=p*math.tau*1.5; sx=cx+(R+40)*math.cos(sa); sy=cy+70*math.sin(sa); d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=(185,230,255))
    ctext(d,W//2,34,"UPLINK ACQUIRED" if p>0.5 else "ACQUIRING UPLINK",fnt(MONOB,24),C)

def p_swarm(img,p):
    d=ImageDraw.Draw(img); cx,cy=W//2,H//2-6; C=(120,225,255); random.seed(99); m=min(1,p*1.2)
    for i in range(130):
        a=i/130*math.tau
        if i%3==0: tx,ty=cx+108*math.cos(a),cy+108*math.sin(a)
        else:
            ang=math.radians(90+(i%3-1)*120); tx,ty=cx+88*math.cos(ang),cy+88*math.sin(ang)
        sx=cx+math.cos(a*7)*(330*(1-m)); sy=cy+math.sin(a*7)*(260*(1-m))
        x=sx+(tx-sx)*m; y=sy+(ty-sy)*m; d.ellipse([x-2,y-2,x+2,y+2],fill=C)
    random.seed()
    if p>0.7:
        d.polygon([(cx,cy-88),(cx-76,cy+44),(cx+76,cy+44)],outline=(220,250,255),width=2)
        d.ellipse([cx-108,cy-108,cx+108,cy+108],outline=C,width=2); ctext(d,W//2,cy+148,"ONLINE",fnt(MONOB,30),(220,250,255))

B=[0,62,128,186,248,308,368,428,492,562]
PH=[p_reactor,p_brute,p_crt,p_thermal,p_tree,p_sonar,p_decrypt,p_globe,p_swarm]
prev=-1
for fi in range(B[-1]):
    ph=max(i for i in range(len(B)-1) if fi>=B[i]); lp=(fi-B[ph])/(B[ph+1]-B[ph]); fn=PH[ph]
    img=Image.new("RGB",(W,H),(3,5,6)); fn(img,lp); img=finish(img,0.5)
    if ph!=prev and ph>0:
        if fn in (p_crt,p_thermal,p_swarm): img=glitch(img,10)
        else: img=Image.blend(img,Image.new("RGB",(W,H),(255,255,255)),0.4)
    prev=ph; img.save(f"frames6/f{fi:04d}.png")
print("frames",B[-1])
