import struct,re,pefile,capstone
fn='NaviApp.exe'; pe=pefile.PE(fn); data=open(fn,'rb').read()
IB=pe.OPTIONAL_HEADER.ImageBase
secs=[(IB+s.VirtualAddress,s.PointerToRawData,s.SizeOfRawData,s.Name.rstrip(b'\0').decode('latin1')) for s in pe.sections]
def v2o(v):
    for vb,po,sz,nm in secs:
        if vb<=v<vb+sz: return po+(v-vb)
    return None
def R(v,n=4):
    o=v2o(v); return int.from_bytes(data[o:o+n],'little') if o is not None else None
md=capstone.Cs(capstone.CS_ARCH_SH, capstone.CS_MODE_SH4A|capstone.CS_MODE_LITTLE_ENDIAN)
md.detail=False
ts=[s for s in secs if s[3]=='.text'][0]
tb=data[ts[1]:ts[1]+ts[2]]; base=ts[0]
WANT={2019:'yr2019',2008:'yr2008',2011:'yr2011',2000:'yr2000',2012:'yr2012',1999:'yr1999',1980:'yr1980',
      1024:'wk1024',604800:'sec/wk',86400:'sec/day',619315200:'1024wk-sec',315964800:'gps-unix',
      1461:'d/4y',146097:'d/400y',36524:'d/100y'}
# collect pc-relative loads and the constant they fetch
hits=[]  # (insn_addr, value, width)
for ins in md.disasm(tb,base):
    low=ins.op_str.lower()
    if ins.mnemonic in('mov.w','mov.l') and 'pc' in low:
        m=re.search(r'0x[0-9a-fA-F]+',ins.op_str)
        if not m: continue
        tv=int(m.group(0),16)
        w=2 if ins.mnemonic=='mov.w' else 4
        val=R(tv,w)
        if val is None: continue
        if w==2 and val>=0x8000: val-=0x10000  # signed .w
        if val in WANT: hits.append((ins.address,val,w))
print("constant-load hits:",[(hex(a),v,WANT[v]) for a,v,w in hits])
# disassemble a window around each distinct hit
def dump(va,before=0x30,after=0x60):
    start=va-before; o=v2o(start); raw=data[o:o+before+after]
    for ins in md.disasm(raw,start):
        ann=''
        m=re.search(r'0x[0-9a-fA-F]+',ins.op_str)
        if m and 'pc' in ins.op_str.lower():
            tv=int(m.group(0),16); 
            for w in(4,2):
                vv=R(tv,w)
                if vv is not None:
                    sv=vv-0x10000 if (w==2 and vv>=0x8000) else vv
                    ann=f"   ; load=0x{vv:x} ({sv})"; break
        mark=' <<<' if ins.address==va else ''
        print(f"    0x{ins.address:08x}: {ins.mnemonic:8s} {ins.op_str}{ann}{mark}")
seen=set()
for a,v,w in hits:
    key=a//0x80
    if key in seen: continue
    seen.add(key)
    print(f"\n===== around 0x{a:x} (uses {v}={WANT[v]}) =====")
    dump(a)
