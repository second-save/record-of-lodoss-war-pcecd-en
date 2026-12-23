"""Narrow Latin font (5x8 in a 6-pixel advance) for two-characters-per-cell text, in the kernel's own font format."""
COLS="""00 00 00 00 00|00 00 5F 00 00|00 07 00 07 00|14 7F 14 7F 14|24 2A 7F 2A 12|23 13 08 64 62|36 49 55 22 50|00 05 03 00 00
00 1C 22 41 00|00 41 22 1C 00|14 08 3E 08 14|08 08 3E 08 08|00 A0 60 00 00|08 08 08 08 08|00 60 60 00 00|20 10 08 04 02
3E 51 49 45 3E|00 42 7F 40 00|42 61 51 49 46|21 41 45 4B 31|18 14 12 7F 10|27 45 45 45 39|3C 4A 49 49 30|01 71 09 05 03
36 49 49 49 36|06 49 49 29 1E|00 36 36 00 00|00 56 36 00 00|08 14 22 41 00|14 14 14 14 14|00 41 22 14 08|02 01 51 09 06
32 49 79 41 3E|7E 11 11 11 7E|7F 49 49 49 36|3E 41 41 41 22|7F 41 41 22 1C|7F 49 49 49 41|7F 09 09 09 01|3E 41 49 49 7A
7F 08 08 08 7F|00 41 7F 41 00|20 40 41 3F 01|7F 08 14 22 41|7F 40 40 40 40|7F 02 0C 02 7F|7F 04 08 10 7F|3E 41 41 41 3E
7F 09 09 09 06|3E 41 51 21 5E|7F 09 19 29 46|46 49 49 49 31|01 01 7F 01 01|3F 40 40 40 3F|1F 20 40 20 1F|3F 40 38 40 3F
63 14 08 14 63|07 08 70 08 07|61 51 49 45 43|00 7F 41 41 00|02 04 08 10 20|00 41 41 7F 00|04 02 01 02 04|80 80 80 80 80
00 01 02 04 00|20 54 54 54 78|7F 48 44 44 38|38 44 44 44 20|38 44 44 48 7F|38 54 54 54 18|08 7E 09 01 02|18 A4 A4 A4 7C
7F 08 04 04 78|00 44 7D 40 00|40 80 84 7D 00|7F 10 28 44 00|00 41 7F 40 00|7C 04 18 04 78|7C 08 04 04 78|38 44 44 44 38
FC 24 24 24 18|18 24 24 24 FC|7C 08 04 04 08|48 54 54 54 20|04 3F 44 40 20|3C 40 40 20 7C|1C 20 40 20 1C|3C 40 30 40 3C
44 28 10 28 44|1C A0 A0 A0 7C|44 64 54 4C 44|00 08 36 41 00|00 00 7F 00 00|00 41 36 08 00|08 04 08 10 08|00 00 00 00 00"""
DROP="$@\\^`{|}~_[]<>;=%&"   # not used by the script: left blank so the table fits the 530 bytes of the old kana font
def glyphs():
    """96 glyphs (0x20..0x7F), 8 rows each, pixels in bits 7..3"""
    out=[]
    for g in COLS.replace('\n','|').split('|'):
        c=[int(x,16) for x in g.split()]
        out.append([sum(((c[x]>>r)&1)<<(7-x) for x in range(5)) for r in range(8)])
    for ch in DROP: out[ord(ch)-32]=[0]*8
    assert len(out)==96; return out
def pack(gl=None):
    """kernel format: mask byte (bit 7 = row 0) + the non-zero XOR deltas between consecutive rows"""
    b=bytearray()
    for rows in gl or glyphs():
        d=[rows[0]]+[rows[r]^rows[r-1] for r in range(1,8)]
        b.append(sum(0x80>>r for r in range(8) if d[r])); b+=bytes(x for x in d if x)
    return bytes(b)
if __name__=='__main__':
    g=glyphs(); print(len(pack()),'bytes')
    for line in ('Parn: "A goblin forest..."','The quick brown fox jumps','over the lazy dog? 0123456789'):
        for r in range(8): print(''.join(''.join('#' if g[ord(ch)-32][r]&(0x80>>x) else ' ' for x in range(6)) for ch in line))
