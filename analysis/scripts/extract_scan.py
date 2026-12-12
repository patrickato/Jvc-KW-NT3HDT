import struct,re,pefile,capstone
NKP='/home/claude/jvc-kw-nt3hdt/firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu'
d=open(NKP,'rb').read()
u16=lambda o: struct.unpack_from('<H',d,o)[0]; u32=lambda o: struct.unpack_from('<I',d,o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c; mp=lambda v: v-PF+BASE
nummods=u32(P+16); toc=P+0x54
S=lambda ptr:(lambda o:d[o:d.find(b'\0',o)].decode('latin1','replace'))(mp(ptr))
def find(name):
    for i in range(nummods):
        e=toc+i*0x20
        if S(u32(e+16)).lower()==name.lower(): return dict(size=u32(e+12),e32=u32(e+20),o32=u32(e+24),load=u32(e+28))
def align(x,a): return (x+a-1)//a*a
def build(name,out):
    t=find(name); e=mp(t['e32']); objc=u16(e); entry=u32(e+4); vbase=u32(e+8)
    o=mp(t['o32']); secs=[]
    for j in range(objc):
        b=o+j*0x18; vs=u32(b);rva=u32(b+4);ps=u32(b+8);dp=u32(b+12);fl=u32(b+20)
        comp=ps>0 and ps<vs and (fl&0x2000); fo=mp(dp) if 0x80000000<=dp<=0xffffffff else dp
        data=b'' if (comp or ps==0) else d[fo:fo+ps]
        secs.append(dict(vs=vs,rva=rva,fl=fl,data=data))
    FA=0x200;SA=0x1000;ns=len(secs); hdr=align(0x80+0x18+0xE0+ns*0x28,FA); foff=hdr
    for sx in secs:
        if sx['data']: sx['praw']=foff; sx['sraw']=align(len(sx['data']),FA); foff+=sx['sraw']
        else: sx['praw']=0; sx['sraw']=0
    soi=align(max(sx['rva']+sx['vs'] for sx in secs),SA)
    dos=bytearray(0x80); dos[0:2]=b'MZ'; struct.pack_into('<I',dos,0x3c,0x80)
    coff=struct.pack('<IHHIIIHH',0x4550,0x01a6,ns,0,0,0,0xE0,0x2102)
    bc=min((sx['rva'] for sx in secs if sx['fl']&0x20),default=0x1000)
    opt=struct.pack('<HBBIIIIIII',0x10b,0,0,sum(len(sx['data']) for sx in secs if sx['fl']&0x20),0,0,entry,bc,0x1000,vbase)
    opt+=struct.pack('<IIHHHHHHIIIIHH',SA,FA,4,0,0,0,4,0,0,soi,hdr,0,9,0)
    opt+=struct.pack('<IIIIII',0x100000,0x1000,0x100000,0x1000,0,16)+b'\0'*128; opt=opt[:0xE0].ljust(0xE0,b'\0')
    names=['.text','.rdata','.data','.pdata','.rsrc','.s5','.s6','.s7']; sh=b''
    for i,sx in enumerate(secs):
        sh+=struct.pack('<8sIIIIIIHHI',names[i].encode().ljust(8,b'\0')[:8],sx['vs'],sx['rva'],sx['sraw'],sx['praw'],0,0,0,0,sx['fl'])
    ob=bytearray(foff); ob[0:0x80]=dos; ob[0x80:0x80+len(coff)]=coff; ob[0x80+len(coff):0x80+len(coff)+0xE0]=opt
    so=0x80+len(coff)+0xE0; ob[so:so+len(sh)]=sh
    for sx in secs:
        if sx['data']: ob[sx['praw']:sx['praw']+len(sx['data'])]=sx['data']
    open(out,'wb').write(ob)
    print(f"built {out}: {ns} secs, entry=0x{entry:x} base=0x{vbase:x} | "+" ".join(f"{names[i]}:{'raw' if sx['data'] else 'bss'}({sx['vs']:#x})" for i,sx in enumerate(secs)))
build('DPPathfinderDLL.dll','DPPathfinderDLL.dll')
# scan constants
pe=pefile.PE('DPPathfinderDLL.dll'); data=open('DPPathfinderDLL.dll','rb').read()
IB=pe.OPTIONAL_HEADER.ImageBase
secs=[(IB+s.VirtualAddress,s.PointerToRawData,s.SizeOfRawData,s.Name.rstrip(b'\0').decode('latin1')) for s in pe.sections]
WANT={2019:'yr2019',2008:'yr2008',2009:'yr2009',2011:'yr2011',2000:'yr2000',1999:'yr1999',1980:'yr1980',
      1024:'wk1024',604800:'sec/wk',619315200:'1024wk-sec',86400:'sec/day',1461:'d/4y',146097:'d/400y',36524:'d/100y'}
print("\n-- 16/32-bit constants present in .text/.rdata --")
for vb,po,sz,nm in secs:
    if nm not in('.text','.rdata'): continue
    raw=data[po:po+sz]
    for off in range(0,len(raw)-3,2):
        for w in(2,4):
            v=int.from_bytes(raw[off:off+w],'little')
            if v in WANT:
                print(f"  [{nm}] 0x{vb+off:08x} = {v} ({WANT[v]}) {w*8}b")
print("\n-- SYSTEMTIME-ish default date patterns (whole module) --")
for lbl,pat in {"2009-01-01 (D9 07 01 00)":bytes.fromhex('D9070100'),
                "2008-12-31 (D8 07 0C 00)":bytes.fromhex('D8070C00'),
                "2009 word":bytes.fromhex('D907'),"2008 word":bytes.fromhex('D807')}.items():
    c=data.count(pat); print(f"  {lbl}: {c}")
