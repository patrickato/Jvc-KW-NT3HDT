import sys, struct, re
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
    if ps>=vs:  # raw
        return d[fo:fo+vs]
    # compressed -> decompress
    try:
        buf=memoryview(d)[fo:fo+ps]; out=bytearray(vs+4096)
        n=CEDecompressROM(buf,ps,out,vs,0,1,4096)
        if isinstance(n,int) and n>0: return bytes(out[:n])
    except Exception as ex:
        return b'\x00'  # fall through
    return d[fo:fo+ps]

for mod in sys.argv[2:]:
    t=find(mod)
    print("\n"+"#"*68+f"\n### {mod} (size {t['size']})\n"+"#"*68)
    blob=b''
    for s in sections(t):
        sb=secbytes(*s); blob+=sb
        print(f"  sec rva={hex(s[0])} vs={hex(s[1])} ps={hex(s[2])} -> recovered {len(sb)} bytes")
    # identifier-like ASCII strings
    ids=set(); other=set()
    for m in re.findall(rb'[ -~]{4,}', blob):
        sx=m.decode('latin1')
        for tok in re.findall(r'[A-Za-z_][A-Za-z0-9_@?]{3,}', sx):
            ids.add(tok)
        if '%' in sx or '\\' in sx or ':' in sx:
            other.add(sx[:90])
    print("\n  -- identifiers (functions/exports/APIs) --")
    for s in sorted(ids): print("    ",s)
    print("\n  -- paths / format / debug strings --")
    for s in sorted(other)[:60]: print("    ",s)
