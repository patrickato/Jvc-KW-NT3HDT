#!/usr/bin/env python3
# package_sd.py - build the complete flashable SD-card contents for the network PoC.
# Output layout (copy ALL of it to the SD root, card mounts as \SD):
#   <out>/S_V1_0_028_1300_forNT3HDT/...   (the firmware update, NaviNk.nfu patched)
#   <out>/ax88772.dll                     (the detect client, loaded from \SD at runtime)
# Flash: insert card -> boot -> OK to update. After it reboots, the SAME card's
# \SD\ax88772.dll is what Detect\400 loads when any USB device is plugged.
import sys, os, re, shutil
sys.path.insert(0,'/home/claude/navink-work')
import nfu_inject as NI

REPO='/home/claude/jvc-kw-nt3hdt'
PKG='S_V1_0_028_1300_forNT3HDT'
SRC=f'{REPO}/firmware/{PKG}'
NK_REL=f'{PKG}/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu'

def set_sumlist(path, newsum):
    raw=bytearray(open(path,'rb').read())
    sep=' : '.encode('utf-16-le'); i=raw.find(sep); j=i+len(sep); k=j
    while k+1<len(raw) and chr(raw[k]).isdigit() and raw[k+1]==0: k+=2
    out=bytes(raw[:j])+str(newsum).encode('utf-16-le')+bytes(raw[k:])
    open(path,'wb').write(out)

def main(out, dll_file):
    if os.path.exists(out): shutil.rmtree(out)
    shutil.copytree(SRC, f'{out}/{PKG}')
    # inject into NaviNk
    nk=f'{out}/{NK_REL}'
    data=open(nk,'rb').read()
    newnfu, sb = NI.inject_nfu(data)
    open(nk,'wb').write(newnfu)
    # fix the NK folder SumList.ini
    sl=os.path.join(os.path.dirname(nk),'SumList.ini')
    set_sumlist(sl, sb)
    # place the detect DLL at the SD root
    dst=f'{out}/ax88772.dll'
    if dll_file and os.path.exists(dll_file): shutil.copy(dll_file,dst); note='(real DLL)'
    else: open(dst,'wb').write(b'PLACEHOLDER - replace with eVC4-built ax88772.dll\n'); note='(PLACEHOLDER)'
    # verify the injected image
    kids=NI.verify(newnfu,None,None)
    print(f"SD card built at: {out}")
    print(f"  {PKG}/ ... NaviNk.nfu patched; NK SumList.ini -> {sb}")
    print(f"  ax88772.dll at root {note}")
    print("  Detect list in the patched image:")
    for name,vs in kids: print(f"     {name}: {vs}")
    ok=any(n=='400' and vs.get('Entry')=='DetectUSBEthernet' for n,vs in kids)
    print("RESULT:", "FLASHABLE SD READY (drop in the real DLL to finish)" if ok else "FAILED")

if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else '/home/claude/sd_card'
    dll=sys.argv[2] if len(sys.argv)>2 else None
    main(out, dll)
