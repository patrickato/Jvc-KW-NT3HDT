import sys, struct
d = open(sys.argv[1], 'rb').read()
u32 = lambda o: struct.unpack_from('<I', d, o)[0]
u16 = lambda o: struct.unpack_from('<H', d, o)[0]
PF = 0x881a0000; BASE = 0x200; P = 0x2a5a84c; mp = lambda v: v - PF + BASE
nummods = u32(P+0x10); toc = P + 0x54
def nm(ptr):
    o=mp(ptr); e=d.find(b'\x00',o); return d[o:e].decode('latin1','replace')
mods=[]
for i in range(nummods):
    e=toc+i*0x20
    name=nm(u32(e+0x10)); e32=u32(e+0x14); o32=u32(e+0x18); load=u32(e+0x1c)
    ee=mp(e32); vbase=u32(ee+8); vsize=u32(ee+0x14)
    mods.append((name,vbase,vsize,load,e32,o32))
mods.sort(key=lambda m:m[1])
targets=[int(x,16) for x in sys.argv[2:]]
print(f"{'module':22} {'e32_vbase':>12} {'vsize':>9} {'end':>12} {'ulLoadOff':>12}")
for (name,vbase,vsize,load,e32,o32) in mods:
    end=vbase+vsize
    hit=''
    for t in targets:
        if vbase<=t<end: hit+=f"  <== {hex(t)}"
    print(f"{name:22} {hex(vbase):>12} {hex(vsize):>9} {hex(end):>12} {hex(load):>12}{hit}")
for t in targets:
    owners=[m[0] for m in mods if m[1]<=t<m[1]+m[2]]
    print(f"\n{hex(t)} -> {owners if owners else 'NO MODULE (unmapped region)'}")
