import re
"""Put the English script into the program chunks: strings are re-laid out inside the space the Japanese strings used,
and every reference we understand (bytecode immediates, pointer tables, native loads) is repointed."""
import json,re,collections,hashlib
from lod import *
TAG=re.compile(r'(<p>|<w>|<c>|<n>|<h>|<[0-9a-f]{2}>|\n)')
CODE={'<w>':b'\x0b','<c>':b'\x0c','<n>':b'\x10','<h>':b'\x11','\n':b'\x0d','<p>':b'\x00\x1b'}
def is_hw(jp): return not re.search('[\u3000-\u30ff\u4e00-\u9fff\uff01-\uff5e]',jp)
COLOUR={'<n>','<h>'}|{'<%02x>'%i for i in range(1,11)}
FIX=str.maketrans({';':',','=':':','*':'','#':''})     # not in the 6-pixel font
def encode(en,jp):
    """English text with tags -> bytes for the game's printer (the patched printer wraps words itself)"""
    one=lambda p: CODE.get(p) or bytes([int(p[1:3],16)])
    if is_hw(jp): return b''.join(one(p) if TAG.fullmatch(p) else p.encode('ascii') for p in TAG.split(en) if p)
    t=[p if TAG.fullmatch(p) else p.translate(FIX) for p in TAG.split(en)]      # text, tag, text, ... (text may be empty)
    for i in range(0,len(t),2):
        if i+2<len(t) and t[i+1] in COLOUR:      # keep the text in whole cells across a colour change
            n=len(t[i])-len(t[i].rstrip(' ')); t[i+2]=' '*n+t[i+2]; t[i]=t[i][:len(t[i])-n]
            if len(t[i])&1 and t[i+2]: t[i]+=t[i+2][0] if t[i+2][0]!=' ' else ''; t[i+2]=t[i+2][1:]
        elif len(t[i])&1 and (i+1==len(t) or t[i+1]!='<w>'): t[i]+=' '      # the plain printer has no single-character cells
    return b''.join(one(p) if i&1 else p.encode('ascii') for i,p in enumerate(t))
def layout(blk,base,strings,tr,report):
    """-> patched chunk bytes, bytes that found no room, free bytes left"""
    out=bytearray(blk); free=[]; grow=[]; placed={}
    def put(off,e): out[off:off+len(e)+1]=e+b'\0'
    for s in strings:
        if s['jp'] not in tr: continue
        e=encode(tr[s['jp']],s['jp']); cap=s['len']
        if s['kind']=='movable': grow.append((s,e)); free.append([s['off'],s['off']+cap+1]); continue      # all movable strings are pooled
        if len(e)>cap:
            report.append(('pinned too long',s['jp'],e.decode('ascii','replace'),len(e)-cap)); e=e[:cap]
        if s['kind']=='pinned:no-ref': e=e+b' '*(cap-len(e)) if b'\0' not in e else e   # same length: these may be walked or indexed
        else: free.append([s['off']+len(e)+1,s['off']+cap+1])
        put(s['off'],e)
    free.sort(); merged=[]
    for a,b in free:
        if merged and a<=merged[-1][1]: merged[-1][1]=max(merged[-1][1],b)
        elif b>a: merged.append([a,b])
    for a,b in merged: out[a:b]=bytes(b-a)      # no stale text left behind
    short=0
    for s,e in sorted(grow,key=lambda x:-len(x[1])):
        if e not in placed:
            tail=next((o+len(k)-len(e) for k,o in placed.items() if k.endswith(e)),None)     # share the end of a longer string
            need=len(e)+1; slot=min((f for f in merged if f[1]-f[0]>=need),key=lambda f:f[1]-f[0],default=None)
            if tail is not None: placed[e]=tail
            elif slot is None:
                short+=need; report.append(('no room',s['jp'],e.decode('ascii','replace'),need)); continue
            else: placed[e]=slot[0]; put(slot[0],e); slot[0]+=need
        ad=base+placed[e]
        for p,kind in s['refs']:
            if kind in ('imm','table'): out[p]=ad&255; out[p+1]=ad>>8
            elif kind=='nat5a': out[p+1]=ad&255; out[p+5]=ad>>8
            elif kind=='natax': out[p+1]=ad&255; out[p+3]=ad>>8
    return bytes(out),short,sum(b-a for a,b in merged)
def key(jp): return hashlib.sha1(jp.encode()).hexdigest()[:12]      # the script file names strings by a hash of the original
def apply(iso,chunks,script):
    """chunks: extract.chunks(iso); script: {key(japanese): english}; patches iso (bytearray) in place; returns the report"""
    F={n:(lba,ents) for n,lba,ents in files(iso)}; report=[]; stats=collections.Counter()
    tr={s['jp']:script[key(s['jp'])] for c in chunks for s in c['strings'] if script.get(key(s['jp'])) is not None}
    for c in chunks:
        n,ci=c['where'][0]; lba,ents=F[n]; t,off,size=ents[ci]; blk=bytes(iso[lba*2048+off:lba*2048+off+size])
        rep=[]; new,short,left=layout(blk,c['base'],c['strings'],tr,rep)
        stats['chunks']+=1; stats['short']+=bool(short); stats['free left']+=left
        report+=[(c['id'],c['where'][0])+r for r in rep]
        for n,ci in c['where']:
            lba,ents=F[n]; t,off,size=ents[ci]; assert bytes(iso[lba*2048+off:lba*2048+off+size])==blk
            iso[lba*2048+off:lba*2048+off+size]=new
    return report,stats
SHORT={'10815e':'\x10/ ','814011':': \x11','82cd':': ','82cd0d':':\r','82c60d':':\r','82c90d':':\r','93c5':'Ps','8b43':'KO','9683':'Pa','9561':'Si','8c928d4e':'Fine','817b8250':'+1','817b8251':'+2','817c8250':'-1','8140':'  ','8e52':'Mt','90af':'St','8c8e':'Mo','9580':'Ax','894a':'Rn','898a':'Fi','8a43':'Se','89d4':'Fl','837d837182b582c482c882a2':'No paralysis','826b826f89f1959c82cc954b977682cd82c882a2':'LP is already full'}    # strings too short for the extractor, by their Shift-JIS bytes
def short(iso,chunks):
    """second pass over the program chunks: whole zero-delimited strings of SHORT, replaced in place (never longer)"""
    F={n:(lba,ents) for n,lba,ents in files(iso)}; n=0
    pat=re.compile(b'(?:(?<=\x00)|(?=\x81\x40\x11))('+b'|'.join(sorted((re.escape(bytes.fromhex(k)) for k in SHORT),key=len,reverse=True))+b')(?=\x00)')
    for c in chunks:
        for f,ci in c['where']:
            lba,ents=F[f]; t,off,size=ents[ci]; o=lba*2048+off; blk=bytes(iso[o:o+size])
            for m in pat.finditer(blk):
                w=c['base']+m.start(); en=SHORT[m.group().hex()].encode(); assert len(en)<=len(m.group())
                if len(m.group())<8 and bytes([w&255,w>>8]) not in blk: continue       # short ones only where something points at them
                iso[o+m.start():o+m.end()]=en.ljust(len(m.group()),b'\0'); n+=1
    return n
if __name__=='__main__':   # self-check of the encoder
    assert encode('Parn','パーン')==b'Parn' and encode('Dagger','ﾀﾞｶﾞｰ')==b'Dagger'
    assert encode('<h>abc<n> def','<h>あ<n>い')==b'\x11abc\x10def ',encode('<h>abc<n> def','<h>あ<n>い')
    assert encode("<h>Etoh<n>'s Lv <h>5<n>!",'あ')==b"\x11Etoh\x10's Lv\x115!\x10"
    assert encode('a<p>b\nc; d','あ<p>い')==b'a \x00\x1bb \rc, d'
    print('ok')
