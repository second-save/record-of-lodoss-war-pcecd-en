"""leftover.py ISO: list the Japanese text still present in the program chunks of a (patched) image."""
import sys,re,hashlib,collections
from lod import *
def show(b):
    i=0; out=''
    while i<len(b):
        c=b[i]
        if (0x81<=c<=0x9f or 0xe0<=c<=0xea) and i+1<len(b):
            try: out+=b[i:i+2].decode('sjis'); i+=2; continue
            except UnicodeDecodeError: pass
        out+=chr(c) if 0x20<=c<0x7f else '<%02x>'%c; i+=1
    return out
def runs(iso,skip=()):
    seen=set(); u=collections.Counter(); ctx={}
    for n,lba,e in files(iso):
        for ci,(t,off,size) in enumerate(e):
            blk=iso[lba*2048+off:lba*2048+off+size]; h=hashlib.md5(blk).digest()
            if t!=8 or h in seen or n in skip: continue
            seen.add(h)
            for m in re.finditer(rb'(?:[\x81-\x84\x88-\x98][\x40-\xfc]){2,}',blk):
                try: tx=m.group().decode('sjis')
                except UnicodeDecodeError: continue
                kana=sum('\u3040'<=c<='\u30ff' for c in tx)
                if kana*3<len(tx) or kana==len(tx) and len(set(tx))<3: continue
                u[tx]+=1; ctx.setdefault(tx,(n,ci,show(blk[max(0,m.start()-8):m.end()+8])))
    return u,ctx
if __name__=='__main__':
    u,ctx=runs(open(sys.argv[1],'rb').read())
    for tx,c in sorted(u.items()): print(c,ctx[tx])
