#!/usr/bin/env python3
# Safety-net repacker for KW-NT3HDT firmware components.
# Integrity = sum(all bytes) & 0xFF, stored in each folder's SumList.ini (UTF-16LE).
# No crypto, no signatures. This tool: verifies pristine images, and rewrites a
# component's SumList.ini after you modify it -- preserving the exact byte format.
import sys, os, re, hashlib, glob, shutil

ROOT = "firmware/S_V1_0_028_1300_forNT3HDT"
COMPONENTS = {
    "MainFw": f"{ROOT}/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu",
    "NaviNk": f"{ROOT}/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu",
    "HDRFw":  f"{ROOT}/HDR_VC0004.000/HDRFw_C0004.000.hfu",
}
checksum = lambda b: sum(b) & 0xFF

def sumlist_path(component_file):
    return os.path.join(os.path.dirname(component_file), "SumList.ini")

def read_stored_sum(sumlist_file):
    raw = open(sumlist_file, "rb").read()
    txt = raw.decode("utf-16")                      # handles BOM
    m = re.search(r":\s*(\d+)", txt)
    return int(m.group(1)), raw

def write_sumlist(sumlist_file, new_sum):
    """Byte-level rewrite: replace only the UTF-16LE digits after ' : '. Everything
    else (BOM, filename, spacing, line endings) is preserved byte-for-byte."""
    raw = bytearray(open(sumlist_file, "rb").read())
    sep = " : ".encode("utf-16-le")                 # 20 00 3a 00 20 00
    i = raw.find(sep)
    if i < 0:
        raise RuntimeError("separator ' : ' not found in SumList.ini")
    j = i + len(sep)
    k = j
    while k + 1 < len(raw) and chr(raw[k]).isdigit() and raw[k+1] == 0:  # ASCII digit in UTF-16LE
        k += 2
    new_digits = str(new_sum).encode("utf-16-le")
    out = bytes(raw[:j]) + new_digits + bytes(raw[k:])
    open(sumlist_file, "wb").write(out)
    return out

def cmd_verify():
    manifest = {}
    if os.path.exists("firmware/SHA256SUMS.txt"):
        for line in open("firmware/SHA256SUMS.txt"):
            line = line.strip()
            if not line: continue
            h, _, name = line.partition("  ")
            manifest[os.path.basename(name.strip())] = h
    ok = True
    for name, path in COMPONENTS.items():
        data = open(path, "rb").read()
        calc = checksum(data)
        stored, _ = read_stored_sum(sumlist_path(path))
        sha = hashlib.sha256(data).hexdigest()
        want = manifest.get(os.path.basename(path))
        sha_ok = (want is None) or (sha == want)
        good = (calc == stored) and sha_ok
        ok = ok and good
        print(f"{name:7} sum&0xFF={calc:3} stored={stored:3} {'OK' if calc==stored else 'MISMATCH'}"
              f"  sha256 {'pristine' if sha_ok else 'CHANGED'}  size={len(data)}")
    print("VERIFY:", "ALL GOOD" if ok else "PROBLEM")
    return ok

def cmd_repack(component_file):
    data = open(component_file, "rb").read()
    new = checksum(data)
    sl = sumlist_path(component_file)
    old, _ = read_stored_sum(sl)
    write_sumlist(sl, new)
    print(f"repacked {os.path.basename(component_file)}: sum {old} -> {new}, SumList.ini updated")

def cmd_selftest():
    import tempfile
    print("== no-op round-trip (must reproduce SumList.ini byte-for-byte) ==")
    allok = True
    for name, path in COMPONENTS.items():
        sl = sumlist_path(path)
        orig = open(sl, "rb").read()
        stored, _ = read_stored_sum(sl)
        calc = checksum(open(path, "rb").read())
        rebuilt = write_sumlist(sl, calc)   # rewrite with the same (correct) value
        identical = (rebuilt == orig)
        open(sl, "wb").write(orig)          # restore original exactly
        allok = allok and identical and (calc == stored)
        print(f"  {name:7} rebuilt==original: {identical}  sum stays {calc} (stored {stored})")
    print("== modified round-trip (NaviNk, isolated temp copy) ==")
    with tempfile.TemporaryDirectory() as td:
        d = os.path.join(td, "NK"); os.makedirs(d)
        comp = os.path.join(d, "NaviNk_1.0.024.1300.nfu")
        shutil.copy(COMPONENTS["NaviNk"], comp)
        shutil.copy(sumlist_path(COMPONENTS["NaviNk"]), os.path.join(d, "SumList.ini"))
        before = checksum(open(comp, "rb").read())
        b = bytearray(open(comp, "rb").read()); b[0x240] ^= 0xFF   # flip one byte
        open(comp, "wb").write(b)
        after = checksum(open(comp, "rb").read())
        write_sumlist(os.path.join(d, "SumList.ini"), after)
        chk, _ = read_stored_sum(os.path.join(d, "SumList.ini"))
        print(f"  flipped 1 byte: sum {before} -> {after}; SumList now says {chk}; "
              f"consistent: {after == chk}")
    print("SELFTEST:", "PASS" if allok else "FAIL")
    return allok

if __name__ == "__main__":
    if len(sys.argv) == 1 or sys.argv[1] == "verify": cmd_verify()
    elif sys.argv[1] == "selftest": cmd_selftest()
    elif sys.argv[1] == "repack" and len(sys.argv) == 3: cmd_repack(sys.argv[2])
    else: print("usage: repack.py [verify|selftest|repack <component_file>]")
