import sys
targets={"MainFw":90,"NaviNk":245,"HDRFw":120}
files={
 "MainFw":"firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu",
 "NaviNk":"firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu",
 "HDRFw":"firmware/S_V1_0_028_1300_forNT3HDT/HDR_VC0004.000/HDRFw_C0004.000.hfu",
}
def crc8(data,poly):
    c=0
    for b in data:
        c^=b
        for _ in range(8):
            c=((c<<1)^poly)&0xff if c&0x80 else (c<<1)&0xff
    return c
for name,path in files.items():
    d=open(path,'rb').read()
    s=sum(d)
    x=0
    for b in d: x^=b
    cands={
     "sum&0xFF":s&0xff,
     "2scomp(256-sum)":(256-(s&0xff))&0xff,
     "sum%255":s%255,
     "XOR":x,
     "CRC8-0x07":crc8(d,0x07),
     "CRC8-0x31":crc8(d,0x31),
     "CRC8-0x1D":crc8(d,0x1d),
    }
    t=targets[name]
    hit=[k for k,v in cands.items() if v==t]
    print(f"{name}: target={t}  "+"  ".join(f"{k}={v}" for k,v in cands.items())+f"   MATCH={hit}")
