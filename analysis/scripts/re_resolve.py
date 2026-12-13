import sys, struct, re
sys.path.insert(0, '/home/claude/tools/wince-extractor')
from wincedecompr.wincedecompr import CEDecompressROM
d = open(sys.argv[1], 'rb').read()
u32=lambda o: struct.unpack_from('<I',d,o)[0]; u16=lambda o: struct.unpack_from('<H',d,o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c; mp=lambda v: v-PF+BASE
nummods=u32(P+0x10); toc=P+0x54
def nm(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
# module table
mods=[]
for i in range(nummods):
    e=toc+i*0x20; name=nm(u32(e+0x10)); e32=u32(e+0x14); o32=u32(e+0x18)
    ee=mp(e32); vbase=u32(ee+8); vsize=u32(ee+0x14)   # e32_vbase (correct for in-module, e.g. USBDISK). coredll/kernel cross-module: WIP.
    mods.append(dict(name=name,vbase=vbase,vsize=vsize,e32=e32,o32=o32))
def modof(va):
    for m in mods:
        if m['vbase']<=va<m['vbase']+m['vsize']: return m
    return None
def secs_of(m):
    e=mp(m['e32']); cnt=u16(e); o=mp(m['o32']); S=[]
    for j in range(cnt):
        b=o+j*0x18; vs=u32(b); rva=u32(b+4); ps=u32(b+8); dp=u32(b+12); fl=u32(b+20)
        fo=mp(dp) if dp>=PF else dp
        comp = ps<vs and (fl&0x2000)
        if comp:
            try:
                out=bytearray(vs+4096); n=CEDecompressROM(memoryview(d)[fo:fo+ps],ps,out,vs,0,1,4096); data=bytes(out[:vs])
            except Exception: data=b'\x00'*vs
        else:
            data=d[fo:fo+ps]
            if len(data)<vs: data+=b'\x00'*(vs-len(data))
        S.append((rva,vs,data))
    return S
def read(S,rva,n):
    for (sr,vs,data) in S:
        if sr<=rva<sr+vs: off=rva-sr; return data[off:off+n]
    return b''
def rd32(S,rva): b=read(S,rva,4); return struct.unpack('<I',b)[0] if len(b)==4 else 0
def rd16(S,rva): b=read(S,rva,2); return struct.unpack('<H',b)[0] if len(b)==2 else 0
def cstr(S,rva):
    b=read(S,rva,200); e=b.find(b'\x00'); return b[:e].decode('latin1','replace') if e>0 else ''
def ident(s): return bool(s) and bool(re.match(r'^[A-Za-z_][A-Za-z0-9_@?]{1,}$', s))
def exports(m):
    S=secs_of(m); eb=None
    for (sr,vs,data) in S:
        for off in range(0,max(0,vs-40),4):
            rva=sr+off; nnames=rd32(S,rva+0x18); aon=rd32(S,rva+0x20)
            if not (0<nnames<5000) or aon==0: continue
            if ident(cstr(S,rd32(S,aon))) and ident(cstr(S,rd32(S,aon+(nnames-1)*4))):
                eb=rva; break
        if eb is not None: break
    out={}
    if eb is not None:
        nnames=rd32(S,eb+0x18); aof=rd32(S,eb+0x1c); aon=rd32(S,eb+0x20); aoo=rd32(S,eb+0x24)
        for i in range(nnames):
            npr=rd32(S,aon+i*4); ordi=rd16(S,aoo+i*2); frva=rd32(S,aof+ordi*4)
            out[m['vbase']+frva]=cstr(S,npr)
    return out
_cache={}
def resolve(va):
    m=modof(va)
    if not m: return f"{hex(va)} <no module>"
    if m['name'] not in _cache: _cache[m['name']]=exports(m)
    ex=_cache[m['name']]
    best=None
    for fva,nmf in ex.items():
        if fva<=va and (best is None or fva>best[0]): best=(fva,nmf)
    off = va-best[0] if best else va-m['vbase']
    sym = best[1] if best else "?"
    return f"{hex(va)} = {m['name']}!{sym}+{hex(off)}"
def readva(va):
    m=modof(va)
    if not m: return None
    S=secs_of(m); return rd32(S, va-m['vbase'])
for a in sys.argv[2:]:
    if a.startswith('@'):
        va=int(a[1:],16); tgt=readva(va)
        print(f"@{hex(va)} -> deref 0x{tgt:08x} -> " + (resolve(tgt) if tgt else "?"))
    else:
        print(resolve(int(a,16)))
