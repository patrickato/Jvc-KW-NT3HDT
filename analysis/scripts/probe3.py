import sys,struct,re
d=open(sys.argv[1],'rb').read(); n=len(d)
u32=lambda o: struct.unpack_from('<I',d,o)[0]
u16=lambda o: struct.unpack_from('<H',d,o)[0]
PF=0x881a0000; BASE=0x200
mp=lambda v: v-PF+BASE
# ROMHDR @ fileoffset where physfirst maps: romhdr virtual = 0x8abfa84c? find via TOC base
# we know base mapping; ROMHDR file offset found earlier = 0x2a5a84c
P=0x2a5a84c; nummods=u32(P+16); toc=P+0x54
def entry(i): 
    e=toc+i*0x20
    return dict(attr=u32(e),size=u32(e+12),namep=u32(e+16),e32=u32(e+20),o32=u32(e+24),load=u32(e+28))
def name(ptr):
    o=mp(ptr); end=d.find(b'\x00',o); return d[o:end].decode('latin1','replace')
tgt=None
for i in range(nummods):
    en=entry(i)
    if name(en['namep']).lower()=='naviapp.exe': tgt=en; break
print("NaviApp.exe TOC:",{k:hex(v) for k,v in tgt.items()})
e=mp(tgt['e32'])
objcnt=u16(e); imgflags=u16(e+2); entryrva=u32(e+4); vbase=u32(e+8); vsize=u32(e+0x18)
print(f"e32_rom @file0x{e:x}: objcnt={objcnt} imageflags=0x{imgflags:04x} entryrva=0x{entryrva:x} vbase=0x{vbase:08x} vsize=0x{vsize:x}")
o=mp(tgt['o32'])
print(f"o32 array @file0x{o:x}:")
comp=0
for j in range(objcnt):
    b=o+j*0x18
    ov=u32(b); orva=u32(b+4); op=u32(b+8); odp=u32(b+12); ora=u32(b+16); ofl=u32(b+20)
    c = op<ov and op>0
    comp += 1 if c else 0
    fo=mp(odp) if 0x80000000<=odp<=0xffffffff else odp
    # peek first bytes of section data
    peek=d[fo:fo+8].hex() if 0<=fo<n-8 else "??"
    print(f"  s{j}: vsize=0x{ov:06x} rva=0x{orva:06x} psize=0x{op:06x} dataptr=0x{odp:08x} file=0x{fo:08x} flags=0x{ofl:08x} {'COMPRESSED' if c else 'raw'} [{peek}]")
print(f"\ncompressed sections: {comp}/{objcnt}")
