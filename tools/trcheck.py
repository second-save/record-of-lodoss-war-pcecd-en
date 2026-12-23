"""trcheck.py BATCH.json OUT.json: validate a translated batch ({"id": "english" | null}): ids, tags, charset, hard limits."""
import sys,json,re
TAG=re.compile(r'<p>|<w>|<c>|<n>|<h>|<[0-9a-f]{2}>')
OK=set(" !\"%&'()*+,-./0123456789:;=?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz\n")
def length(t): return len(TAG.sub('T',t.replace('<p>','PP')))
def check(batch,out):
    errs=[]
    for e in batch:
        k=str(e['id'])
        if k not in out: errs.append(f'{k}: missing'); continue
        en=out[k]
        if en is None: continue
        if not isinstance(en,str) or not en: errs.append(f'{k}: empty'); continue
        if TAG.findall(e['jp'])!=TAG.findall(en): errs.append(f'{k}: tags differ: {TAG.findall(e["jp"])} vs {TAG.findall(en)}')
        body=TAG.sub('',en); lead=body.startswith('#') and e['jp'].lstrip('<nh>').startswith('#')
        bad=set(body[1:] if lead else body)-OK
        if bad: errs.append(f'{k}: characters not allowed: {sorted(bad)}')
        if e.get('hard') and length(en)>e['max']: errs.append(f'{k}: {length(en)} chars, hard max {e["max"]}: {en!r}')
        if e.get('hw') and '\n' in en: errs.append(f'{k}: line break in a list label')
    return errs
if __name__=='__main__':
    errs=check(json.load(open(sys.argv[1])),json.load(open(sys.argv[2])))
    print('\n'.join(errs) if errs else 'OK'); sys.exit(1 if errs else 0)
