"""Shared helpers: slot archive parsing and string finding for the Lodoss PCE CD games."""
import re,struct
def slots(a,first=12):
    """yield (lba, entries) for each 32-sector slot whose header looks like a chunk table: entries = [(type, off, size)]"""
    for lba in range(first,len(a)//2048,32):
        h=a[lba*2048:lba*2048+256]; ents=[]
        for i in range(16):
            t,off,size=struct.unpack_from('<BHH',h,i*16)
            if t==0: break
            ents.append((t,off,size))
        if ents and ents[0][1]==0x100 and all(t<10 and off>=0x100 and not any(h[i*16+5:i*16+16]) for i,(t,off,size) in enumerate(ents)): yield lba,ents
SJ=rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\xfc]|[\x0a-\x11\x20-\x7e\xa1-\xdf])'
def strings(blk):
    """zero-terminated strings holding at least 2 double-byte characters, mostly kana/kanji: (offset, bytes)"""
    out=[]
    for m in re.finditer(rb'(?:'+SJ+rb'){2,}\x00',blk):
        s=m.group()[:-1]
        try: t=s.decode('sjis')
        except UnicodeDecodeError: continue
        k=sum(1 for c in t if '\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' or c in '！？。、「」・…ー　'  or '\uff10'<=c<='\uff5a')
        if k>=2 and k*2>=len(t)-t.count('\r')-2: out.append((m.start(),s))
    return out
NFILES=560; FILE0=524; LEN_TABLE=0x1000+0x4800
def files(a):
    """yield (n, lba, [(type, off, size)]) for the files with a chunk table"""
    for n in range(NFILES):
        lba=FILE0+32*n; h=a[lba*2048:lba*2048+256]; ents=[]
        for i in range(16):
            t,off,size=struct.unpack_from('<BHH',h,i*16)
            if not 1<=t<=9: break
            ents.append((t,off,size))
        if ents and ents[0][1]==0x100: yield n,lba,ents
