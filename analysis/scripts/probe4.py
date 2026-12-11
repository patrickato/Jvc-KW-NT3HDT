import sys,struct
d=open(sys.argv[1],'rb').read(); n=len(d)
u32=lambda o: struct.unpack_from('<I',d,o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c
mp=lambda v: v-PF+BASE
nummods=u32(P+16); numfiles=u32(P+0x30); toc=P+0x54
def s(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace') if 0<=o<n else "?"
mods=[]
for i in range(nummods):
    e=toc+i*0x20
    mods.append((s(u32(e+16)),u32(e+12)))
fbase=toc+nummods*0x20
files=[]
for i in range(numfiles):
    e=fbase+i*0x1c
    files.append((s(u32(e+16)),u32(e+12),u32(e+16-4)))  # name, realsize, compsize approx
print(f"=== {nummods} MODULES ===")
import re
upd=re.compile(r'(upd|load|boot|flash|sys|msc|setup|install|main|mfu|recov|dnld|download|prog)',re.I)
for nm,sz in mods:
    tag=" <<<" if upd.search(nm) else ""
    print(f"  {nm:30s} {sz}{tag}")
print(f"\n=== {numfiles} FILES (non-module) — non-image only ===")
for nm,rs,cs in files:
    if re.search(r'\.(png|bmp|jpg|gif)$',nm,re.I): continue
    print(f"  {nm:34s} real={rs}")
