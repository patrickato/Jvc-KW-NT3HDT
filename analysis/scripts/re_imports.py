import sys, struct
sys.path.insert(0, '/home/claude/tools/wince-extractor')
from wincedecompr.wincedecompr import CEDecompressROM
d = open(sys.argv[1], 'rb').read()
u32 = lambda o: struct.unpack_from('<I', d, o)[0]
u16 = lambda o: struct.unpack_from('<H', d, o)[0]
PF = 0x881a0000; BASE = 0x200; P = 0x2a5a84c; mp = lambda v: v - PF + BASE
nummods = u32(P+0x10); toc = P + 0x54
def nm(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
def find(modname):
    for i in range(nummods):
        e=toc+i*0x20
        if nm(u32(e+0x10)).lower()==modname.lower():
            return dict(e32=u32(e+0x14), o32=u32(e+0x18), size=u32(e+0x0c))
    return None
def sections(t):
    e=mp(t['e32']); cnt=u16(e); o=mp(t['o32']); secs=[]
    for j in range(cnt):
        b=o+j*0x18; vs=u32(b); rva=u32(b+4); ps=u32(b+8); dp=u32(b+12); fl=u32(b+20)
        fo=mp(dp) if dp>=PF else dp
        secs.append((rva,vs,ps,fo,fl))
    return secs
def secbytes(rva,vs,ps,fo,fl):
    if ps>=vs:
        return d[fo:fo+vs]
    try:
        buf=memoryview(d)[fo:fo+ps]; out=bytearray(vs+4096)
        n=CEDecompressROM(buf,ps,out,vs,0,1,4096)
        if isinstance(n,int) and n>0: return bytes(out[:n])
    except Exception:
        pass
    return d[fo:fo+ps]

mod = sys.argv[2]
t = find(mod)
e = mp(t['e32'])
vbase   = u32(e+8)
# e32 data-directory entries, {rva,size} 8 bytes each, start at e32+0x24:
exp_rva, exp_sz = u32(e+0x24), u32(e+0x28)
imp_rva, imp_sz = u32(e+0x2c), u32(e+0x30)
print(f"{mod}: vbase={hex(vbase)} vsize={hex(u32(e+0x14))}")
print(f"  EXP dir rva={hex(exp_rva)} size={hex(exp_sz)}")
print(f"  IMP dir rva={hex(imp_rva)} size={hex(imp_sz)}")

# build an rva-addressable image from (decompressed) sections
secs = sections(t)
hi = max(rva+vs for (rva,vs,ps,fo,fl) in secs)
img = bytearray(hi)
for (rva,vs,ps,fo,fl) in secs:
    sb = secbytes(rva,vs,ps,fo,fl)
    img[rva:rva+min(len(sb),vs)] = sb[:vs]
    print(f"  sec rva={hex(rva)} vs={hex(vs)} ps={hex(ps)} fl={hex(fl)} -> {len(sb)}B")
def r32(rva): return struct.unpack_from('<I', img, rva)[0] if rva+4<=len(img) else 0
def rstr(rva):
    if rva>=len(img): return f"<oob {hex(rva)}>"
    end=img.find(b'\x00',rva); return img[rva:end].decode('latin1','replace')

print("\n=== IMPORTS ===")
off = imp_rva
while off+20 <= imp_rva+imp_sz+20:
    oft = r32(off); ts=r32(off+4); fwd=r32(off+8); name=r32(off+0xc); ft=r32(off+0x10)
    if name==0 and oft==0 and ft==0: break
    dll = rstr(name)
    print(f"\n  from {dll}  (OFT rva={hex(oft)} IAT/FT rva={hex(ft)})")
    walk = oft if oft else ft
    i=0
    while True:
        slot = r32(walk + i*4)
        if slot==0: break
        iat_va = vbase + ft + i*4
        if slot & 0x80000000:
            print(f"      [IAT {hex(iat_va)}] ordinal {slot & 0xffff}")
        else:
            hint = u16(0) if slot+2>len(img) else struct.unpack_from('<H',img,slot)[0]
            fn = rstr(slot+2)
            print(f"      [IAT {hex(iat_va)}] {fn}  (hint {hint})")
        i+=1
        if i>200: break
    off += 20
