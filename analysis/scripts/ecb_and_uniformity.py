import numpy as np
p="firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu"
d=np.fromfile(p,dtype=np.uint8); n=len(d)
print("size:",n,"  /16=",n/16,"  /8=",n/8)
# byte uniformity
c=np.bincount(d,minlength=256); print("byte count min/mean/max:",c.min(),int(c.mean()),c.max())
# ECB test: repeated aligned 16-byte blocks
for bs in (16,8):
    nb=n//bs
    blocks=d[:nb*bs].reshape(nb,bs)
    view=np.ascontiguousarray(blocks).view([('',np.uint8)]*bs).ravel()
    uniq=np.unique(view)
    print(f"{bs}-byte blocks: total={nb} unique={len(uniq)} repeats={nb-len(uniq)}")
# first-256 vs rest entropy to detect any plaintext header
def ent(a):
    cc=np.bincount(a,minlength=256).astype(float); pp=cc[cc>0]/len(a); 
    return -(pp*np.log2(pp)).sum()
print("entropy first256:",round(ent(d[:256]),3)," rest:",round(ent(d[256:]),3))
