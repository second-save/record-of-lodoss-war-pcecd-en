"""build.py: patched data tracks + cue in build/disc from the original Japanese disc (ORIG = folder holding the .cue)."""
import os,sys,shutil
sys.path.insert(0,os.path.dirname(__file__))
import disc,kernel,extract,insert,credits,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME='Record of Lodoss War (Japan)'
ORIG=os.environ.get('ORIG',os.path.join(ROOT,'..',NAME,NAME))
def build(extra=None):
    iso=bytearray(disc.read_iso(f'{ORIG}/{NAME} (Track 2).bin'))
    chunks=extract.chunks_of(bytes(iso))
    lab=kernel.patch(iso); print('name tables',kernel.names(iso),'panel tiles/tables',kernel.panel(iso)[:2])
    report,stats=insert.apply(iso,chunks,json.load(open(f'{ROOT}/script/en.json')))
    print('short strings',insert.short(iso,chunks))
    print(dict(stats)); [print(*r) for r in report]
    print('staff roll grows by',credits.patch(iso,lab['G']))
    print('intro cast grows by',credits.cast(iso))
    credits.notice(iso)
    if extra: extra(iso)
    out=f'{ROOT}/build/disc'; os.makedirs(out,exist_ok=True)
    for t in (2,6):   # track 6 is a spare copy of track 2
        n=disc.write_track(f'{ORIG}/{NAME} (Track {t}).bin',f'{out}/{NAME} (Track {t}).bin',iso); print('track',t,n,'sectors changed')
    for t in (1,3,4,5):
        l=f'{out}/{NAME} (Track {t}).bin'
        if not os.path.lexists(l): os.symlink(os.path.abspath(f'{ORIG}/{NAME} (Track {t}).bin'),l)
    shutil.copy(f'{ORIG}/{NAME}.cue',f'{out}/{NAME}.cue')
    return iso
if __name__=='__main__': build()
