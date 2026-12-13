#!/usr/bin/env python3
# nfu_inject.py - produce a NaviNk.nfu with Detect\400 added (hive edited in place,
# stored RAW in the trailing padding, one FILES entry repointed). Exposes
# inject_nfu(bytes, dll, entry) -> (new_bytes, sumbyte); CLI writes a file + verifies.
import sys, struct
sys.path.insert(0,'/home/claude/navink-work'); sys.path.insert(0,'/home/claude/tools/wince-extractor')
import hv_edit as H, inject_detect as ID
from wincedecompr.wincedecompr import CEDecompressROM
PF=0x881a0000; BASE=0x200; P=0x2a5a84c

def inject_nfu(d, dll='\\SD\\ax88772.dll', entry='DetectUSBEthernet'):
    d=bytearray(d); u32=lambda o: struct.unpack_from('<I',d,o)[0]
    nummods=u32(P+0x10); numfiles=u32(P+0x30); filesTOC=P+0x54+nummods*0x20
    def nm(p):
        o=p-PF+BASE if p>=PF else p; e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
    hv_e=next(filesTOC+i*0x1c for i in range(numfiles) if nm(u32(filesTOC+i*0x1c+0x14)).lower()=='default.hv')
    real=u32(hv_e+0x0c); comp=u32(hv_e+0x10); foff=u32(hv_e+0x18)-PF+BASE
    out=bytearray(real+4096); CEDecompressROM(memoryview(d)[foff:foff+comp],comp,out,real,0,1,4096)
    edited=ID.edit_hive(bytes(out[:real]), dll=dll, entry=entry)
    romsize=u32(0x04); app=((BASE+romsize)+3)&~3
    assert app+len(edited)<=len(d) and all(b==0 for b in d[app:app+len(edited)]), "no clean padding to append into"
    d[app:app+len(edited)]=edited
    struct.pack_into('<I',d,hv_e+0x0c,len(edited)); struct.pack_into('<I',d,hv_e+0x10,len(edited))
    struct.pack_into('<I',d,hv_e+0x18,PF+(app-BASE))
    newend=app+len(edited); struct.pack_into('<I',d,0x04,newend-BASE)
    struct.pack_into('<I',d,P+0x0c,PF+(newend-BASE))
    return bytes(d), (sum(d)&0xFF)

def verify(nfu, dll, entry):
    d=nfu; u32=lambda o: struct.unpack_from('<I',d,o)[0]
    nummods=u32(P+0x10); numfiles=u32(P+0x30); filesTOC=P+0x54+nummods*0x20
    def nm(p):
        o=p-PF+BASE if p>=PF else p; e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
    e=next(filesTOC+i*0x1c for i in range(numfiles) if nm(u32(filesTOC+i*0x1c+0x14)).lower()=='default.hv')
    real=u32(e+0x0c); fo=u32(e+0x18)-PF+BASE
    h=H.parse(d[fo:fo+real]); byid={x.rid:x for x in h['items']}
    det=ID.find_usb_detect(h['items'],byid); c=ID.key_fields(det.body)['fc']; kids=[]
    while c:
        k=byid[c]; kf=ID.key_fields(k.body); vs={}; v=kf['fv']
        while v: vf=ID.val_fields(byid[v].body); vs[vf['name']]=vf['data'].decode('utf-16le').rstrip('\0'); v=vf['nv']
        kids.append((kf['name'],vs)); c=kf['ns']
    return kids

if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    out,sb=inject_nfu(d)
    open(sys.argv[2],'wb').write(out)
    print(f"wrote {sys.argv[2]} ({len(out)} bytes), SumList sum={sb}")
    for name,vs in verify(out,None,None): print(f"   {name}: {vs}")
