"""Game 2: the staff and cast credits of the ending -> English (missed in v1.0: this text has no labels and is in a program
of its own).

Program: sectors 38787-38792 at $4000, started by chapter 3 ($4208). 59 pages, 0-terminated, one after another from $6276; the
page number counts terminators. Same text routine as the game: 12x12 cells, 16 a line, 4 lines, 06 = new line, two bytes a cell.
Here a cell takes two English letters from the font in Super RAM (bank r2_engine.XB, there since boot).
Every page keeps its byte length (spaces at line ends), so pages, pauses and the music stay in step as in the original.
build(D) -> [(offset in D, bytes)], report"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_engine
from asm import Asm

SEC, ORG, TEXT, NPAGE = 38787, 0x4000, 0x6276, 59
CODE, END = 0x6F7E, 0x7000            # zeros after the last page
CALL = 0x4BC2                         # JSR $E060 (get the character's picture)
GLYPH = 0x32C5
R = '\t'                              # role <R> name: the name ends where it does in the original

PAGES = [
    ['"Ranma 1/2"', 'Original Story: Rumiko Takahashi', "(Shogakukan's Shonen Sunday)"],
    ['Executive Producer', '    Yasumasa Shirakura'],
    ['Producers', '    Tsutomu Suzuki', '    Toshiro Tsuchida'],
    ['Assistant Producers', '    Keisuke Yasaka', '    Norihiko Yonesaka'],
    ['Sales Promotion', '    Masanori Uchida', '    Kyoko Katagiri', '    Jun Mimura'],
    ['Sales Promotion', '    Yasuaki Yokoe', '    Takashi Kichiku', '    Norihiko Iwamoto'],
    ['Manual', '    Taiji Hida'],
    ['Special Thanks', '    Naruhisa Momose', '    Takayuki Jingu', '    Hikaru Sato'],
    ['Tech Support', '    KLON'],
    ['Character Design', '    Atsuko Nakajima', 'Original Game Characters', '    Nobuko Narita (TENKY)'],
    ['Script & Storyboards', '    Nobuko Narita (TENKY)'],
    ['Key Art', '  Masahiko Okura (M.P.RUN)', 'Key Art Support', '  Akihiko Yoshida (M.P.RUN)'],
    ['Game Design', '    Nobuko Narita (TENKY)'],
    ['Main Program', '    Toshiyuki Hashitani (TENKY)', '  (NAT-24392', '    KGB-1379  Inuinu)'],
    ['Sub Program', '    Shin Sato (TENKY)', 'Adviser', '    Hiroshi Itosu (TENKY)'],
    ['Pixel Artists', '    Yukihiko Shirasaki', '    Hideaki Ishii (TENKY)', '    Masayuki Omura'],
    ['Pixel Artists', '    Tomoyoshi Yagi', '    Nobuko Narita'],
    ['Test Players', '    KID', '    Manabu Takasugi', '    Gema-chan'],
    ['Test Players', '    Inuinu', '    KJT', '    ...AND OTHERS'],
    ['Equipment', ' Hattari Nagashima'],
    ['Sound Director', 'Shigeharu Shiba', 'Assistant', 'Kunio Kuwabara'],
    ['Recording Studio Staff', '    Fujio Yamada', '    Makoto Uchida'],
    ['Recording Assistance', '    Omnibus Promotion', 'Recording Studio', '    New Japan Studio'],
    ['Music Director', '    Masami Kashimura', '    (Human Music)'],
    ['Music', '  Hiroyuki Kozu'],
    ['Music Digitizer', '    Hiromasa Takahashi'],
    ['Sound Effects & Mix', '    Toru Momozaki', '    (Human Music)'],
    ['Mixing Studio', '    Human Music'],
    ['Cast', 'Ranma\tKappei Yamaguchi'],
    ['', 'Girl Ranma\tMegumi Hayashibara'],
    ['', 'Akane\tNoriko Hidaka'],
    ['Genma (Pop)', '\tKenichi Ogata'],
    ['', 'Soun\tRyusuke Obayashi'],
    ['', 'Kasumi\tKikuko Inoue'],
    ['', 'Nabiki\tMinami Takayama'],
    ['', 'Shampoo\tRei Sakuma'],
    ['', 'Ryoga, P-chan\tKoichi Yamadera'],
    ['', 'Mousse\tToshihiko Seki'],
    ['', 'Tatewaki Kuno\tHirotaka Suzuoki'],
    ['', 'Kodachi\tSaeko Shimazu'],
    ['', 'Principal\tTatsuyuki Jinnai'],
    ['', 'Tsubasa\tEiko Yamada'],
    ['', 'Sanpakutei\tMasashi Hirose'],
    ['', 'Charsiu\tToshihiko Nakajima'],
    ['Bear Girls\tYuko Kobayashi', '\tMomoko Ishi'],
    ['', 'Cologne\tMiyoko Aso'],
    ['', 'Happosai\tIchiro Nagai'],
    ['Unseen: Sasuke', '\tShigeru Chiba'],
    ['Opening Anime', '    Yukihiko Shirasaki'],
    ['Opening Song', '"Jajauma ni Sasenaide"', 'Lyrics: Yukinojo Mori', 'Music: Kunio Muramatsu'],
    ['Arrangement: Kazuo Shiina', 'Vocals: Etsuko Nishio', '(KITTY RECORDS, INC.)', ''],
    ['Ending Song', '"Chikyu no Hate Koi no Hate?"', 'Lyrics: J. Oyama', 'Music: K. Muramatsu'],
    ['Arrangement: Kenji Kawai', 'Vocals: YAWMIN', '(KITTY RECORDS, INC.)', ''],
    ['Thanks to', 'Kitty Film', '  Yoko Matsushita', '  Junpei Nakagawa'],
    ['Thanks to', 'Shogakukan Prod.', 'Hajime Tachihara', 'Hisashi Senda'],
    ['Thanks to', 'Shogakukan Prod.', '  Takao Suganuma'],
    ['General Director', ' Nobuko Narita (TENKY)'],
    ['GAME DESIGNED BY', '            TENKY'],
    ['(C)1991 Rumiko Takahashi', '/Shogakukan/Kitty/Fuji TV', '(C)1991 NCS'],
]


def page(lines, old):
    """English page of exactly len(old) bytes"""
    ol = old.split(b'\x06'); assert len(lines) == len(ol), lines
    out = []
    for i, s in enumerate(lines):
        if R in s:
            a, b = s.split(R); w = len(ol[i]); assert len(a) + 1 + len(b) <= w <= 32, (s, w); s = a + ' ' * (w - len(a) - len(b)) + b
        s += ' ' * (len(s) % 2); assert len(s) <= 32, s; out.append(s)
    n = len(old) - (len('|'.join(out))); assert n >= 0 and n % 2 == 0, ('too long', lines, n)
    for i in range(len(out)):
        k = min(n, 32 - len(out[i])); out[i] += ' ' * k; n -= k
    assert n == 0, ('no room for the padding', lines)
    return '\x06'.join(out).encode('ascii')


def code():
    """FONT: F9 = left letter, F8 = right letter -> 24-byte picture at GLYPH; A = 0 as the BIOS routine returns.
    A blank picture row of bits 7..3 each: left at column 0, right at column 6."""
    a = Asm(CODE)
    for r, z in ((0xF9, 0xFA), (0xF8, 0xFC)):
        a.lda('zp', r); a.sec(); a.sbc('imm', 0x20); a.sta('zp', z); a.lda('imm', 0xC0); a.sta('zp', z + 1)
    r2_engine.map6(a); a.clx()
    a.label('L'); a.lda('izp', 0xFC); a.sta('zp', 0xFE)
    for _ in range(6): a.lsr('acc')
    a.ora('izp', 0xFA); a.sta('abx', GLYPH)
    a.lda('zp', 0xFE); a.asl('acc'); a.asl('acc'); a.sta('abx', GLYPH + 1)
    for z in (0xFA, 0xFC):
        a.lda('zp', z); a.clc(); a.adc('imm', 96); a.sta('zp', z); a.bcc('rel', 'N%X' % z); a.inc('zp', z + 1); a.label('N%X' % z)
    a.inx(); a.inx(); a.cpx('imm', 24); a.bne('rel', 'L')
    r2_engine.unmap6(a); a.cla(); a.rts()
    r = a.assemble(); return r[0] if isinstance(r, tuple) else r


def build(D):
    base = SEC * 2048; at = lambda a: base + a - ORG
    p = at(TEXT); patches = []; n = 0
    assert len(PAGES) == NPAGE
    for lines in PAGES:
        e = D.index(b'\0', p); old = bytes(D[p:e]); old.decode('cp932'); new = page(lines, old)
        patches.append((p, new)); n += len(new); p = e + 1
    assert p <= at(CODE) and not any(D[p:at(END)]), 'text end moved'
    c = bytes(code()); assert CODE + len(c) <= END, len(c)
    patches.append((at(CODE), c))
    assert D[at(CALL):at(CALL) + 3] == b'\x20\x60\xe0'
    patches.append((at(CALL), bytes([0x20, CODE & 255, CODE >> 8])))
    return patches, ['ending credits: %d pages, %d bytes (same length as the original), %d bytes of code' % (NPAGE, n, len(c))]
