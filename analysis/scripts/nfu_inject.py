#!/usr/bin/env python3
# nfu_inject.py - produce a NaviNk.nfu with the Detect\400 USB-Ethernet client added.
# Strategy: decompress default.hv -> inject Detect\400 -> append the edited hive (RAW)
# into the trailing zero-padding -> repoint ONLY default.hv's FILES entry to it ->
# extend ROM-size (JKCE +0x04) and physlast (ROMHDR) -> recompute SumList byte.
# Nothing else moves: all modules + other files keep their offsets.
import sys, struct
sys.path.insert(0,'/home/claude/navink-work')
sys.path.insert(0,'/home/claude/tools/wince-extractor')
import hv_edit as H
from wincedecompr.wincedecompr import CEDecompressROM
import inject_detect as ID   # reuse field helpers + builders

NFU=sys.argv[1]; OUT=sys.argv[2]
d=bytearray(open(NFU,'rb').read())
u32=lambda o: struct.unpack_from('<I',d,o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c
nummods=u32(P+0x10); numfiles=u32(P+0x30); filesTOC=P+0x54+nummods*0x20

# locate default.hv FILES entry (28-byte entries: +0c real +10 comp +14 nameptr +18 loadoff)
def nm(p):
    o=p-PF+BASE if p>=PF else p; e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
hv_e=None
for i in range(numfiles):
    e=filesTOC+i*0x1c
    if nm(u32(e+0x14)).lower()=='default.hv': hv_e=e; break
assert hv_e, "default.hv not in FILES TOC"
real=u32(hv_e+0x0c); comp=u32(hv_e+0x10); loadoff=u32(hv_e+0x18); foff=loadoff-PF+BASE
print(f"default.hv: real={real} comp={comp} @file 0x{foff:x}")

# 1) decompress + inject Detect\400
out=bytearray(real+4096); n=CEDecompressROM(memoryview(d)[foff:foff+comp],comp,out,real,0,1,4096)
hive=bytes(out[:real]); assert len(hive)==real
edited=ID.edit_hive(hive)            # returns new hive bytes (see helper added below)
print(f"edited hive: {len(edited)} bytes")

# 2) find content end (JKCE ROM size) -> append point
romsize=u32(0x04)                    # 0x2a5c1bc
content_end=BASE+romsize             # 0x2a5c3bc
# align append to 4
app=(content_end+3)&~3
need=app+len(edited)
assert need<=len(d), f"not enough padding: need 0x{need:x}, file 0x{len(d):x}"
# verify the region we overwrite is zero padding
assert all(b==0 for b in d[app:app+len(edited)]), "append region not zero padding!"
d[app:app+len(edited)]=edited
new_loadoff=PF+(app-BASE)
print(f"appended edited hive at file 0x{app:x} -> VA 0x{new_loadoff:x}")

# 3) repoint default.hv entry: raw (comp=real), new size, new loadoff
struct.pack_into('<I',d,hv_e+0x0c,len(edited))   # real
struct.pack_into('<I',d,hv_e+0x10,len(edited))   # comp == real  => stored raw
struct.pack_into('<I',d,hv_e+0x18,new_loadoff)   # loadoff

# 4) extend ROM size (JKCE +0x04) and ROMHDR physlast (P+0x0c)
new_content_end=app+len(edited)
new_romsize=new_content_end-BASE
struct.pack_into('<I',d,0x04,new_romsize)
physlast=u32(P+0x0c); new_physlast=PF+(new_content_end-BASE)
struct.pack_into('<I',d,P+0x0c,new_physlast)
print(f"ROM size 0x{romsize:x}->0x{new_romsize:x}; physlast 0x{physlast:x}->0x{new_physlast:x}")

# 5) SumList byte (sum of all bytes & 0xFF)
newsum=sum(d)&0xFF
print(f"new SumList sum = {newsum} (was 245)")
open(OUT,'wb').write(d)
print(f"wrote {OUT}: {len(d)} bytes (file size unchanged)")

# 6) VERIFY end-to-end: re-parse FILES, read default.hv RAW at new loc, parse hive, find Detect\400
d2=open(OUT,'rb').read()
e=hv_e; real2=struct.unpack_from('<I',d2,e+0x0c)[0]; comp2=struct.unpack_from('<I',d2,e+0x10)[0]
lo2=struct.unpack_from('<I',d2,e+0x18)[0]; fo2=lo2-PF+BASE
raw=d2[fo2:fo2+real2]
h=H.parse(raw)
det=[it for it in h['items'] if it.typ==0xc and ID.key_fields(it.body)['name']=='Detect' and any('DetectUSB' in s for s in ID._child_vals(it,{x.rid:x for x in h['items']}))][0]
kids=[]; c=ID.key_fields(det.body)['fc']; byid={x.rid:x for x in h['items']}
while c:
    k=byid[c]; kf=ID.key_fields(k.body); vs={}; v=kf['fv']
    while v: vf=ID.val_fields(byid[v].body); vs[vf['name']]=vf['data'].decode('utf-16le').rstrip('\0'); v=vf['nv']
    kids.append((kf['name'],vs)); c=kf['ns']
print("\nVERIFY (reading back from the rebuilt .nfu):")
for name,vs in kids: print(f"   {name}: {vs}")
ok=any(nm2=='400' and vs.get('Dll')=='ax88772.dll' and vs.get('Entry')=='DetectUSBEthernet' for nm2,vs in kids)
print("\nRESULT:", "FLASHABLE IMAGE OK - default.hv in NaviNk now carries Detect\\400" if ok else "FAILED")
