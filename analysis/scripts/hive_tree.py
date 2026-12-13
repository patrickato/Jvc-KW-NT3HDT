#!/usr/bin/env python3
# Walk the parsed CE hive into a key/value tree and dump selected branches.
import sys, struct, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hv_edit

def ref(x):
    if x==0xffffffff: return None
    if x & 0x20000000: return x & 0x0fffffff
    return None

def u32(b,o): return struct.unpack_from('<I',b,o)[0]
def u16(b,o): return struct.unpack_from('<H',b,o)[0]

TYPES={1:'SZ',2:'EXPAND_SZ',3:'BIN',4:'DWORD',7:'MULTI_SZ',6:'LINK',11:'QWORD'}

def parse_key(body):
    nextsib=ref(u32(body,0)); firstchild=ref(u32(body,4)); firstval=ref(u32(body,8))
    namlen=body[12]
    name=body[16:16+namlen*2].decode('utf-16le','replace')
    return nextsib,firstchild,firstval,name

def parse_val(body):
    nextval=ref(u32(body,0)); vtype=u16(body,4); binsize=u16(body,6); namelen=u16(body,8)
    name=body[10:10+namelen*2].decode('utf-16le','replace')
    data=body[10+namelen*2:10+namelen*2+binsize]
    return nextval,vtype,name,data

def fmtval(vtype,data):
    if vtype in (1,2):
        try: return '"%s"'%data.decode('utf-16le').rstrip('\x00')
        except: return data.hex()
    if vtype==4 and len(data)>=4: return 'dword:%08x'%u32(data,0)
    if vtype==7:
        try: return 'multi:'+repr(data.decode('utf-16le').rstrip('\x00').split('\x00'))
        except: return data.hex()
    return 'bin['+str(len(data))+']:'+data[:24].hex()

d=open(sys.argv[1],'rb').read()
h=hv_edit.parse(d)
keys={}; vals={}
for it in h['items']:
    if it.typ==0xc:
        try: keys[it.idx]=parse_key(it.body)
        except Exception as e: pass
    elif it.typ==0xd:
        try: vals[it.idx]=parse_val(it.body)
        except Exception as e: pass

# children (key) chain + value chain
def key_children(kidx):
    _,fc,_,_=keys[kidx]; out=[]; c=fc
    seen=set()
    while c is not None and c in keys and c not in seen:
        seen.add(c); out.append(c)
        c=keys[c][0]  # nextsibling
    return out
def key_values(kidx):
    _,_,fv,_=keys[kidx]; out=[]; v=fv; seen=set()
    while v is not None and v in vals and v not in seen:
        seen.add(v); out.append(v)
        v=vals[v][0]
    return out

# build parent set to find roots
child_of={}
for k in keys:
    for c in key_children(k): child_of[c]=k
roots=[k for k in keys if k not in child_of]

INTEREST=('usb','detect','ndis','comm','driver','builtin','hcd','ehci','ohci','tcpip','net','ppp','ppt','ras','ax887','ne2000','asix','winsock')
def interesting(path):
    pl=path.lower(); return any(w in pl for w in INTEREST)

lines=[]
def walk(kidx,path,depth,force=False):
    name=keys[kidx][3]
    full=path+'\\'+name if path else name
    show=force or interesting(full)
    kids=key_children(kidx); vs=key_values(kidx)
    if show:
        lines.append('  '*depth+'['+full+']')
        for vi in vs:
            _,vt,vn,data=vals[vi]
            lines.append('  '*depth+'   %-18s = %s %s'%(vn or '(default)',TYPES.get(vt,str(vt)),fmtval(vt,data)))
    for c in kids:
        walk(c,full,depth+1 if show else depth, force=show and depth<8)

for r in roots:
    walk(r,'',0)

print('\n'.join(lines))
print('\n==== totals: %d keys, %d values, roots=%d ===='%(len(keys),len(vals),len(roots)))
