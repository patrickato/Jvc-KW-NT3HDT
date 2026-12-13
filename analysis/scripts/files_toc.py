import sys, struct
d = open(sys.argv[1], 'rb').read(); n = len(d)
u32 = lambda o: struct.unpack_from('<I', d, o)[0]
u16 = lambda o: struct.unpack_from('<H', d, o)[0]
PF = 0x881a0000; BASE = 0x200; P = 0x2a5a84c
mp = lambda v: v - PF + BASE
def nm(ptr):
    o = mp(ptr); e = d.find(b'\x00', o); return d[o:e].decode('latin1','replace')

# ROMHDR fields
fields = dict(dllfirst=u32(P+0), dlllast=u32(P+4), physfirst=u32(P+8), physlast=u32(P+0xc),
    nummods=u32(P+0x10), ramstart=u32(P+0x14), ramfree=u32(P+0x18), ramend=u32(P+0x1c),
    numfiles=u32(P+0x30), kflags=u32(P+0x34), cputype=u16(P+0x44))
print("ROMHDR:", {k:(hex(v) if v>0x1000 else v) for k,v in fields.items()})
nummods = fields['nummods']; numfiles = fields['numfiles']
toc = P + 0x54
modsTOC = toc
filesTOC = toc + nummods*0x20
print(f"modsTOC@{hex(modsTOC)} filesTOC@{hex(filesTOC)} (file offsets)")

# module names - grep usb/ehci/ohci/usbd/hid
print("\n== USB/host-related MODULES ==")
for i in range(nummods):
    e = modsTOC + i*0x20
    name = nm(u32(e+0x10))
    if any(k in name.lower() for k in ['usb','ehci','ohci','uhci','hid','hcd','host']):
        print(f"  {name}  size={u32(e+0x0c)}")

# FILES TOC: FILESentry = real(4) comp(4) nameptr(4) loadoff(4)
print(f"\n== FILES ({numfiles}) ==")
files=[]
for i in range(numfiles):
    e = filesTOC + i*0x10
    real=u32(e+0); comp=u32(e+4); nameptr=u32(e+8); loadoff=u32(e+0xc)
    name = nm(nameptr)
    fo = mp(loadoff) if loadoff>=PF else loadoff
    comp_flag = comp!=real
    files.append((name,real,comp,fo,comp_flag))
# print hives/configs/ini first, then all
def show(f):
    name,real,comp,fo,cf=f
    print(f"  {name:28} real={real:8} comp={comp:8} {'COMPRESSED' if cf else 'raw':11} data@{hex(fo)}")
print("-- hives / ini / cfg --")
for f in files:
    if any(k in f[0].lower() for k in ['.hv','.ini','.cfg','config','reg']):
        show(f)
print("-- all files --")
for f in sorted(files, key=lambda x:x[3]):
    show(f)

# slack: file-data extents in region0, find end of last file region & gaps
ext=[(fo,fo+(comp if comp else real)) for (nmf,real,comp,fo,cf) in files if 0<=fo<n]
ext.sort()
print("\n== file-data extent ==")
print("first@",hex(ext[0][0]),"last-end@",hex(ext[-1][1]))
# region boundaries (ECEC)
import re
ecec=[m.start() for m in re.finditer(b'ECEC', d)]
print("ECEC regions:",[hex(x) for x in ecec])
