#!/usr/bin/env python3
# hv_edit.py - parse / round-trip / edit a Windows CE "MIKE" registry hive (.hv),
# ported faithfully from nlitsme/hvtool (the authoritative implementation).
# Format: 0x400 file header; section ptr table @0x1000; sections @0x5000.
# Each section: hdr(12) + offset-table(0x400 dwords) + count(4) + records.
# Record: [ (type<<28)|bodysize : 4 ][ 0 : 4 ][ id : 4 ][ body ].
#   type 0xb=roots, 0xc=key, 0xd=value. refs = id|0x20000000; id()=&0x0fffffff.
# key body:   nextsibling(4) firstchild(4) firstvalue(4) namlen(1) 0(1) flags(2) name(utf16) [pad to 4]
# value body: nextvalue(4) valuetype(2) binsize(2) namelen(2) name(utf16) data [pad to 4]
import struct, hashlib, sys

def u32(d,o): return struct.unpack_from('<I',d,o)[0]

class Item:
    __slots__=('idx','rid','typ','body')
    def __init__(self,idx,rid,typ,body): self.idx=idx; self.rid=rid; self.typ=typ; self.body=body

def parse(d):
    assert u32(d,8)==0x4d494b45, "not a MIKE hive"
    filesize=u32(d,0x20)
    header=bytearray(d[:0x400])
    # section pointer table @0x1000 (offsets relative to 0x5000), 0-terminated
    offs=[u32(d,0x1000)]; i=1
    while True:
        v=u32(d,0x1000+4*i)
        if v==0: break
        offs.append(v); i+=1
    items=[]
    for soff in offs:
        base=0x5000+soff
        smagic=u32(d,base)
        assert smagic==0x20001004, f"bad section magic {smagic:#x} @ sec {soff:#x}"
        iofs=[u32(d,base+12+4*k) for k in range(0x400)]
        # count=u32(d, base+12+0x1000)
        for k in range(0x400):
            e=iofs[k]
            if (e&3)==1:
                entryofs=e&0x0ffffffc
                ro=0x5000+entryofs
                hdr=u32(d,ro); typ=hdr>>28; bsize=hdr&0x0fffffff
                rid=u32(d,ro+8)
                body=d[ro+12:ro+12+bsize]
                items.append(Item(len(items),rid,typ,body))
    return dict(header=header,bootmd5=bytes(d[0x28:0x38]),items=items,orig_size=len(d))

def save(h):
    items=h['items']
    out=bytearray(0x5000)                       # header + section-ptr area, fill later
    out[:0x400]=h['header']
    sectionoffsets=[]
    pos=0x5000
    def ensure(n):
        if len(out)<n: out.extend(b'\x00'*(n-len(out)))
    i=0
    endpos=0x5000
    while i<len(items):
        ensure(pos+12)
        sectionoffsets.append(pos-0x5000)
        struct.pack_into('<III',out,pos,0x20001004,0,i//0x400)
        offblock=pos+12
        ensure(offblock+0x1000+4)
        # item count right after the 0x1000 offset block
        p=offblock+0x1000
        remaining=len(items)-i
        cnt=min(0x400,remaining)
        struct.pack_into('<I',out,p, remaining if remaining<0x400 else 0)   # CE: 0 for full section
        p+=4
        itemoffsets=[]
        for j in range(cnt):
            it=items[i+j]
            body=it.body
            rec=struct.pack('<III',(it.typ<<28)|len(body),0,it.rid)+bytes(body)
            ensure(p+len(rec))
            itemoffsets.append(p-0x5000)
            out[p:p+len(rec)]=rec
            p+=len(rec)
        endpos=p
        # write offset table
        for j in range(0x400):
            if j<len(itemoffsets): v=itemoffsets[j]+1
            elif j<0x3ff: v=(j+1)*0x40000
            else: v=0
            struct.pack_into('<I',out,offblock+4*j,v)
        pos=p
        i+=0x400
    # pad final section to 0x1000 boundary
    if endpos & 0xfff:
        ensure(endpos + (0x1000-(endpos&0xfff)))
    # section ptr table @0x1000
    for j,so in enumerate(sectionoffsets):
        struct.pack_into('<I',out,0x1000+4*j,so)
    struct.pack_into('<I',out,0x1000+4*len(sectionoffsets),0)  # terminator
    # filesize @0x20, filemd5 @0x0c over [0xfc:]
    struct.pack_into('<I',out,0x20,len(out))
    struct.pack_into('<I',out,0xec,0xffffffff)                 # isreghive
    m=hashlib.md5(out[0xfc:]).digest()
    out[0x0c:0x1c]=m
    return bytes(out)

if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    h=parse(d)
    print(f"parsed: {len(h['items'])} items, orig {len(d)} bytes")
    # id==index check
    bad=[it.idx for it in h['items'] if it.rid!=it.idx][:5]
    print(f"id==index? {'YES' if not bad else 'NO, e.g. '+str(bad)}")
    out=save(h)
    print(f"re-saved: {len(out)} bytes; byte-identical: {out==d}")
    if out!=d:
        n=min(len(out),len(d)); k=0; ranges=[]
        while k<n:
            if out[k]!=d[k]:
                s=k
                while k<n and out[k]!=d[k]: k+=1
                ranges.append((s,k))
            else: k+=1
        print(f"  {len(ranges)} differing range(s) (len orig {len(d)} new {len(out)}):")
        for s,e in ranges[:20]:
            print(f"    0x{s:x}..0x{e:x} ({e-s} bytes)  orig {d[s:min(e,s+8)].hex()} new {out[s:min(e,s+8)].hex()}")
