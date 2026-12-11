from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=800,480
F="/usr/share/fonts/truetype/dejavu/"
def font(name,sz): return ImageFont.truetype(F+name,sz)
MONO="DejaVuSansMono.ttf"; MONOB="DejaVuSansMono-Bold.ttf"
SANS="DejaVuSans.ttf"; SANSB="DejaVuSans-Bold.ttf"
def glow(base, layer, blur=8):
    g=layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(g); base.alpha_composite(layer)

# ---------- A) Terminal boot ----------
def terminal():
    im=Image.new("RGBA",(W,H),(7,10,8,255)); d=ImageDraw.Draw(im)
    # faint scanlines
    for y in range(0,H,3): d.line([(0,y),(W,y)],fill=(0,0,0,40))
    g=(90,240,140); gd=(60,170,100); ok=(150,255,180)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    fb=font(MONOB,26); fm=font(MONO,20)
    dl.text((44,40),"LameSuburbanDad OS",font=fb,fill=ok)
    dl.text((360,48),"v1.0  // I make stuff",font=fm,fill=gd)
    lines=[("[  ok  ] ","mounting  /dev/tinker-shop"),
           ("[  ok  ] ","loading   red-team modules"),
           ("[  ok  ] ","unlocking SH7723 / WinCE 5.0"),
           ("[  ok  ] ","gps week rollover ...... owned"),
           ("[  ok  ] ","checksum  245  verified")]
    y=120
    for a,b in lines:
        dl.text((44,y),a,font=fm,fill=ok); dl.text((44+9*8,y),b,font=fm,fill=g); y+=36
    dl.text((44,y+14),"booting",font=fm,fill=gd)
    dl.text((44+8*8,y+14),"> ",font=fb,fill=ok)
    d.rectangle([44+8*8+26,y+14,44+8*8+26+16,y+14+26],fill=ok)  # cursor block
    glow(im,lay,6)
    im.convert("RGB").save("A_terminal_boot.png")

# ---------- B) Dark wordmark ----------
def wordmark():
    im=Image.new("RGBA",(W,H),(10,12,16,255)); d=ImageDraw.Draw(im)
    # subtle dot grid
    for x in range(0,W,26):
        for y in range(0,H,26): d.point((x,y),fill=(40,52,66,255))
    # faint circuit traces
    for (x0,y0,x1,y1) in [(0,96,220,96),(220,96,260,136),(540,360,800,360),(540,360,500,320)]:
        d.line([(x0,y0),(x1,y1)],fill=(28,70,86,255),width=2)
    cyan=(34,211,238); white=(238,244,248); gray=(120,134,150)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    big=font(SANSB,92); sub=font(SANS,30); tag=font(MONO,22)
    tw=dl.textlength("I MAKE STUFF",font=big)
    dl.text(((W-tw)/2,150),"I MAKE STUFF",font=big,fill=white)
    # neon accent underline
    dl.rectangle([(W-tw)/2,266,(W-tw)/2+tw,272],fill=cyan)
    sw=dl.textlength("LameSuburbanDad",font=sub)
    dl.text(((W-sw)/2,288),"LameSuburbanDad",font=sub,fill=cyan)
    tg="// SH7723 · WinCE 5.0 · owned"
    tgw=dl.textlength(tg,font=tag); dl.text(((W-tgw)/2,350),tg,font=tag,fill=gray)
    glow(im,lay,5)
    im.convert("RGB").save("B_makestuff_wordmark.png")

# ---------- C) Hex badge ----------
import math
def hexagon(cx,cy,r,rot=math.pi/6):
    return [(cx+r*math.cos(rot+i*math.pi/3),cy+r*math.sin(rot+i*math.pi/3)) for i in range(6)]
def badge():
    im=Image.new("RGBA",(W,H),(9,11,14,255)); d=ImageDraw.Draw(im)
    for x in range(0,W,30):
        for y in range(0,H,30): d.point((x,y),fill=(34,42,54,255))
    amber=(251,191,36); white=(240,244,248); gray=(130,140,152)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); dl=ImageDraw.Draw(lay)
    cx,cy=400,196
    dl.polygon(hexagon(cx,cy,118),outline=amber,width=5)
    dl.polygon(hexagon(cx,cy,96),outline=(120,90,20,255),width=2)
    # circuit nodes off the hex
    for ang in (0,60,120,180,240,300):
        a=math.radians(ang); x=cx+118*math.cos(a); y=cy+118*math.sin(a)
        x2=cx+150*math.cos(a); y2=cy+150*math.sin(a)
        dl.line([(x,y),(x2,y2)],fill=amber,width=3); dl.ellipse([x2-5,y2-5,x2+5,y2+5],fill=amber)
    gl=font(SANSB,64); dl.text((cx-dl.textlength("IMS",font=gl)/2,cy-46),"IMS",font=gl,fill=white)
    big=font(SANSB,46); tw=dl.textlength("I MAKE STUFF",font=big)
    dl.text(((W-tw)/2,338),"I MAKE STUFF",font=big,fill=amber)
    tag=font(MONO,20); tg="LameSuburbanDad · the tinker shop"
    tgw=dl.textlength(tg,font=tag); dl.text(((W-tgw)/2,398),tg,font=tag,fill=gray)
    glow(im,lay,5)
    im.convert("RGB").save("C_hex_badge.png")

terminal(); wordmark(); badge()
print("made:", __import__("os").listdir("."))
