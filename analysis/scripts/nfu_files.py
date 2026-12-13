#!/usr/bin/env python3
# nfu_files.py - correct parser for the KW-NT3HDT NaviNk.nfu container.
# Container = 0x200 JKCE/"NAVIGATION" header + a Windows CE XIP ROM.
# ROMHDR @ file 0x2a5a84c (physfirst 0x881A0000 -> file 0x200).
# KEY: FILESentry is 28 (0x1c) bytes, NOT 16 - attr(4) ftime(8) real(4) comp(4)
#      nameptr(4) loadoff(4). (TOCentry/modules are 32 bytes.)
# Validated: default.hv -> real 159744 / comp 38846 @ file 0x11e7bc0.
import sys, struct

def parse(path):
    d = open(path, 'rb').read()
    u32 = lambda o: struct.unpack_from('<I', d, o)[0]
    PF = 0x881a0000; BASE = 0x200; P = 0x2a5a84c
    mp = lambda v: (v - PF + BASE) if v >= PF else v
    nummods = u32(P+0x10); numfiles = u32(P+0x30); toc = P+0x54
    def nm(p):
        o = mp(p); e = d.find(b'\x00', o); return d[o:e].decode('latin1','replace')
    mods = []
    for i in range(nummods):
        e = toc + i*0x20
        mods.append(dict(name=nm(u32(e+0x10)), size=u32(e+0x0c),
                         e32=u32(e+0x14), o32=u32(e+0x18), load=u32(e+0x1c)))
    filesTOC = toc + nummods*0x20
    files = []
    for i in range(numfiles):
        e = filesTOC + i*0x1c
        real = u32(e+0x0c); comp = u32(e+0x10); loadoff = u32(e+0x18)
        files.append(dict(name=nm(u32(e+0x14)), real=real, comp=comp,
                          loadoff=loadoff, foff=mp(loadoff),
                          stored=(comp if comp else real),
                          compressed=(comp != 0 and comp != real)))
    return dict(data=d, nummods=nummods, numfiles=numfiles,
                filesTOC=filesTOC, mods=mods, files=files)

if __name__ == '__main__':
    r = parse(sys.argv[1])
    print(f"{r['nummods']} modules, {r['numfiles']} files, filesTOC@0x{r['filesTOC']:x}")
    want = sys.argv[2:] or ['default.hv', 'boot.hv', 'user.hv']
    for f in r['files']:
        if f['name'] in want or '*' in want:
            tag = 'COMPRESSED' if f['compressed'] else 'raw'
            print(f"  {f['name']:28} real={f['real']:8} comp={f['comp']:8} {tag:11} @0x{f['foff']:x}")
