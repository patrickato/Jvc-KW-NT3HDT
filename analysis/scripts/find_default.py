import struct,datetime
NKP='/home/claude/jvc-kw-nt3hdt/firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu'
d=open(NKP,'rb').read(); n=len(d)
def find_all(pat):
    out=[]; i=d.find(pat)
    while i>=0 and len(out)<40: out.append(i); i=d.find(pat,i+1)
    return out
# SYSTEMTIME word patterns (year,month[,dow],day)
pats={
 "SYSTEMTIME 2009-01-01 (D9 07 01 00 .. 01 00)": bytes.fromhex('D907010004000100'),
 "SYSTEMTIME 2009-01 (D9 07 01 00)": bytes.fromhex('D9070100'),
 "SYSTEMTIME 2008-12-31 (D8 07 0C 00 .. 1F 00)": bytes.fromhex('D8070C00'),
 "year 2009 word (D9 07)": bytes.fromhex('D907'),
 "year 2008 word (D8 07)": bytes.fromhex('D807'),
}
# time_t / FILETIME for 2009-01-01 00:00:00 UTC and 2008-12-31
for label,dt in [("2009-01-01",datetime.datetime(2009,1,1)),("2008-12-31",datetime.datetime(2008,12,31)),
                 ("2009-01-01 19:00EST=00:00UTC same",datetime.datetime(2009,1,1))]:
    tt=int((dt-datetime.datetime(1970,1,1)).total_seconds())
    ft=(tt+11644473600)*10_000_000
    pats[f"time_t {label} ({tt:#x})"]=struct.pack('<I',tt)
    pats[f"FILETIME {label} ({ft:#x})"]=struct.pack('<Q',ft)
for label,pat in pats.items():
    hits=find_all(pat)
    if hits:
        print(f"{label}: {len(hits)} hit(s) @ "+", ".join(hex(x) for x in hits[:12]))
    else:
        print(f"{label}: (none)")
