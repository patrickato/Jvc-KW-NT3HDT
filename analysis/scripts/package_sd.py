#!/usr/bin/env python3
# package_sd.py - build flashable SD-card contents for the KW-NT3HDT.
#   build_card(out, build=NNN, inject=True/False, dll=path)
# Bumps the NK component build number (folder + file + SumList + UpdateVersionControl.ini)
# so the updater force-flashes regardless of the unit's current version, giving a clean
# flash/revert cycle. inject=True adds Detect\400 (+ DLL at \SD); inject=False = clean stock.
import sys, os, re, shutil
sys.path.insert(0,'/home/claude/navink-work')
import nfu_inject as NI

REPO='/home/claude/jvc-kw-nt3hdt'; PKG='S_V1_0_028_1300_forNT3HDT'
SRC=f'{REPO}/firmware/{PKG}'

def set_sumlist(path, fname, newsum):
    # SumList.ini is 'UTF-16LE: <fname> : <sum>' - rewrite filename + digits, keep format
    import struct
    txt=f"{fname} : {newsum}"
    # preserve BOM if present
    raw=open(path,'rb').read()
    bom=b'\xff\xfe' if raw[:2]==b'\xff\xfe' else b''
    open(path,'wb').write(bom+txt.encode('utf-16-le'))

def build_card(out, build=200, inject=True, dll=None):
    if os.path.exists(out): shutil.rmtree(out)
    shutil.copytree(SRC, f'{out}/{PKG}')
    b3=f'{build:03d}'
    nkdir_old=f'{out}/{PKG}/NK_V1_0_024_1300'; nkdir=f'{out}/{PKG}/NK_V1_0_{b3}_1300'
    os.rename(nkdir_old, nkdir)
    nfu_old=f'{nkdir}/NaviNk_1.0.024.1300.nfu'; nfu=f'{nkdir}/NaviNk_1.0.{b3}.1300.nfu'
    os.rename(nfu_old, nfu)
    data=open(nfu,'rb').read()
    if inject:
        data, sb = NI.inject_nfu(data)
    else:
        sb = sum(data)&0xFF
    open(nfu,'wb').write(data)
    set_sumlist(f'{nkdir}/SumList.ini', os.path.basename(nfu), sb)
    # UpdateVersionControl.ini (UTF-8): bump NK folder ref
    uvc=f'{out}/{PKG}/UpdateVersionControl.ini'
    t=open(uvc,'rb').read().decode('utf-8','replace').replace('NK_V1_0_024_1300', f'NK_V1_0_{b3}_1300')
    open(uvc,'wb').write(t.encode('utf-8'))
    note='stock (clean)'
    if inject:
        dst=f'{out}/ax88772.dll'
        if dll and os.path.exists(dll): shutil.copy(dll,dst); note='PoC+DLL'
        else: open(dst,'wb').write(b'PLACEHOLDER - replace with eVC4-built ax88772.dll\n'); note='PoC+DLL(placeholder)'
    kids=NI.verify(data,None,None) if inject else None
    print(f"[build {b3}] {out}  ({note})  NK sum={sb}")
    if kids:
        for name,vs in kids:
            if name=='400': print(f"   Detect\\400 -> {vs}")
    return out

if __name__=='__main__':
    base='/home/claude/cards'
    build_card(f'{base}/recovery_stock_v201', build=201, inject=False)          # clean-stock force-flash (undo)
    build_card(f'{base}/poc_v200', build=200, inject=True,
               dll=(sys.argv[1] if len(sys.argv)>1 else None))                  # the PoC
    print("\nBoth cards built under", base)
