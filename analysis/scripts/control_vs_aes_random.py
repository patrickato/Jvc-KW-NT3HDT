import numpy as np, os
def reps16(d):
    nb=len(d)//16
    B=np.ascontiguousarray(d[:nb*16].reshape(nb,16)).view([('',np.uint8)]*16).ravel()
    return nb, nb-len(np.unique(B))
paths={
 "MainFw(enc?)":"firmware/S_V1_0_028_1300_forNT3HDT/MAIN_V1_0_024_1300/MainFw_1.0.024.1300.mfu",
 "NaviNk(clear)":"firmware/S_V1_0_028_1300_forNT3HDT/NK_V1_0_024_1300/NaviNk_1.0.024.1300.nfu",
}
for name,p in paths.items():
    d=np.fromfile(p,dtype=np.uint8)
    nb,r=reps16(d[:570524] if len(d)>570524 else d)
    print(f"{name:16s}: blocks={nb} repeated16={r}")
# controls
r_rand=reps16(np.frombuffer(os.urandom(570524),dtype=np.uint8))
print(f"{'os.urandom':16s}: blocks={r_rand[0]} repeated16={r_rand[1]}")
# AES-ECB and AES-CTR controls on a realistic plaintext (zeros+code-like) 
try:
    from Crypto.Cipher import AES
    pt=bytes(np.random.randint(0,256,570512,dtype=np.uint8).tobytes())
    k=os.urandom(16)
    ecb=np.frombuffer(AES.new(k,AES.MODE_ECB).encrypt(pt),dtype=np.uint8)
    ctr=np.frombuffer(AES.new(k,AES.MODE_CTR,nonce=b'').encrypt(pt),dtype=np.uint8)
    print(f"{'AES-ECB(random pt)':16s}: repeated16={reps16(ecb)[1]}")
    print(f"{'AES-CTR(random pt)':16s}: repeated16={reps16(ctr)[1]}")
except Exception as e:
    print("pycryptodome not available:",e)
