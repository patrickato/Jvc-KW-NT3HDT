import sys,struct
d=open(sys.argv[1],'rb').read(); n=len(d)
u32=lambda o: struct.unpack_from('<I',d,o)[0]
u16=lambda o: struct.unpack_from('<H',d,o)[0]
PF=0x881a0000; BASE=0x200; P=0x2a5a84c
mp=lambda v: v-PF+BASE
nummods=u32(P+16); toc=P+0x54
def nm(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
def find(modname):
    for i in range(nummods):
        e=toc+i*0x20
        if nm(u32(e+16)).lower()==modname.lower():
            return dict(size=u32(e+12),e32=u32(e+20),o32=u32(e+24),load=u32(e+28))
    return None
def align(x,a): return (x+a-1)//a*a
def build(modname,out):
    t=find(modname)
    e=mp(t['e32']); objcnt=u16(e); entryrva=u32(e+4); vbase=u32(e+8)
    secs=[]
    o=mp(t['o32'])
    for j in range(objcnt):
        b=o+j*0x18
        vs=u32(b);rva=u32(b+4);ps=u32(b+8);dp=u32(b+12);fl=u32(b+20)
        comp = ps>0 and ps<vs and (fl&0x2000)
        fo=mp(dp) if 0x80000000<=dp<=0xffffffff else dp
        if comp or ps==0:
            data=b''   # compressed data section -> placeholder (uninitialized)
        else:
            data=d[fo:fo+ps]
        secs.append(dict(vs=vs,rva=rva,fl=fl,data=data,comp=bool(comp)))
    # layout
    FA=0x200; SA=0x1000
    nsec=len(secs)
    hdr_size=align(0x80+0x18+0xE0+nsec*0x28, FA)
    foff=hdr_size
    for s in secs:
        if s['data']:
            s['praw']=foff; s['sraw']=align(len(s['data']),FA); foff+=s['sraw']
        else:
            s['praw']=0; s['sraw']=0
    sizeofimage=align(max(s['rva']+s['vs'] for s in secs),SA)
    # DOS
    dos=bytearray(0x80); dos[0:2]=b'MZ'; struct.pack_into('<I',dos,0x3c,0x80)
    # COFF
    coff=struct.pack('<IHHIIIHH', 0x00004550, 0x01a6, nsec, 0,0,0, 0xE0, 0x0102)
    # Optional PE32
    basecode=min(s['rva'] for s in secs if s['fl']&0x20) if any(s['fl']&0x20 for s in secs) else 0x1000
    opt=struct.pack('<HBBIIIIIII',
        0x10b,0,0, sum(len(s['data']) for s in secs if s['fl']&0x20), 0,0,
        entryrva, basecode, 0x1000, vbase)
    opt+=struct.pack('<IIHHHHHHIIIIHH',
        SA,FA, 4,0, 0,0, 4,0, 0, sizeofimage, hdr_size, 0, 9, 0)  # subsystem 9 = WINCE GUI
    opt+=struct.pack('<IIIIII', 0x100000,0x1000,0x100000,0x1000, 0, 16)
    opt+=b'\x00'*(16*8)   # 16 data dirs empty
    opt=opt[:0xE0].ljust(0xE0,b'\x00')
    # section headers
    sh=b''
    names=['.text','.rdata','.data','.pdata','.rsrc','.sec5','.sec6','.sec7']
    for i,s in enumerate(secs):
        nmb=names[i].encode().ljust(8,b'\x00')[:8]
        sh+=struct.pack('<8sIIIIIIHHI', nmb, s['vs'], s['rva'], s['sraw'], s['praw'],0,0,0,0, s['fl'])
    out_b=bytearray(foff)
    out_b[0:0x80]=dos; out_b[0x80:0x80+len(coff)]=coff
    out_b[0x80+len(coff):0x80+len(coff)+0xE0]=opt
    shoff=0x80+len(coff)+0xE0
    out_b[shoff:shoff+len(sh)]=sh
    for s in secs:
        if s['data']:
            out_b[s['praw']:s['praw']+len(s['data'])]=s['data']
    open(out,'wb').write(out_b)
    print(f"{out}: {nsec} secs, entry=0x{entryrva:x}, base=0x{vbase:x}, size={len(out_b)} | " +
          " ".join(f"{names[i]}:{'raw' if s['data'] else 'bss/comp'}({s['vs']:#x})" for i,s in enumerate(secs)))
for m in ['NaviApp.exe','Sysman.exe','MSCApp.exe']:
    build(m, m)
