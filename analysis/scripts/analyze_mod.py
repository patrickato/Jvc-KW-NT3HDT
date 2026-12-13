#!/usr/bin/env python3
# Parse a NaviNk XIP ROM module (exports/imports) and disassemble SH4 functions.
import sys, struct
sys.path.insert(0, '/home/claude/tools/wince-extractor')
from wincedecompr.wincedecompr import CEDecompressROM
from capstone import Cs, CS_ARCH_SH, CS_MODE_SH4A, CS_MODE_LITTLE_ENDIAN

NFU=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].endswith('.nfu') else '/home/claude/navink-work/NaviNk_ax88772.nfu'
d=open(NFU,'rb').read()
u32=lambda o: struct.unpack_from('<I',d,o)[0]
u16=lambda o: struct.unpack_from('<H',d,o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c; mp=lambda v: v-PF+BASE
nummods=u32(P+0x10); toc=P+0x54
def nm(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
def find(modname):
    for i in range(nummods):
        e=toc+i*0x20
        if nm(u32(e+0x10)).lower()==modname.lower():
            return dict(name=nm(u32(e+0x10)),size=u32(e+0x0c),e32=u32(e+0x14),o32=u32(e+0x18),load=u32(e+0x1c))
    return None

def g32(img,r): return struct.unpack_from('<I',img,r)[0] if r+4<=len(img) else 0
def cstr(img,r):
    e=img.find(b'\x00',r); return img[r:e].decode('latin1','replace') if e>=0 else ''

def modimg(modname):
    t=find(modname)
    if not t: raise SystemExit("no module "+modname)
    e=mp(t['e32']); objcnt=u16(e); vbase=u32(e+8); vsize=u32(e+0x14)
    o=mp(t['o32'])
    img=bytearray(vsize+0x2000)
    secs=[]
    for j in range(objcnt):
        b=o+j*0x18
        vs=u32(b); rva=u32(b+4); ps=u32(b+8); dp=u32(b+12); fl=u32(b+20)
        comp = ps>0 and ps<vs and bool(fl & 0x2000)
        fo = mp(dp) if dp>=PF else dp
        raw = d[fo:fo+ps] if (ps and 0<=fo and fo+ps<=len(d)) else b''
        if raw and comp:
            outbuf=bytearray(vs+4096)
            try:
                n=CEDecompressROM(bytes(raw), len(raw), outbuf, vs, 0, 1, 4096)
                raw = bytes(outbuf[:vs]) if n and n>0 else b''
            except Exception:
                raw=b''
        secs.append(dict(rva=rva,vs=vs,ps=ps,fl=fl,comp=comp,raw=len(raw)))
        if raw:
            L=min(len(raw),len(img)-rva); img[rva:rva+L]=raw[:L]
    # CE e32_unit order: EXP=0, IMP=1  (each unit = rva,size @ e32+0x20 + i*8)
    units=[(u32(e+0x20+i*8),u32(e+0x20+i*8+4)) for i in range(9)]
    return dict(name=t['name'],vbase=vbase,vsize=vsize,img=img,secs=secs,units=units,e32=e)

def parse_exports(m):
    """Brute-force scan the module image for an IMAGE_EXPORT_DIRECTORY whose
    Name rva resolves to a printable string (the e32 unit offsets vary)."""
    img=m['img']
    for r in range(0, len(img)-0x28, 4):
        nm=g32(img,r+0x0c); nf=g32(img,r+0x14); nn=g32(img,r+0x18)
        af=g32(img,r+0x1c); an=g32(img,r+0x20); ao=g32(img,r+0x24); base=g32(img,r+0x10)
        if not(0<nm<len(img) and 0<nf<512 and 0<nn<512 and 0<af<len(img) and 0<an<len(img) and 0<ao<len(img)):
            continue
        e=img.find(b'\x00',nm)
        if e<0 or e-nm>40: continue
        nmstr=img[nm:e].decode('latin1','replace')
        if not(nmstr.lower().endswith('.dll') and all(32<=ord(c)<127 for c in nmstr)): continue
        out=[]; ok=True
        for i in range(nn):
            nr=g32(img,an+4*i)
            if not(0<nr<len(img)): ok=False; break
            name=cstr(img,nr)
            if not name or not all(32<=ord(c)<127 for c in name): ok=False; break
            oi=struct.unpack_from('<H',img,ao+2*i)[0]; frva=g32(img,af+4*oi)
            out.append((name,oi+base,frva))
        if ok and out:
            return r,out
    return None,[]

def parse_imports(m):
    """Return dict RVA(IAT slot)->(dll,funcname/ord). CE import dir = array of
    IMAGE_IMPORT_DESCRIPTOR (20 bytes): OrigFirstThunk,TimeDate,Fwd,Name,FirstThunk."""
    img=m['img']; imp_rva,imp_sz=m['units'][1]
    slots={}
    if imp_rva==0 or imp_rva>=len(img): return slots
    off=imp_rva
    for _ in range(64):
        oft=g32(img,off); name=g32(img,off+12); ft=g32(img,off+16)
        if oft==0 and name==0 and ft==0: break
        dll=cstr(img,name) if name and name<len(img) else '?'
        lut=oft if oft else ft
        k=0
        while True:
            e=g32(img,lut+4*k)
            if e==0: break
            iatrva=ft+4*k
            if e & 0x80000000:
                slots[iatrva]=(dll,'#%d'%(e&0xffff))
            else:
                fn=cstr(img,e+2) if e+2<len(img) else '?'  # hint(2)+name
                slots[iatrva]=(dll,fn)
            k+=1
        off+=20
    return slots

md=Cs(CS_ARCH_SH, CS_MODE_SH4A | CS_MODE_LITTLE_ENDIAN)

def disasm(m, start_rva, n=60, imports=None):
    img=m['img']; vbase=m['vbase']
    code=bytes(img[start_rva:start_rva+n*2+8])
    out=[]
    for ins in md.disasm(code, start_rva):
        line="  %06x: %-10s %s"%(ins.address, ins.mnemonic, ins.op_str)
        # annotate PC-relative literal loads: mov.l @(disp,pc),rN
        if ins.mnemonic.startswith('mov.l') and '@(' in ins.op_str and 'pc)' in ins.op_str:
            try:
                disp=int(ins.op_str.split('@(')[1].split(',')[0],0)
                lit=((ins.address+4)&~3)+disp
                val=g32(img,lit)
                ann="lit@%06x=%08x"%(lit,val)
                if imports and val>=vbase:
                    pass
                line+="    ; "+ann
            except Exception: pass
        out.append(line)
        if len(out)>=n: break
    return "\n".join(out)

if __name__=='__main__':
    modname=sys.argv[2]
    func=sys.argv[3] if len(sys.argv)>3 else None
    m=modimg(modname)
    print("MODULE %s vbase=%08x vsize=%x"%(m['name'],m['vbase'],m['vsize']))
    for s in m['secs']:
        print("  sec rva=%06x vs=%06x ps=%06x fl=%08x %s raw=%d"%(s['rva'],s['vs'],s['ps'],s['fl'],'COMP' if s['comp'] else 'raw',s['raw']))
    eidx,exps=parse_exports(m)
    print("EXPORTS (unit[%s], %d):"%(eidx,len(exps)))
    for name,ordi,frva in exps:
        print("   ord %-4d rva %06x  %s"%(ordi,frva,name))
    imports=parse_imports(m)
    if func:
        if func.startswith('@'):
            rva=int(func[1:],16); print("\nDISASM @ rva %06x:"%rva); print(disasm(m,rva,90,imports))
        else:
            tgt=[frva for (name,ordi,frva) in exps if name.lower()==func.lower()]
            if tgt:
                print("\nDISASM %s @ rva %06x:"%(func,tgt[0]))
                print(disasm(m,tgt[0],90,imports))
            else:
                print("export %s not found"%func)
