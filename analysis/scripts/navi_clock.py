import struct,re,pefile,capstone
NKP='/home/claude/jvc-kw-nt3hdt/firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu'
NK=open(NKP,'rb').read()
u=lambda o: struct.unpack_from('<I',NK,o)[0]
e32=0x2a8910
units=[(u(e32+0x20+i*8),u(e32+0x20+i*8+4)) for i in range(9)]
imp=units[1]; exp=units[0]
print("import dir rva=0x%x size=0x%x | export rva=0x%x"%(imp[0],imp[1],exp[0]))

fn='NaviApp.exe'; pe=pefile.PE(fn); data=open(fn,'rb').read()
IB=pe.OPTIONAL_HEADER.ImageBase
secs=[(IB+s.VirtualAddress,s.PointerToRawData,s.SizeOfRawData,s.Name.rstrip(b'\0').decode('latin1')) for s in pe.sections]
def v2o(v):
    for vb,po,sz,nm in secs:
        if vb<=v<vb+sz: return po+(v-vb)
    return None
def R(v,n=4):
    o=v2o(v); return int.from_bytes(data[o:o+n],'little') if o is not None else None
def S(v):
    o=v2o(v)
    if o is None: return None
    e=data.find(b'\0',o); return data[o:e].decode('latin1','replace')
# parse imports
iat={}
d=IB+imp[0]; guard=0
while guard<300:
    guard+=1
    name=R(d+12); ft=R(d+16); oft=R(d)
    if not name or not ft: break
    dll=S(IB+name)
    thunk=oft if oft else ft; k=0
    while k<4000:
        t=R(IB+thunk+k*4)
        if not t: break
        slot=IB+ft+k*4
        nm=f"{dll}#{t&0xffff}" if (t&0x80000000) else f"{dll}!{S(IB+(t&0x7fffffff)+2)}"
        iat[slot]=nm; k+=1
    d+=20
print("imports parsed:",len(iat))
tgt={a:n for a,n in iat.items() if re.search(r'time|gps|date|rtc|clock|systime|setlocal|getlocal|filetime',n,re.I)}
for a,n in sorted(tgt.items()): print("  TIME/GPS IAT 0x%08x -> %s"%(a,n))

# xref: scan .text for mov.l (pc-rel) loads whose literal == an IAT slot of interest
md=capstone.Cs(capstone.CS_ARCH_SH, capstone.CS_MODE_SH4A|capstone.CS_MODE_LITTLE_ENDIAN)
ts=[s for s in secs if s[3]=='.text'][0]
tb=data[ts[1]:ts[1]+ts[2]]; tvbase=ts[0]
# map literal value -> list of referencing instruction vaddrs
refs={}
for ins in md.disasm(tb,tvbase):
    if ins.mnemonic=='mov.l' and 'pc' in ins.op_str.lower():
        for tok in re.findall(r'0x[0-9a-fA-F]+',ins.op_str):
            tv=int(tok,16); val=R(tv)
            if val in tgt:
                refs.setdefault(val,[]).append(ins.address)
print("\n== call sites of time/gps imports ==")
for slot,addrs in sorted(refs.items()):
    print(f"  {tgt[slot]:40s} used @ "+", ".join(hex(a) for a in addrs[:8]))
