import sys,struct,re
d=open(sys.argv[1],'rb').read(); n=len(d)
u32=lambda o: struct.unpack_from('<I',d,o)[0]
u16=lambda o: struct.unpack_from('<H',d,o)[0]
ecec=[m.start() for m in re.finditer(b'ECEC',d)]
print("ECEC @", [hex(x) for x in ecec])
# scan for ROMHDR: usCPUType(0x44)==0x01a6, sane physfirst/physlast/nummods
cands=[]
for p in range(0,n-0x54,4):
    if u16(p+0x44)!=0x01a6: continue
    physfirst=u32(p+8); physlast=u32(p+12); nummods=u32(p+16); numfiles=u32(p+0x30)
    if not(physfirst>0x80000000 and physfirst<physlast<=0xffffffff): continue
    if not(physlast-physfirst<0x4000000): continue
    if not(0<nummods<20000) or numfiles>20000: continue
    cands.append((p,physfirst,physlast,nummods,numfiles))
print(f"ROMHDR candidates: {len(cands)}")
for (p,pf,pl,nm,nf) in cands:
    print(f"  @0x{p:08x} physfirst=0x{pf:08x} physlast=0x{pl:08x} nummods={nm} numfiles={nf}")
# match each ROMHDR to an ECEC region and walk TOC
def region_base(p,pf):
    for E in ecec:
        B=E-0x40; V=u32(E+4)
        if pf+(p-B)==V: return B
    return None
for (p,pf,pl,nm,nf) in cands:
    B=region_base(p,pf)
    print(f"\n=== ROMHDR @0x{p:x}  physfirst=0x{pf:08x}  base(file)={hex(B) if B is not None else None}  mods={nm} files={nf} ===")
    if B is None: 
        print("  (no matching ECEC region base; skipping TOC)"); continue
    mp=lambda v: v-pf+B
    toc=p+0x54
    names=[]
    for i in range(nm):
        e=toc+i*0x20
        if e+0x20>n: break
        attr=u32(e); size=u32(e+12); namep=u32(e+16); e32=u32(e+20); o32=u32(e+24); load=u32(e+28)
        no=mp(namep)
        nm_s=""
        if 0<=no<n:
            end=d.find(b'\x00',no); nm_s=d[no:end].decode('latin1','replace') if end>0 else ""
        names.append((nm_s,size,load))
    # show the interesting modules
    want=re.compile(r'(nav|sys|msc|ent|tti|aui|nk\.exe|coredll|shell|cmd|filesys|device|gwes|services)',re.I)
    hits=[x for x in names if want.search(x[0])]
    print(f"  total named: {sum(1 for x in names if x[0])}  | key modules:")
    for (s,sz,ld) in hits[:30]:
        print(f"    {s:24s} size={sz:<9} load=0x{ld:08x} fileoff=0x{mp(ld)&0xffffffff:08x}")
