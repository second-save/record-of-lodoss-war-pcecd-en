"""extract.py ISO OUT.json: find the text strings of every program chunk (type 8) and how each one is referenced.
A string is 'movable' when every place its address appears is a form we can rewrite (bytecode immediates, pointer tables)."""
import sys,json,hashlib,collections
from lod import *
LEAD=rb'[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]'
ONE=rb'[\x01-\x1a\x1c-\x7e\xa1-\xdf]'
CAND=re.compile(rb'(?:'+ONE+rb'|'+LEAD+rb'|\x00\x1b){2,}\x00')   # 00 1B = next page of the same message
TAGS={0x0d:'\n',0x0b:'<w>',0x0c:'<c>',0x10:'<n>',0x11:'<h>'}
def decode(s):
    out='';i=0
    while i<len(s):
        c=s[i]
        if c==0: out+='<p>'; i+=2
        elif c<0x20: out+=TAGS.get(c,'<%02x>'%c); i+=1
        elif c<0x80 or 0xa1<=c<=0xdf: out+=bytes([c]).decode('sjis'); i+=1
        else: out+=s[i:i+2].decode('sjis','replace'); i+=2
    return out
def islead(c): return 0x81<=c<=0x84 or 0x88<=c<=0x9f or 0xe0<=c<=0xea
def valid_starts(s):
    """byte offsets from which s decodes cleanly to its end"""
    n=len(s); ok=[False]*(n+2); ok[n]=True
    for i in range(n-1,-1,-1):
        c=s[i]
        if islead(c): ok[i]= i+1<n and (0x40<=s[i+1]<=0x7e or 0x80<=s[i+1]<=0xfc) and ok[i+2]
        elif c==0: ok[i]= i+1<n and s[i+1]==0x1b and ok[i+2]
        elif c<0x80 or 0xa1<=c<=0xdf: ok[i]=ok[i+1]
    return ok
def texty(t):
    """looks like Japanese text: mostly kana/kanji/full-width, or half-width kana"""
    body=re.sub(r'<[^>]*>|\n','',t)
    if '<p>' in t and not all(texty(x) for x in t.split('<p>')): return False
    if not body or '\ufffd' in body: return False
    j=sum(1 for c in body if '\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' or c in '！？。、「」『』・…ー　（）' or '\uff10'<=c<='\uff5a' or '\uff61'<=c<='\uff9f')
    k=sum(1 for c in body if '\u3040'<=c<='\u30ff' or '\uff66'<=c<='\uff9f' or '\uff10'<=c<='\uff5a')
    return j>=2 and j*10>=len(body)*7 and (k>=1 or j==len(body))
def chunk_strings(blk):
    """-> base, [dict(off,len,kind,refs,jp)]"""
    cands=[]
    for m in CAND.finditer(blk):
        o,s=m.start(),m.group()[:-1]; parts=s.split(b'\x00\x1b')
        if len(parts)>1 and not all(texty(decode(x)) for x in parts):      # 00 was a terminator and 1B is data
            for x in parts:
                if len(x)>=2: cands.append((o,x))
                o+=len(x)+2
        else: cands.append((o,s))
    if not cands: return None,[]
    def nrefs(b): return sum(1 for o,s in cands if any(b+o+x<0x10000 and bytes([0x30,(b+o+x)&255,(b+o+x)>>8]) in blk for x in range(min(len(s),8))))
    N=len(blk); W=lambda p: blk[p]|blk[p+1]<<8
    selfrefs=lambda b: sum(1 for o,s in cands for x in range(min(4,len(s)-2)) if W(o+x)==b+o+x+2)   # records: pointer to the text that follows it
    base=max((0x8000,0xC000,0xA000),key=lambda b:nrefs(b)+selfrefs(b))
    okstart={}                               # address -> (candidate index, x): places a string could begin
    for k,(o,s) in enumerate(cands):
        v=valid_starts(s)
        for x in range(len(s)):
            if v[x] and s[x]!=0 and not (x and s[x-1]==0) and (islead(s[x]) or s[x]<0x20 or 0xa1<=s[x]<=0xdf or x==0): okstart[base+o+x]=(k,x)
    def imm(p):
        if p<2 or blk[p-1]!=0x30: return blk[p-1]==0x40 and p>=3 and blk[p-3] in (0x22,0x23) and 'var'
        return (blk[p-2]==0x21 or (p>=3 and blk[p-3]==0x23 and blk[p-2]&0xf0 in (0,0x50)) or (p>=4 and blk[p-4]==0x23 and blk[p-3]&0xf0 in (0x60,0x70))
                or (p>=5 and blk[p-5]==0x23 and blk[p-4]&0xf0 in (0x40,0x80))) and 'imm'
    refs=collections.defaultdict(list)      # address -> [(pos, kind)]
    pos=collections.defaultdict(list)
    for p in range(N-1):
        w=W(p)
        if w in okstart: pos[w].append(p)
    for w,ps in pos.items():
        for p in ps:
            k=imm(p)
            if k: refs[w].append((p,k))
    # native code: LDA #lo / STA $5A / LDA #hi / STA $5B (VM register 0), and LDA #lo / LDX #hi / JSR
    for m in re.finditer(rb'\xa9(.)\x85\x5a\xa9(.)\x85\x5b',blk,re.S):
        w=m.group(1)[0]|m.group(2)[0]<<8
        if w in okstart: refs[w].append((m.start(),'nat5a'))
    for m in re.finditer(rb'\xa9(.)\xa2(.)(?=\x20|\x4c)',blk,re.S):
        w=m.group(1)[0]|m.group(2)[0]<<8
        if w in okstart and (blk[w-base-1] in (0,0x60,0x26,0x27) if w>base else True): refs[w].append((m.start(),'natax'))
    # event scripts: 5A <var16> <address16> stores the text address before the print call; the text follows a few bytes later
    for m in re.finditer(rb'\x5a.[\x30-\x3f](..)',blk,re.S):
        w=m.group(1)[0]|m.group(1)[1]<<8; q=w-base
        if w in okstart and (blk[q-1]==0 or 0<q-m.end()<=16): refs[w].append((m.start()+3,'imm'))
    # pointer tables: runs of >=2 words (stride 2 or 4) pointing at string starts that follow a terminator, a bytecode
    # return, or the table itself; or one such pointer between zero words
    def tgt(w,end=None):
        if w not in okstart: return False
        q=w-base; return q==0 or blk[q-1] in (0,0x26,0x27) or q==end
    tabpos=set()
    for stride in (2,4):
        p0=0
        while p0<N-1:
            run=[]; p=p0
            while p<N-1 and (tgt(W(p)) or W(p) in okstart): run.append(p); p+=stride
            end=run[-1]+2 if run else None
            # a pair is only a table when its second string directly follows the first (two words of code can look like a pair)
            pair=len(run)!=2 or W(run[1])==base+cands[okstart[W(run[0])][0]][0]+len(cands[okstart[W(run[0])][0]][1])+1
            if len(run)>=2 and len({W(q) for q in run})>=2 and pair and all(tgt(W(q),end) for q in run): tabpos.update(run); p0=run[-1]+2
            else: p0+=1
    for p in range(2,N-3):
        if p not in tabpos and W(p-2)==0 and W(p+2)==0 and tgt(W(p)): tabpos.add(p)
    for p in tabpos:
        if not imm(p): refs[W(p)].append((p,'table'))
    out=[]; textmask=bytearray(N)
    plan=[]
    forced=set()                              # strings found behind a data prefix: they stay where they are
    for k,(o,s) in enumerate(cands):
        v=valid_starts(s); n=len(s)
        def clean(x):
            """clean full-width text from x: kana present (or a short all-kanji label), no half-width or odd control bytes"""
            t=decode(s[x:]); lv1=all(0x88<=s[i]<=0x98 for i in range(x,n,2))
            return n-x>=4 and v[x] and not re.search('[\uff61-\uff9f]|<[0-9a-f]{2}>',t) and (re.search('[\u3040-\u30ff]',t) and texty(t)
                   or lv1 and n-x<=12 and x==0 and o and blk[o-1]==0)
        lead=lambda x: 0x81<=s[x]<=0x97 or s[x]==0x98 and x+1<n and s[x+1]<0x9f
        # data that passes for text in front of the string: variables, a pointer to the text that follows it, a record header
        cutp=max([x+2 for x in range(min(4,n-5)) if W(o+x)==base+o+x+2 and lead(x+2) and clean(x+2)]+[0])
        cut=max([x+2 for x in range(n) for _,kd in refs.get(base+o+x,()) if kd=='var']+[cutp])
        st=sorted(x for x in range(cutp,n) if (base+o+x) in refs and okstart.get(base+o+x)==(k,x) and any(kd!='var' for _,kd in refs[base+o+x]))
        st=[x for x in st if texty(decode(s[x:]))]
        if st and not clean(st[0]) and (s[st[0]]<0x20 and s[st[0]] not in TAGS or not lead(st[0]) and s[st[0]]>=0x98 or s[st[0]+1:st[0]+3] and s[st[0]+2]<0x20):
            x=next((x for x in range(st[0]+1,min(st[0]+5,n)) if lead(x) and clean(x)),None)     # the reference is to a record, the text is behind its header
            if x is not None: plan.append((k,x,[])); forced.add((k,x)); continue
        if st: plan.append((k,st[0],st[1:])); continue
        x=cut if cut and clean(cut) else next((x for x in range(cut,n) if (lead(x) or s[x] in (0x10,0x11)) and not (x and s[x-1]==0) and clean(x)),None)
        if x is not None:
            plan.append((k,x,[]))
            if x: forced.add((k,x))
    for k,x,more in plan:
        o,s=cands[k]; textmask[o+x:o+len(s)]=b'\1'*(len(s)-x)
    for p in tabpos: textmask[p:p+2]=b'\0\0'
    for k,x,more in plan:
        o,s=cands[k]; ad=base+o+x; rf=list(refs.get(ad,())); kind='movable'
        if more: kind='pinned:tail-ref'
        for p in pos.get(ad,()):
            if any(q==p for q,_ in rf): continue
            if textmask[p] or textmask[p+1]: continue
            rf.append((p,'other'))
            if kind=='movable': kind='pinned:other-ref'
        if kind=='movable' and (not rf or (k,x) in forced): kind='pinned:no-ref' if not rf else 'pinned:other-ref'
        out.append(dict(off=o+x,len=len(s)-x,kind=kind,refs=rf,jp=decode(s[x:])))
    return base,out
def chunks_of(a):
    """every distinct program chunk that holds text: [dict(id, where=[(file, chunk)], base, size, strings)]"""
    chunks={}; where=collections.defaultdict(list)
    for n,lba,ents in files(a):
        for ci,(t,off,size) in enumerate(ents):
            if t!=8: continue
            blk=a[lba*2048+off:lba*2048+off+size]; h=hashlib.md5(blk).hexdigest()[:12]; where[h].append((n,ci))
            if h in chunks: continue
            base,st=chunk_strings(blk)
            chunks[h]=dict(base=base,size=size,strings=st)
    return [dict(id=h,where=where[h],**c) for h,c in chunks.items() if c['strings']]
def main(iso,outp):
    res=chunks_of(open(iso,'rb').read())
    json.dump(res,open(outp,'w'),ensure_ascii=False,indent=0)
    k=collections.Counter(s['kind'] for c in res for s in c['strings']); u={s['jp'] for c in res for s in c['strings']}
    print('chunks with text',len(res),'strings',sum(k.values()),dict(k),'unique',len(u),'unique jp chars',sum(len(x) for x in u))
if __name__=='__main__': main(*sys.argv[1:3])
