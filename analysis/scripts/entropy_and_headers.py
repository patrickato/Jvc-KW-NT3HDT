import numpy as np, math
files=[
 ("MainFw","firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu"),
 ("NaviNk","firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu"),
 ("HDRFw","firmware/S_V1_0_028_1300_forNT3HDT/HDR_VC0004.000/HDRFw_C0004.000.hfu"),
]
def hx(b): return ' '.join(f'{x:02x}' for x in b)
def asc(b): return ''.join(chr(x) if 32<=x<127 else '.' for x in b)
for name,path in files:
    d=np.fromfile(path,dtype=np.uint8)
    n=len(d)
    cnt=np.bincount(d,minlength=256).astype(float)
    p=cnt[cnt>0]/n
    ent=-(p*np.log2(p)).sum()
    printable=int(((d>=32)&(d<127)).sum())
    head=d[:64].tobytes(); tail=d[-32:].tobytes()
    print(f"===== {name}  {n} bytes =====")
    print(f"entropy={ent:.3f} bits/byte   printable={100*printable/n:.1f}%   sum%256={int(d.sum())%256}")
    print("head hex :",hx(head[:32]))
    print("head asc :",asc(head[:32]))
    print("head hex2:",hx(head[32:64]))
    print("head asc2:",asc(head[32:64]))
    print("tail hex :",hx(tail))
    print("tail asc :",asc(tail))
    # entropy across 16 equal chunks to spot a plaintext header on an otherwise-packed file
    k=16; cs=n//k
    segs=[]
    for i in range(k):
        seg=d[i*cs:(i+1)*cs] if i<k-1 else d[i*cs:]
        c=np.bincount(seg,minlength=256).astype(float); pp=c[c>0]/len(seg)
        segs.append(f"{-(pp*np.log2(pp)).sum():.2f}")
    print("seg entropy:"," ".join(segs))
    print()
