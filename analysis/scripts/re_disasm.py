import sys, struct
sys.path.insert(0, '/home/claude/tools/wince-extractor')
from wincedecompr.wincedecompr import CEDecompressROM
import capstone
d = open(sys.argv[1], 'rb').read()
u32 = lambda o: struct.unpack_from('<I', d, o)[0]
u16 = lambda o: struct.unpack_from('<H', d, o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c; mp=lambda v: v-PF+BASE
nummods=u32(P+0x10); toc=P+0x54
def nm(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
def find(modname):
    for i in range(nummods):
        e=toc+i*0x20
        if nm(u32(e+0x10)).lower()==modname.lower():
            return dict(e32=u32(e+0x14), o32=u32(e+0x18))
def secs_of(t):
    e=mp(t['e32']); cnt=u16(e); o=mp(t['o32']); S=[]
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
            if len(data)<vs: data=data+b'\x00'*(vs-len(data))
        S.append((rva,vs,data))
    return S
def read(S,rva,n):
    for (srva,vs,data) in S:
        if srva<=rva<srva+vs:
            off=rva-srva; return data[off:off+n]
    return b''
def rd32(S,rva): b=read(S,rva,4); return struct.unpack('<I',b)[0] if len(b)==4 else 0
def rd16(S,rva): b=read(S,rva,2); return struct.unpack('<H',b)[0] if len(b)==2 else 0
def cstr(S,rva):
    b=read(S,rva,200); e=b.find(b'\x00'); return b[:e].decode('latin1','replace') if e>0 else ''

mod=sys.argv[2]
t=find(mod); S=secs_of(t)
print(f"=== {mod} sections (rva,vs): " + ", ".join(f"{hex(r)}:{hex(v)}" for r,v,_ in S))
# find export dir by scanning all section dwords; validate first+last name are identifiers
import re as _re
def ident(s): return bool(s) and bool(_re.match(r'^[A-Za-z_][A-Za-z0-9_]{2,}$', s))
expbase=None
for (srva,vs,data) in S:
    for off in range(0, max(0,vs-40), 4):
        rva=srva+off
        nnames=rd32(S,rva+0x18); aon=rd32(S,rva+0x20)
        if not (0<nnames<64) or aon==0: continue
        first=cstr(S, rd32(S,aon)); last=cstr(S, rd32(S,aon+(nnames-1)*4))
        if ident(first) and ident(last):
            expbase=rva; break
    if expbase is not None: break
print("export dir @", hex(expbase) if expbase is not None else None)
exp={}
if expbase is not None:
    nnames=rd32(S,expbase+0x18); aof=rd32(S,expbase+0x1c); aon=rd32(S,expbase+0x20); aoo=rd32(S,expbase+0x24)
    for i in range(nnames):
        npr=rd32(S,aon+i*4); ordi=rd16(S,aoo+i*2); frva=rd32(S,aof+ordi*4)
        exp[cstr(S,npr)]=frva
    for k,v in sorted(exp.items(), key=lambda x:x[1]): print(f"  {k} -> {hex(v)}")

# capstone SH4A LE
md=None
try:
    mode = capstone.CS_MODE_SH4A | getattr(capstone,'CS_MODE_LITTLE_ENDIAN',0)
    md=capstone.Cs(capstone.CS_ARCH_SH, mode); md.detail=False
except Exception as ex:
    print("capstone SH init failed:",ex)
def disasm(label,rva,count=70):
    print(f"\n==== {label} @ {hex(rva)} ====")
    code=read(S,rva,count*2+60)
    if not md: print("  (no SH capstone)"); return
    n=0
    for ins in md.disasm(code,rva):
        anno=''
        m=_re.match(r'(0x[0-9a-fA-F]+),r', ins.op_str)
        if ins.mnemonic in ('mov.l','mova') and m:
            la=int(m.group(1),16); val=rd32(S,la); anno=f'   ; [{hex(la)}]=0x{val:08x}'
            for (sr,sv,_) in S:
                if sr<=val<sr+sv: anno+=' <in-module>'; break
        print(f"  {ins.address:#07x}: {ins.mnemonic:8} {ins.op_str}{anno}")
        n+=1
        if n>=count: break
for fn in sys.argv[3:]:
    if fn.startswith('0x'): disasm(fn, int(fn,16))
    elif fn in exp: disasm(fn, exp[fn])
    else: print(f"\n(no export {fn})")
