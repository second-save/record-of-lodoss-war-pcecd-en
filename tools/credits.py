"""Staff roll (ending module, file 557) and its glyph hook.

The roll is a stream of 12x12 cells in lines of 16: 01 = end of line, 02 n = n blank cells, 03 n = picture cue,
anything else = a two-byte character handed to the BIOS kanji ROM.  Here a cell is two ASCII characters drawn
by the kernel's own cell routine (kernel.py, label G), so a line holds 32 characters.
Lines follow the original ones, so the scroll and the picture cues keep their timing; beside a picture only
the first 21 characters of a line show (cue 0 starts such a part, cue 1 a full-width one).
Name readings are the usual ones where the person is known, a best guess otherwise."""
import struct
from lod import FILE0
N=557; TEXT=0x2DF2; BASE=0x8000; HOOK=0x29BA          # chunk 0: start of the roll, load address, the BIOS call
ROLL='''Voice Cast
<3:0>
Parn
  Takeshi Kusao
Etoh
<3:0>  Kappei Yamaguchi
Deedlit
  Yumi Touma
Slayn
<3:0>  Hideyuki Tanaka
Ghim
  Yoshisada Sakaguchi
<3:0>Woodchuck
  Norio Wakamoto
Karla
  Yoshiko Sakakibara
<3:0>Naba
  Ichiro Nagai
Princess Fianna
  Yuko Kobayashi
King Fahn
<3:0>  Osamu Saka
King Kadomos
  Ichiro Nagai
Emperor Beld
<3:0>  Taro Ishida
King Kashue
  Shuichi Ikeda
Wort
  Tamio Oki
<3:0>Narration
  Ichiro Nagai



Executive Producer
  Yuji Kudo
<3:0>


Scenario
  Nobuhiro Aga
  Jinya Nozuka
  Atsushi Kajii

Scenario Assistants
<3:0>  Tsuneyuki Miyamoto
  Hidenao Tateishi
  Yusho Teshima
  Hiroshige Muto
  Shigeki Kawasaki

Message Rewrite
  Yutaka Nagayama
  Takeo Ito

Animation Director
  Atsushi Kadoya

Graphics
<3:0>  Hideki Inoue
  Yutaka Kaneko
  Shuji Kato
  Naomi Yamazaki
  Juan Gotoh
  Hajime Shiomi
  Yu Sugawara
  Masaya Imaeda
  Shinji Miyamoto
  Akane Kaneko
  Kazuhiro Abe
 Hiroyuki Shirakizawa
  Koji Matsuura
  Shinya Doi
  Rieka Watanabe
  Shogo Kasugano
  Takeshi Kawada
  Toshiaki Shiwaku
  SOFIX

Graphics Touch-up
  Akihiko Azuma
  Hisashi Kubo
  Hisao Okada
  Taiichi Matsuda
  Mari Takeda

Program
  Kenta Matsumoto

Debug
  Toshihide Kasahara
  Masahide Inaba
  Takahide Nakayama
  Masako Ishikawa

Sound Producer
  Toshiaki Takimoto

PSG
  Osamu Narita
  T'S MUSIC

ADPCM
  Masaaki Inoue

CD Audio
  Masaaki Inoue
  T'S MUSIC


Insert Songs
<3:1>
"Adesso e Fortuna:
  Flame and Eternity"
  Lyrics/Music      Akino Arai
  Arrangement    Mitsuo Hagita
  Vocals                sherry
Label: Victor Musical Industries

"Fantasia of the Wind"
  Lyrics/Music       Kaoru Ito
  Arrangement    Mitsuo Hagita
  Vocals                sherry
Label: Victor Musical Industries


Narration Cooperation
Aoni Production: Toshio Furuichi
                  Studio Tavac


Original Character Concepts
            Yutaka Izubuchi

Original Character Design
            Nobuteru Yuuki
<3:0>
Original Work
  Hitoshi Yasuda
  Ryo Mizuno
<3:0>
Game Design
  Hiroshi Takayama


Special Thanks
  Noriaki Ikeda
  Toshiaki Takayama
  Koji Matsuura
  Tomohiko Nagai
  Hiroshi Tateoka

Cooperation
  Victor Musical
  Industries
  Madhouse
  Red Company
<3:0>  Mutech

Production Management
  Hitoshi Kozaki
  Toshiyuki Takatsu

Director
  Satoshi Matsunaga

Producer
  Eiji Aoyama





<3:1>
Production and Copyright
                       Group SNE
                 Kadokawa Shoten
           Kadokawa Media Office
                        Marubeni
       Tokyo Broadcasting System
               Humming Bird Soft
                   Kogado Studio
                     HUDSON SOFT
<3:0>







'''
def lines(blk):
    """the original roll as lines: [(cues, cells)] -- only its shape is used"""
    p=TEXT; out=[]; cues=[]; col=0
    while blk[p]:
        c=blk[p]
        if c==1: out.append((cues,col)); cues=[]; col=0; p+=1
        elif c==2: col+=blk[p+1]; p+=2
        elif c==3: cues.append(blk[p+1]); p+=2
        else: col+=1; p+=2
        if col==16: out.append((cues,col)); cues=[]; col=0
    return out,p+1
def encode():
    b=bytearray()
    for l in ROLL.split('\n')[:-1]:
        while l.startswith('<3:'): b+=bytes([3,int(l[3])]); l=l[5:]
        assert len(l)<=32,l
        n=(len(l)-len(l.lstrip(' ')))//2; t=l[2*n:]
        if n: b+=bytes([2,n])
        t+=' '*(len(t)&1); b+=t.encode('ascii')
        if n*2+len(t)<32: b.append(1)
    return bytes(b)+b'\0'
def chunk0(iso,n):
    """file n -> (file offset, header entries, chunk 0 as a bytearray)"""
    o=(FILE0+32*n)*2048; ents=[list(struct.unpack_from('<BHH',iso,o+i*16)) for i in range(16)]
    ents=ents[:next(i for i,e in enumerate(ents) if not 1<=e[0]<=9)]
    return o,ents,bytearray(iso[o+ents[0][1]:o+ents[0][1]+ents[0][2]])
def store(iso,o,ents,blk):
    """write chunk 0 back, longer or not: the chunks after it move and the header follows"""
    t,off,size=ents[0]; grow=len(blk)-size; end=ents[-1][1]+ents[-1][2]; assert end+grow<=32*2048
    rest=bytes(iso[o+off+size:o+end]); ents[0][2]=len(blk)
    for e in ents[1:]: e[1]+=grow
    for i,e in enumerate(ents): struct.pack_into('<BHH',iso,o+i*16,*e)
    iso[o+off:o+off+len(blk)+len(rest)]=bytes(blk)+rest
    return grow
def patch(iso,G):
    """G: address of the kernel's cell routine (A = second character, $F9 = first)"""
    o,ents,blk=chunk0(iso,N); size=len(blk)
    shape,end=lines(blk); assert end==size-1 or end==size,(end,size)
    new=encode(); cues=lambda s:[c for l in s.split('\n') for c in l.split('<3:')[1:]]
    assert [c for cs,_ in shape for c in cs]==[int(x[0]) for x in ROLL.split('<3:')[1:]]     # the same picture cues, in order
    assert blk[HOOK:HOOK+7]==bytes.fromhex('a90185ff4c60e0')
    stub=BASE+TEXT+len(new)
    # glyph hook: blank for the BIOS space the parser makes up (81 40), else the kernel's two-character cell, copied to the caller's buffer
    code=bytes.fromhex('a5f9 3004 c920 b004 a920 85f8 85f9'.replace(' ',''))                 # LDA $F9 / BMI sp / CMP #$20 / BCS ok / sp: LDA #$20 / STA $F8 / ok: STA $F9
    code+=bytes([0xa5,0xf8,0x20,G&255,G>>8])+bytes.fromhex('a017 b98031 91fa 88 10f8 60'.replace(' ',''))   # LDA $F8 / JSR G / copy $3180.. (12 rows) / RTS
    blk[HOOK:HOOK+7]=bytes([0x4c,stub&255,stub>>8,0xea,0xea,0xea,0xea])
    blk=blk[:TEXT]+new+code; assert BASE+len(blk)<0xC000,hex(BASE+len(blk))
    return store(iso,o,ents,blk)
CAST=[(-64,[('CAST','')]+[('Takeshi','Kusao'),('Kappei','Yamaguchi'),('Yumi','Touma'),('Yoshisada','Sakaguchi')]),
      (-44,[('Hideyuki','Tanaka'),('Norio','Wakamoto'),('Yoshiko','Sakakibara'),('Ichiro','Nagai')]),
      (-56,[('Yuko','Kobayashi'),('Osamu','Saka'),('Taro','Ishida'),('Shuichi','Ikeda'),('Tamio','Oki')])]
FRAMES=(0x1133,0x11A6,0x1207)                       # chunk 0: the sprite lists of the three screens (count, then dy dx pattern.. x6)
def cast(iso):
    """Intro cast (file 554): three screens of names, each kanji a 16x16 sprite from the BIOS font.
    Now a sprite is a 2x2 block of the kernel's 8x8 letters (given name over family name) and the sprite lists
    are rewritten to put the blocks side by side.  A screen cannot have more sprites than it had, which is why
    two neighbours of the original order (Tanaka, Sakaguchi) trade places.
    The code goes after the chunk: that memory is not touched while the intro runs."""
    import kernel
    o,ents,blk=chunk0(iso,554); B=0x8000; T=B+len(blk)
    assert blk[0xD8AD-B:0xD8B2-B]==bytes.fromhex('b2acd00160') and [blk[f] for f in FRAMES]==[19,16,18]
    code,lab=kernel.link({T: '''
      loop: B2AC D0 >go 60   ;LDA ($AC) / BNE go / RTS          0 ends the screen
      go: 9C @K
      ch: AC @K B1AC 85F9 20BE59   ;the K-th letter of the block -> rows at $317C,$317E..
      AE @K BC @base 82   ;LDX K / LDY base,X / CLX
      cp: BD7C31 998837 C8 C8 E8 E8 E010 D0 >cp   ;into its quarter of the sprite at $3788
      EE @K AD @K C904 D0 >ch
      2083D8 2083D8 2083D8 2083D8   ;the game's own upload, once per plane
      18 A5AC 6904 85AC 90 >loop E6AD 80 >loop
      base: 00 01 10 11 K: 00'''})
    code=bytearray(code[T]); blk[0xD8AD-B:0xD8B0-B]=bytes([0x4C,T&255,T>>8])
    for (dy,names),f,entry in zip(CAST,FRAMES,(0xD8D7,0xD8E2,0xD8ED)):
        assert blk[entry-B]==0xA9==blk[entry+4-B]; here=T+len(code)
        blk[entry+1-B]=here&255; blk[entry+5-B]=here>>8
        spr=bytearray(); cell=0
        for i,(g,fam) in enumerate(names):
            n=(max(len(g),len(fam))+1)//2; g=g.ljust(2*n); fam=fam.ljust(2*n)
            if g.strip()=='CAST': y,x=dy,-64
            else: y,x=dy+24*i,-48
            for c in range(n):
                code+=(g[2*c:2*c+2]+fam[2*c:2*c+2]).encode()
                spr+=bytes([y&255,(x+16*c)&255,2*cell,0,0,0]); cell+=1
        code.append(0)
        assert cell<=blk[f],(names,cell); blk[f]=cell; blk[f+1:f+1+len(spr)]=spr
    assert len(code)<=512
    return store(iso,o,ents,blk+code)
NOTICE=((range(0x39A,0x3A4),'Kogado Studio'),(range(0x3B1,0x3C4),' Group SNE / Kadokawa Shoten'),
        (range(0x3D5,0x3E4),' Kadokawa Media Office'),(range(0x3F3,0x3FE),' Marubeni / TBS'))
def notice(iso):
    """Copyright screen (file 0): a picture of 8x8 tiles whose map was not found, so the company names are
    redrawn inside the tiles the kanji had: small letters, proportional, on the upper tile row of each line."""
    import font
    g=font.glyphs(); T=FILE0*2048+0xBFD0; tile=lambda n:T+(n-0x380)*32
    assert bytes(iso[tile(0x39A):tile(0x39B)])==bytes.fromhex('00001f00010001000100010001000100'+'00'*16)
    for n in (*range(0x39A,0x3B1),*range(0x3B1,0x409)): iso[tile(n):tile(n+1)]=bytes(32)       # every tile of the kanji lines
    for tiles,text in NOTICE:
        rows=[0]*8; x=0
        for ch in text:
            gl=g[ord(ch)-32]; cols=[c for c in range(6) if any(r&(0x80>>c) for r in gl)]
            if not cols: x+=3; continue
            for r in range(8): rows[r]|=((gl[r]<<cols[0])&0xFF)<<(8*len(tiles)-8)>>x
            x+=cols[-1]-cols[0]+2
        assert x-1<=8*len(tiles),(text,x)
        for i,n in enumerate(tiles):
            for r in range(8): iso[tile(n)+2*r]=rows[r]>>(8*(len(tiles)-1-i))&0xFF
if __name__=='__main__': print(len(encode()),'bytes')
