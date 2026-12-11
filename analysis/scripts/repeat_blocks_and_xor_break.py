import numpy as np
p="firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu"
d=np.fromfile(p,dtype=np.uint8); n=len(d)
# top repeated 16-byte blocks
bs=16; nb=n//bs
B=d[:nb*bs].reshape(nb,bs)
v=np.ascontiguousarray(B).view([('',np.uint8)]*bs).ravel()
u,cnt=np.unique(v,return_counts=True)
order=np.argsort(cnt)[::-1]
print("top 8 most-frequent 16-byte blocks (count):")
for i in order[:8]:
    blk=np.frombuffer(u[i].tobytes(),dtype=np.uint8)
    print(f"  {cnt[i]:6d}  "+blk.tobytes().hex())
print("distinct blocks:",len(u)," singletons:",int((cnt==1).sum()))
# autocorrelation: fraction equal at shift s
print("\nshift : match-fraction (spikes => repeating-key period)")
best=[]
for s in range(1,49):
    f=float(np.mean(d[:-s]==d[s:]))
    best.append((f,s))
    mark="  <==" if f>0.08 else ""
    if s<=20 or f>0.08: print(f"  {s:3d} : {f:.4f}{mark}")
# try repeating-XOR break with the single modal block as 16-byte key
key=np.frombuffer(u[order[0]].tobytes(),dtype=np.uint8)
dec=d ^ np.tile(key,n//16+1)[:n]
def ent(a):
    c=np.bincount(a,minlength=256).astype(float);pp=c[c>0]/len(a);return -(pp*np.log2(pp)).sum()
printable=float(np.mean((dec>=32)&(dec<127)))
print(f"\nXOR-with-modal-key => entropy={ent(dec):.3f}  zero%={100*float(np.mean(dec==0)):.1f}  printable%={100*printable:.1f}")
print("decoded head:",dec[:48].tobytes())
print("contains 'MZ':", b'MZ' in dec[:4096].tobytes(), " 'DOS mode':", b'cannot be run in DOS mode' in dec.tobytes()[:200000])
