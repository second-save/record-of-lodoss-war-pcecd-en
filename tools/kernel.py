"""Kernel patches (the kernel is sectors 2-11 of the data track, loaded at $4000).

Text cells are 12x12; English uses two 6-pixel characters per cell, and the printer gets a word wrap:
  * a word that does not fit in the rest of the line goes to the next line,
  * a space at the start of a line is dropped (the text is then re-paired from the next byte),
  * a cell whose second byte is a control code or the terminator prints one character and advances one byte.
The Shift-JIS path (BIOS kanji) is gone: its room holds the wrap code."""
import font
K=0x1000; B=0x4000          # file offset of the kernel in the ISO, and its load address
def link(blocks):
    """blocks: {origin: 'hex bytes, name: labels, @name absolute, >name relative'} -> {origin: bytes}, labels"""
    lab={}; out={}
    for final in (0,1):
        for org,src in blocks.items():
            b=bytearray()
            for t in ' '.join(l.split(';')[0] for l in src.split('\n')).split():
                if t.endswith(':'): lab[t[:-1]]=org+len(b)
                elif t[0]=='@': b+=lab.get(t[1:],0).to_bytes(2,'little')
                elif t[0]=='>':
                    d=lab.get(t[1:],0)-(org+len(b)+1); assert not final or -128<=d<128, t
                    b.append(d&255)
                else: b+=bytes.fromhex(t)
            out[org]=bytes(b)
    return out,lab
def code(aux):
    return link({
     0x7FA4: '''Hm: 20935A D0 >km 4C @m8   ;JSR $5A93 / BNE km / JMP m8        main printer; 8x8 window: one byte
       km: 20 @FW 80 >G   ;JSR FW (digits, then Wrap) / BRA G
       H2: 20935A D0 >g2 4CBE59   ;plain printer: JSR $5A93 / BNE g2 / JMP $59BE
       g2: A5F8   ;LDA $F8
       G: A6F9 86F8 0980 85F9   ;A=second char, $F9=first: LDX $F9 / STX $F8 / ORA #$80 / STA $F9
       20BE59   ;JSR $59BE           rows of the second char at $317C,+2..
       82 l1: BD7C31 48 E8 E8 E010 D0 >l1   ;CLX / LDA $317C,X / PHA / INX / INX / CPX #$10 / BNE l1
       A5F8 0980 85F9 20BE59   ;first char -> rows at $317C,+2..
       A20E   ;LDX #$0E
       l2: 68 A8 0A 0A 9D8531   ;PLA / TAY / ASL / ASL / STA $3185,X    low byte: second char << 2
       98 0A 2A 2A 2903 1D7C31 9D8431   ;TYA / ASL / ROL / ROL / AND #3 / ORA $317C,X / STA $3184,X
       CA CA 10 >l2   ;DEX / DEX / BPL l2
       9C7C31 9C7E31 9C8031 9C8231 60''',       # STZ rows 0-3 / RTS
     0x5981: '''Wrap: A5F8 C920 B0 >k2 20 @Orph   ;LDA $F8 / CMP #$20 / BCS k2 / JSR Orph
       k2: A000 A5F9 C920 D0 >B   ;LDY #0 / LDA $F9 / CMP #$20 / BNE B
       ADA132 F0 >skip   ;leading space: LDA col / BEQ skip
       20 @M B0 >nw 203358   ;JSR M / BCS nw / JSR $5833 (new line)
       skip: 4C @Skip
       B: A9 Last: 00 C920 D0 >nw   ;LDA #last / CMP #$20 / BNE nw      a word starts in this cell?
       88 20 @M B0 >nw 203358   ;DEY / JSR M / BCS nw / JSR $5833
       nw: A5F8 8D @Last 60''',                 # LDA $F8 / STA last / RTS
     aux: '''M: C8 B130 C921 B0 >M   ;INY / LDA ($30),Y / CMP #$21 / BCS M     Y -> end of the word
       84FA 20775A 38 EDA132 0A C5FA 60   ;STY $FA / JSR $5A77 / SEC / SBC col / ASL / CMP $FA / RTS   carry: fits
       Orph: A920 85F8 CEA457 60   ;LDA #$20 / STA $F8 / DEC advance / RTS
       Skip: 68 68 68 68 4C1358   ;drop two returns / JMP $5813 (advance one byte, next)
       m8: CEA457 4CBE59   ;DEC advance / JMP $59BE
       FW: A5F9 10 >fd C982 D0 >fb   ;numbers come as full-width digits: LDA $F9 / BPL fd / CMP #$82 / BNE fb
       A5F8 E91F 85F9 A920 85F8   ;LDA $F8 / SBC #$1F / STA $F9 / LDA #$20 / STA $F8      one digit and a blank
       A002 B130 C982 D0 >fd   ;LDY #2 / LDA ($30),Y / CMP #$82 / BNE fd                  a second digit follows:
       C8 B130 E91F 85F8 A904 8DA457   ;INY / LDA ($30),Y / SBC #$1F / STA $F8 / LDA #4 / STA advance    both in this cell
       fd: 4C @Wrap
       fb: A920 85F9 85F8 80 >fd''',           # any other full-width character: blank cell
     0x57A3: 'A902 A202 8EA457 8002 EAEA',      # LDA #2 (patched to 1 for one cell) / LDX #2 / STX $57A4 / BRA $57AE
     0x55FF: 'A920 85F9 85F8 20935A D005 20BE59 8014 A920 20 @G EA',   # blank cell for clear-to-end-of-line
     0x5645: '20 @H2', 0x5794: '20 @Hm'})
NAMES=bytes.fromhex('ca80dd2000 b4c4202000 c381b08200 bddab2dd00 b7838420 00 b3af822000')    # status panel: six names of four 8x8 tiles
def names(iso):
    """status-panel names; Slayn is drawn over four custom tiles ($80-$83, the old dakuten tiles)"""
    en=b'Parn\0Etoh\0Deed\0\x80\x81\x82\x83\0Ghim\0Wood\0'; assert len(en)==len(NAMES)
    n=iso.count(NAMES); iso[:]=iso.replace(NAMES,en)
    full=bytes.fromhex('8370815b839300834783670083668342815b8368008358838c8343839300834d83800083458362836800')      # the same six names in full-width, in modules the extractor does not read; reached through pointers, so offsets stay
    fe=b''.join(x.encode().ljust(w,b'\0') for x,w in zip('Parn Etoh Deed Slayn Ghim Wood'.split(),(7,5,9,9,5,7))); assert len(fe)==len(full)
    m=iso.count(full); iso[:]=iso.replace(full,fe); return n,m
def tiles():
    """glyphs $7B-$84 of the 8x8 table: blanks, then 'Slayn' in 6-pixel letters cut into four tiles"""
    g=font.glyphs(); rows=[0]*8
    for i,ch in enumerate('Slayn'):
        for r in range(8): rows[r]|=g[ord(ch)-32][r]<<(24-6*i)
    blank=[[0]*8]
    return font.pack(blank*5+[[(rows[r]>>(24-8*t))&255 for r in range(8)] for t in range(4)]+blank)
PANEL=bytes.fromhex('0c0d0e0b00 13140b0b00 0f10111200 1516170e00 18191a0b00 1b1c120b00')   # side panel: tile numbers of the six names
SL=['.###..#.','#.....#.','#.....#.','.##...#.','...#..#.','...#..#.','###...#.','........']
AY=['........','........','.##.#.#.','...##.#.','.####.#.','#..#.###','.###...#','.....##.']
def panel(iso):
    """side-panel names are 17 ready-made tiles (in every scene's tile set) plus a table of tile numbers"""
    k=iso[0x1000:0x6000]; gl={}; p=0x7367-B
    for c in range(0x20,0x7B):                   # the game's own 8x8 letters
        m=k[p]; p+=1; cur=0; rows=[]
        for r in range(8):
            if m&(0x80>>r): cur^=k[p]; p+=1
            rows.append(cur)
        gl[chr(c)]=rows
    bits=lambda t:[int(r.replace('.','0').replace('#','1'),2) for r in t]
    order=[gl[c] for c in 'ParnEtohDedGimW']+[bits(SL),bits(AY)]
    new=b''.join(bytes(x for r in g for x in (r,0))+bytes(x for r in g for x in (r^255,0)) for g in order)
    old=bytes.fromhex('100008000c0066006600660066000000ef00f700f3009900990099009900ff00')    # first of the 17 tiles
    n=0; i=iso.find(old)
    while i>=0: iso[i:i+len(new)]=new; n+=1; i=iso.find(old,i+1)
    en=bytes.fromhex('0c0d0e0f00 1011121300 1415151600 1b1c0f0b00 1713181900 1a12121600')
    return n,iso.count(PANEL),iso.__setitem__(slice(None),iso.replace(PANEL,en))
def patch(iso):
    k=bytearray(iso[K:K+0x5000])
    f=font.pack(); assert len(f)<=0x77EB-0x75D9,len(f)
    assert not any(k[0x7FA4-B:0x8000-B]), 'hook area'
    assert k[0x5794-B:0x5797-B]==bytes.fromhex('208159')==k[0x5645-B:0x5648-B] and k[0x5612-B:0x5615-B]==bytes.fromhex('208159')
    assert k[0x57A3-B:0x57AE-B]==bytes.fromhex('20935ad004a9018002a902')
    k[0x75D9-B:0x75D9-B+len(f)]=f
    gl=[]; p=0x7367-B                            # 8x8 table: unused glyphs blanked and the table repacked, the room after it takes code
    for c in range(0x20,0x7B):
        m=k[p]; p+=1; cur=0; rows=[]
        for r in range(8):
            if m&(0x80>>r): cur^=k[p]; p+=1
            rows.append(cur)
        gl.append([0]*8 if chr(c) in '$%&<=>[\\]^_`;' else rows)
    t=font.pack(gl)+tiles(); k[0x7367-B:0x7367-B+len(t)]=t; aux=0x7367+len(t)
    blocks,lab=code(aux)
    for org,b in blocks.items():
        end={0x7FA4:0x8000,0x5981:0x59BE,aux:0x75D9,0x57A3:0x57AE,0x55FF:0x5615}.get(org,org+3)
        assert org+len(b)<=end,(hex(org),len(b),hex(end)); k[org-B:org-B+len(b)]=b
    iso[K:K+0x5000]=k
    return lab
if __name__=='__main__':
    b,l=code(0x7500)
    for o,x in b.items(): print(hex(o),len(x),x.hex())
    print({k:hex(v) for k,v in l.items()})
