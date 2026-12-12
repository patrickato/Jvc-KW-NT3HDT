from PIL import Image,ImageDraw,ImageFont,ImageFilter
import random
W,H=800,480; F="/usr/share/fonts/truetype/dejavu/"
def ft(nm,s): return ImageFont.truetype(F+nm,s)
MONO="DejaVuSansMono.ttf"; MONOB="DejaVuSansMono-Bold.ttf"
def glow(base,lay,b=6):
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(b))); base.alpha_composite(lay)

# A2 amber terminal
def amber():
    im=Image.new("RGBA",(W,H),(12,7,2,255)); d=ImageDraw.Draw(im)
    for y in range(0,H,3): d.line([(0,y),(W,y)],fill=(0,0,0,45))
    A=(255,176,0); A2=(255,210,90); dim=(170,110,10)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    fm=ft(MONO,20); fb=ft(MONOB,26)
    dl.text((44,38),"tinker-shop // KW-NT3HDT",font=fb,fill=A2)
    rows=[("PASS","SH7723 SH-4A  400MHz"),("PASS","WinCE 5.0  unsigned"),
          ("PASS","firmware  checksum 245"),("WARN","gps clock  rollover 2019"),
          ("DONE","owned by LameSuburbanDad")]
    y=120
    for tag,msg in rows:
        x=44; 
        for seg,c in [("< ",A),(tag,A2),(" >  ",A),(msg,A)]:
            dl.text((x,y),seg,font=fm,fill=c); x+=dl.textlength(seg,font=fm)
        y+=36
    dl.text((44,y+14),"I make stuff.",font=fm,fill=dim)
    glow(im,lay,5); im.convert("RGB").save("A2_amber_terminal.png")

# A3 matrix rain + prompt
def matrix():
    im=Image.new("RGBA",(W,H),(4,8,5,255)); d=ImageDraw.Draw(im)
    fc=ft(MONO,16); hexc="0123456789ABCDEF"
    for cx in range(0,W,16):
        n=random.randint(6,24); sy=random.randint(-200,100)
        for i in range(n):
            y=sy+i*18
            if 0<=y<H:
                b=int(60+160*(i/n)); d.text((cx,y),random.choice(hexc),font=fc,fill=(0,b,int(b*0.5),255))
    panel=Image.new("RGBA",(W,H),(0,0,0,0)); pd=ImageDraw.Draw(panel)
    pd.rectangle([120,170,680,310],fill=(3,10,6,230),outline=(60,230,130,255),width=2)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    g=(120,255,160)
    big=ft(MONOB,40); sub=ft(MONO,20)
    t="I MAKE STUFF"; dl.text((400-dl.textlength(t,font=big)/2,198),t,font=big,fill=g)
    s="root@tinker-shop:~#  ./own_the_radio.sh"; dl.text((400-dl.textlength(s,font=sub)/2,262),s,font=sub,fill=(90,220,140))
    im.alpha_composite(panel); glow(im,lay,4); im.convert("RGB").save("A3_matrix_prompt.png")

# A4 minimal shell prompt
def minimal():
    im=Image.new("RGBA",(W,H),(8,10,9,255)); d=ImageDraw.Draw(im)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    g=(110,245,150); c=(90,170,120)
    p=ft(MONOB,30); sub=ft(MONO,20)
    y=200; x=70
    for seg,col in [("lamesuburbandad",g),("@",c),("tinker-shop",(120,200,255)),(":~$ ",g)]:
        dl.text((x,y),seg,font=p,fill=col); x+=dl.textlength(seg,font=p)
    dl.text((x,y),"i make stuff",font=p,fill=(230,235,240)); x+=dl.textlength("i make stuff",font=p)
    d.rectangle([x+6,y,x+22,y+32],fill=g)
    dl.text((70,y+56),"# SH7723 · WinCE 5.0 · no signatures · owned",font=sub,fill=c)
    glow(im,lay,5); im.convert("RGB").save("A4_minimal_prompt.png")

# A5 BIOS/POST
def bios():
    im=Image.new("RGBA",(W,H),(6,9,14,255)); d=ImageDraw.Draw(im)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    cy=(120,210,255); wh=(224,232,240); gy=(120,135,150); gr=(120,240,150)
    fb=ft(MONOB,24); fm=ft(MONO,19)
    dl.text((44,36),"LameSuburbanDad BIOS  v1.0",font=fb,fill=wh)
    dl.text((44,66),"(c) the tinker shop — I make stuff",font=fm,fill=gy)
    d.line([(44,98),(756,98)],fill=(40,60,80,255),width=1)
    rows=[("CPU","Renesas SH7723  SH-4A  @ 400 MHz"),
          ("Memory","131072 KB  OK"),
          ("OS","Windows CE 5.0 Automotive"),
          ("Display","800 x 480  touch"),
          ("Tuner","HD Radio DSP  detected"),
          ("GPS","Street Director / NAVTEQ  detected"),
          ("Security","firmware signature .......... NONE")]
    y=120
    for k,v in rows:
        dl.text((60,y),k,font=fm,fill=cy); dl.text((230,y),v,font=fm,fill=wh); y+=32
    dl.text((60,y+10),"Starting WinCE",font=fm,fill=gr)
    dl.text((60+ dl.textlength("Starting WinCE",font=fm),y+10)," .....",font=fm,fill=gy)
    glow(im,lay,4); im.convert("RGB").save("A5_bios_post.png")

amber(); matrix(); minimal(); bios()
print("done")
