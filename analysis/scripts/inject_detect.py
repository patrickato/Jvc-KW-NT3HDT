#!/usr/bin/env python3
# inject_detect.py - add the Detect\400 USB-Ethernet client registration to the CE hive.
# Builds new key+value records in hvtool's canonical format, links them under the
# existing "Detect" key, re-serializes, and verifies by re-parsing.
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
    nl=u16(body,8); name=body[10:10+nl*2].decode('utf-16le')
    binsz=u16(body,6); data=body[10+nl*2:10+nl*2+binsz]
    return dict(nv=u32(body,0)&0x0fffffff, vtype=u16(body,4), name=name, data=data)

def build_key(ns,fc,fv,name):
    w=name.encode('utf-16le')
    body=struct.pack('<III',REF(ns),REF(fc),REF(fv))+bytes([len(name),0])+struct.pack('<H',0)+w
    if len(name)&1: body+=b'\x00\x00'
    return body
def build_value(nv,name,s):
    w=name.encode('utf-16le'); data=s.encode('utf-16le')+b'\x00\x00'
    body=struct.pack('<I',REF(nv))+struct.pack('<HHH',1,len(data),len(name))+w+data
    ds=len(body)
    if ds&3: body+=b'\x00'*(4-(ds&3))
    return body

def main():
    d=open(sys.argv[1],'rb').read()
    h=H.parse(d); items=h['items']; byid={it.rid:it for it in items}
    # find the Detect key
    def child_vals(k):
        out=[]; c=key_fields(k.body)['fc']
        while c:
            ck=byid[c]; v=key_fields(ck.body)['fv']
            while v:
                vf=val_fields(byid[v].body); out.append(vf['data'].decode('utf-16le','replace')); v=vf['nv']
            c=key_fields(ck.body)['ns']
        return out
    cands=[it for it in items if it.typ==0xc and key_fields(it.body)['name']=='Detect']
    det=[it for it in cands if any('DetectUSB' in s for s in child_vals(it))]
    assert len(det)==1, f"found {len(cands)} 'Detect' keys, {len(det)} are the USB host one"
    det=det[0]; df=key_fields(det.body)
    # show existing children
    print("Detect (id %d) existing children:"%det.rid)
    c=df['fc']
    while c:
        k=byid[c]; kf=key_fields(k.body)
        vs=[]; v=kf['fv']
        while v:
            vv=byid[v]; vf=val_fields(vv.body); vs.append(f"{vf['name']}={vf['data'].decode('utf-16le').rstrip(chr(0))}"); v=vf['nv']
        print(f"   {kf['name']}: {', '.join(vs)}")
        c=kf['ns']
    # new ids
    n=len(items); kid=n; eid=n+1; did=n+2
    key400=build_key(ns=df['fc'], fc=0, fv=eid, name='400')      # 400 becomes new firstchild
    ent  =build_value(nv=did, name='Entry', s='DetectUSBEthernet')
    dll  =build_value(nv=0,    name='Dll',   s='ax88772.dll')
    items.append(H.Item(kid,kid,0xc,key400))
    items.append(H.Item(eid,eid,0xd,ent))
    items.append(H.Item(did,did,0xd,dll))
    # relink Detect.firstchild -> 400
    nb=bytearray(det.body); struct.pack_into('<I',nb,4,REF(kid)); det.body=bytes(nb)
    out=H.save(h)
    open(sys.argv[2],'wb').write(out)
    print(f"\nwrote {sys.argv[2]}: {len(out)} bytes ({len(out)-len(d):+d} vs original)")
    # VERIFY: reparse and walk Detect
    h2=H.parse(out); it2={it.rid:it for it in h2['items']}
    det2=[it for it in h2['items'] if it.typ==0xc and key_fields(it.body)['name']=='Detect'][0]
    print("\nVERIFY - Detect children after edit:")
    c=key_fields(det2.body)['fc']; found=False
    while c:
        k=it2[c]; kf=key_fields(k.body); vs=[]; v=kf['fv']
        while v:
            vv=it2[v]; vf=val_fields(vv.body); vs.append(f"{vf['name']}={vf['data'].decode('utf-16le').rstrip(chr(0))}"); v=vf['nv']
        mark=' <== NEW' if kf['name']=='400' else ''
        print(f"   {kf['name']}: {', '.join(vs)}{mark}")
        if kf['name']=='400' and 'ax88772.dll' in ' '.join(vs) and 'DetectUSBEthernet' in ' '.join(vs): found=True
        c=kf['ns']
    print("\nRESULT:", "OK - Detect\\400 -> ax88772.dll / DetectUSBEthernet present and linked" if found else "FAILED")

main()
