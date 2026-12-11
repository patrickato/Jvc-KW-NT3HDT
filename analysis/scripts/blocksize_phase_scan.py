import numpy as np
p="firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu"
d=np.fromfile(p,dtype=np.uint8); n=len(d)
def reps(data,bs,phase):
    a=data[phase:]
    nb=len(a)//bs
    B=np.ascontiguousarray(a[:nb*bs].reshape(nb,bs)).view([('',np.uint8)]*bs).ravel()
    u=len(np.unique(B))
    return nb-u
print("block size 16 — repeats by start phase (ECB => big only at the true alignment):")
print("  "+"  ".join(f"p{ph}:{reps(d,16,ph)}" for ph in range(16)))
print("block size 8  — repeats by start phase:")
print("  "+"  ".join(f"p{ph}:{reps(d,8,ph)}" for ph in range(8)))
print(f"\nsize mod 16 = {n%16}  (trailing bytes beyond last full 16B block)")
print("first 16 bytes:",d[:16].tobytes().hex())
print("last 16 bytes :",d[-16:].tobytes().hex())
