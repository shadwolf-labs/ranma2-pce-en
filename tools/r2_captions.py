"""Game 2: captions drawn into the artwork, both raw on the disc, once each.

つづく (end of chapters 1, 2)  three 32x32 sprites at sectors 16327/8/9 + $40 -> "To be" "conti" "nued" (they appear in turn);
                              chapter 2's at sector 30310, one after another.
北海道・大雪山 (start of ch. 3)  20x4 background tiles inside a sheet 32 tiles wide, in three strengths (a fade): "Mt. Daisetsu, /
                              Hokkaido" is drawn over the same area of the scene's own picture (PLAIN), so the snow stays.
build(D) -> [(offset in D, bytes)], report, preview images"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r2_theend import tile_px, tile_bytes

TBC = [16327 * 2048 + 0x40, 16328 * 2048 + 0x40, 16329 * 2048 + 0x40]
TBC2, INK2, EDGE2 = [30310 * 2048 + i * 0x200 for i in range(3)], 15, 6
TBC_FONT, TBC_SIZE, INK, RIM = 'C:/Windows/Fonts/bahnschrift.ttf', 15, 3, 9
SNOW, STRIDE, W, H = 30462 * 2048 + 0x40, 32 * 32, 20, 4
PLAIN = 30459 * 2048 + 0x440
SNOW_FONT, SNOW_SIZE = 'C:/Windows/Fonts/ariblk.ttf', 14
SNOW_TEXT = [('Mt. Daisetsu,', 14), ('Hokkaido', 29)]


def cell_px(b):
    w = np.frombuffer(bytes(b), '<u2').reshape(4, 16)
    return sum((((w[p][:, None] >> np.arange(15, -1, -1)) & 1).astype(int) << p) for p in range(4))


def cell_bytes(a):
    return b''.join(sum(((a[:, x] >> p & 1) << (15 - x)) for x in range(16)).astype('<u2').tobytes() for p in range(4))


def draw(w, h, items, font, size, gap):
    """items: (text, x, baseline, anchor side) -> coverage 0-255, w x h"""
    im = Image.new('L', (w * 4, h * 4), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, size * 4)
    if 'bahn' in font: f.set_variation_by_name('Bold Condensed')
    for s, x, y, side in items:
        ws = [f.getlength(c) + gap for c in s]; x = x * 4 if side == 'l' else x * 4 - sum(ws)
        assert x >= 0 and x + sum(ws) <= w * 4 + 4, (s, x, sum(ws))
        for c, l in zip(s, ws): d.text((x, y * 4), c, font=f, fill=255, anchor='ls'); x += l
    return np.array(im.resize((w, h), Image.BOX)).astype(int)


def rim(ink, diag=False):
    q = np.pad(ink, 1); e = np.zeros_like(ink)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if (dy or dx) and (diag or not (dy and dx)): e |= np.roll(q, (dy, dx), (0, 1))[1:-1, 1:-1]
    return e & ~ink


def build(D):
    patches = []
    old = np.hstack([np.vstack([np.hstack([cell_px(D[o + k * 128:o + k * 128 + 128]) for k in (r, r + 1)]) for r in (0, 2)]) for o in TBC])
    assert set(np.unique(old)) == {0, INK, 8, RIM}, np.unique(old)
    parts = [('To be', 32, 24, 'r'), ('conti', 63, 24, 'r'), ('nued', 64, 24, 'l')]
    c = np.zeros((32, 96), int)
    for i, p in enumerate(parts):                              # a piece must stay inside its own sprite
        q = draw(96, 32, [p], TBC_FONT, TBC_SIZE, 1); o = q.copy(); o[:, i * 32:i * 32 + 32] = 0
        assert o.max() < 60, (p[0], o.max()); q[:, :i * 32] = 0; q[:, i * 32 + 32:] = 0; c = np.maximum(c, q)
    tbc = np.where(c > 130, INK, np.where(c > 60, RIM, 0))
    tbc2 = np.where(c > 110, INK2, 0)                          # chapter 2's lies on a bright picture: outlined
    for i in range(3): tbc2[:, i * 32:i * 32 + 32][rim(tbc2[:, i * 32:i * 32 + 32] > 0, True)] = EDGE2
    for pic, bases in ((tbc, TBC), (tbc2, TBC2)):
        for i, o in enumerate(bases):
            for k in range(4):
                y, x = k // 2 * 16, i * 32 + k % 2 * 16
                patches.append((o + k * 128, cell_bytes(pic[y:y + 16, x:x + 16])))
    block = lambda o: np.vstack([np.hstack([tile_px(D[o + r * STRIDE + c * 32:o + r * STRIDE + c * 32 + 32]) for c in range(W)]) for r in range(H)])
    olds, clean = [block(SNOW + n * H * STRIDE) for n in range(3)], block(PLAIN)
    white = clean[-1, 0]; assert (clean[16:] == white).all() and (block(SNOW + 3 * H * STRIDE)[:16] == clean[:16]).all(), 'not the snow'
    c = draw(W * 8, H * 8, [(s, 4, y, 'l') for s, y in SNOW_TEXT], SNOW_FONT, SNOW_SIZE, 1); ink = c > 110; edge = rim(ink)
    snow = []
    for n, was in enumerate(olds):
        plain = clean == white; v, k = np.unique(was[plain & (was != clean)], return_counts=True); dark = int(v[k.argmax()])
        a = clean.copy(); a[ink] = white; a[edge] = dark; snow.append(a)
        for r in range(H):
            for x in range(W): patches.append((SNOW + (n * H + r) * STRIDE + x * 32, tile_bytes(a[r * 8:r * 8 + 8, x * 8:x * 8 + 8])))
    return patches, ['captions: "To be continued" (chapters 1 and 2), "Mt. Daisetsu, Hokkaido": %d pieces' % len(patches)], (tbc, snow, tbc2)
