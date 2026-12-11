import sys,struct,re
d=open(sys.argv[1],'rb').read(); n=len(d)
print("size:",n, "= %.3f MiB"%(n/1048576))
def rows(b,base=0):
    for i in range(0,len(b),16):
        chunk=b[i:i+16]
        hx=' '.join(f'{x:02x}' for x in chunk)
        asc=''.join(chr(x) if 32<=x<127 else '.' for x in chunk)
        print(f'{base+i:08x}  {hx:<48}  {asc}')
print("\n--- first 128 bytes ---"); rows(d[:128])
for sig,name in [(b'ECEC','ECEC(ROM sig)'),(b'B000FF','B000FF'),(b'MSCE','MSCE'),
                 (b'PK\x03\x04','ZIP'),(b'\x1f\x8b\x08','GZIP'),(b'BINFS','BINFS'),
                 (b'XIPCHAIN','XIPCHAIN'),(b'\xf8\xac\x2c\x9d','IMGFS-guid'),
                 (b'This program cannot','PE-DOSstub')]:
    offs=[m.start() for m in re.finditer(re.escape(sig),d)]
    print(f"{name:14s} x{len(offs):<4} first={offs[:6]}")
# PE machine type from the lone DOS stub
i=d.find(b'This program cannot')
if i>=0:
    mz=d.rfind(b'MZ',0,i)
    e=struct.unpack('<I',d[mz+0x3c:mz+0x40])[0]
    peoff=mz+e
    if d[peoff:peoff+4]==b'PE\x00\x00':
        machine=struct.unpack('<H',d[peoff+4:peoff+6])[0]
        print(f"\nPE at MZ=0x{mz:x}: machine=0x{machine:04x} ({'SH4' if machine==0x01a6 else 'SH3' if machine==0x01a2 else 'ARM' if machine==0x01c0 else '?'})")
# examine around first few ECEC
for off in [m.start() for m in re.finditer(b'ECEC',d)][:3]:
    print(f"\n--- around ECEC @0x{off:x} ---"); rows(d[off-8:off+56],off-8)
