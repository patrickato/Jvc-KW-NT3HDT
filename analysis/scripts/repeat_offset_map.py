import numpy as np
p="firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu"
d=np.fromfile(p,dtype=np.uint8); n=len(d); raw=d.tobytes()
# most common 16-byte aligned block
nb=n//16
B=np.ascontiguousarray(d[:nb*16].reshape(nb,16)).view([('',np.uint8)]*16).ravel()
u,cnt=np.unique(B,return_counts=True); top=u[np.argmax(cnt)].tobytes()
print("top block:",top.hex(),"count(aligned)=",cnt.max())
# find ALL occurrences as substring (any alignment)
offs=[]; i=raw.find(top)
while i!=-1 and len(offs)<40:
    offs.append(i); i=raw.find(top,i+1)
print("first offsets:",offs[:20])
gaps=[offs[j+1]-offs[j] for j in range(len(offs)-1)]
print("gaps:",gaps[:19])
import collections
print("gap histogram:",collections.Counter(gaps).most_common(6))
# how long does the repeated run extend around first two occurrences?
a,b=offs[0],offs[1]
L=0
while a+L<n and b+L<n and raw[a+L]==raw[b+L]: L+=1
print(f"match length between occ0({a}) and occ1({b}): {L} bytes")
# does the file look like 2 halves or interleave? compare block-presence
