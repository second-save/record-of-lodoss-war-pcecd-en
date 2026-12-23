"""Raw 2352-byte Mode 1 track <-> 2048-byte user data, with EDC/ECC regenerated for changed sectors."""
PRE=224  # pregap sectors stored at the start of the data track files (INDEX 01 00:02:74)
_edc=[0]*256
for i in range(256):
    e=i
    for _ in range(8): e=(e>>1)^(0xD8018001 if e&1 else 0)
    _edc[i]=e
_f=[0]*256; _b=[0]*256
for i in range(256):
    j=(i<<1)^(0x11D if i&0x80 else 0); _f[i]=j; _b[i^j]=i
def _ecc(s,major,minor,mult,inc,dst):
    size=major*minor
    for mj in range(major):
        idx=(mj>>1)*mult+(mj&1); a=b=0
        for _ in range(minor):
            t=s[12+idx]; idx+=inc
            if idx>=size: idx-=size
            a^=t; b^=t; a=_f[a]
        a=_b[_f[a]^b]; s[dst+mj]=a; s[dst+major+mj]=a^b
def fix(s):
    """recompute EDC and ECC of one Mode 1 sector (bytearray, 2352)"""
    e=0
    for x in s[:2064]: e=(e>>8)^_edc[(e^x)&0xFF]
    s[2064:2068]=e.to_bytes(4,'little'); s[2068:2076]=bytes(8)
    _ecc(s,86,24,2,86,2076); _ecc(s,52,43,86,88,2076+172)
def read_iso(path):
    d=open(path,'rb').read()
    return b''.join(d[i*2352+16:i*2352+2064] for i in range(PRE,len(d)//2352))
def write_track(src,dst,iso):
    """copy track file src to dst with the user data of iso; returns the number of sectors changed"""
    d=bytearray(open(src,'rb').read()); n=0
    for i in range(min(len(iso)//2048,len(d)//2352-PRE)):
        o=(i+PRE)*2352; new=iso[i*2048:i*2048+2048]
        if d[o+16:o+2064]!=new:
            s=d[o:o+2352]; s[16:2064]=new; fix(s); d[o:o+2352]=s; n+=1
    open(dst,'wb').write(d); return n
if __name__=='__main__':  # self-check: recomputing an original sector must reproduce it
    import sys
    d=open(sys.argv[1],'rb').read(); bad=0
    for i in (PRE,PRE+1,PRE+500,PRE+9000):
        s=bytearray(d[i*2352:i*2352+2352]); o=bytes(s); fix(s); bad+=bytes(s)!=o
    print('EDC/ECC self-check:', 'ok' if not bad else f'{bad} sectors differ')
