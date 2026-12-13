#!/usr/bin/env python3
# inject_detect.py - add the Detect\400 USB-Ethernet client to a CE hive (in memory).
# Exposes edit_hive(hive_bytes)->edited_bytes plus field helpers, and a CLI mode.
import sys, struct
sys.path.insert(0,'/home/claude/navink-work')
import hv_edit as H

u32=lambda b,o: struct.unpack_from('<I',b,o)[0]
u16=lambda b,o: struct.unpack_from('<H',b,o)[0]
REF=lambda x: (x|0x20000000) if x else 0

def key_fields(body):
    return dict(ns=u32(body,0)&0x0fffffff, fc=u32(body,4)&0x0fffffff, fv=u32(body,8)&0x0fffffff,
                namlen=body[12], name=body[16:16+body[12]*2].decode('utf-16le'))
def val_fields(body):
    nl=u16(body,8); binsz=u16(body,6)
    return dict(nv=u32(body,0)&0x0fffffff, vtype=u16(body,4),
                name=body[10:10+nl*2].decode('utf-16le'), data=body[10+nl*2:10+nl*2+binsz])
def build_key(ns,fc,fv,name):
    w=name.encode('utf-16le')
    body=struct.pack('<III',REF(ns),REF(fc),REF(fv))+bytes([len(name),0])+struct.pack('<H',0)+w
    if len(name)&1: body+=b'\x00\x00'
    return body
def build_value(nv,name,s):
    w=name.encode('utf-16le'); data=s.encode('utf-16le')+b'\x00\x00'
    body=struct.pack('<I',REF(nv))+struct.pack('<HHH',1,len(data),len(name))+w+data
    if len(body)&3: body+=b'\x00'*(4-(len(body)&3))
    return body
def _child_vals(k, byid):
    out=[]; c=key_fields(k.body)['fc']
    while c:
        ck=byid[c]; v=key_fields(ck.body)['fv']
        while v:
            vf=val_fields(byid[v].body); out.append(vf['data'].decode('utf-16le','replace')); v=vf['nv']
        c=key_fields(ck.body)['ns']
    return out
def find_usb_detect(items, byid):
    cands=[it for it in items if it.typ==0xc and key_fields(it.body)['name']=='Detect']
    det=[it for it in cands if any('DetectUSB' in s for s in _child_vals(it,byid))]
    assert len(det)==1, f"found {len(cands)} Detect keys, {len(det)} are the USB-host one"
    return det[0]

def edit_hive(hive_bytes, dll='\\SD\\ax88772.dll', entry='DetectUSBEthernet'):
    """Return a new hive with Detect\\400 -> <dll>/<entry> spliced in as first child.
    dll defaults to a side-load path on the SD card (\\SD\\ax88772.dll); pass a bare
    name instead to load from a ROM-baked file."""
    h=H.parse(hive_bytes); items=h['items']; byid={it.rid:it for it in items}
    det=find_usb_detect(items, byid); df=key_fields(det.body)
    n=len(items); kid,eid,did=n,n+1,n+2
    items.append(H.Item(kid,kid,0xc,build_key(ns=df['fc'],fc=0,fv=eid,name='400')))
    items.append(H.Item(eid,eid,0xd,build_value(did,'Entry',entry)))
    items.append(H.Item(did,did,0xd,build_value(0,'Dll',dll)))
    nb=bytearray(det.body); struct.pack_into('<I',nb,4,REF(kid)); det.body=bytes(nb)  # firstchild->400
    return H.save(h)

if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    out=edit_hive(d)
    if len(sys.argv)>2: open(sys.argv[2],'wb').write(out)
    h=H.parse(out); byid={it.rid:it for it in h['items']}
    det=find_usb_detect(h['items'],byid); c=key_fields(det.body)['fc']; ok=False
    print("Detect children after edit:")
    while c:
        k=byid[c]; kf=key_fields(k.body); vs={}; v=kf['fv']
        while v: vf=val_fields(byid[v].body); vs[vf['name']]=vf['data'].decode('utf-16le').rstrip('\0'); v=vf['nv']
        print(f"   {kf['name']}: {vs}")
        if kf['name']=='400' and vs.get('Dll')=='ax88772.dll' and vs.get('Entry')=='DetectUSBEthernet': ok=True
        c=kf['ns']
    print("RESULT:", "OK" if ok else "FAILED")
