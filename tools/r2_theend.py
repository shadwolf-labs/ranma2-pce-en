"""Game 2: the closing picture's おしまい (after the last scene, chapter 3) -> "The End".

Background tiles, raw on the disc, once: tile $6CD = sector 38711 + $260 - 6 tiles, in order. The map shows them at columns
9-23, rows 15-18, one letter after another in four groups of columns (9-12, 13-15, 16-19, 20-23), so "Th" "e" "En" "d" appear
in turn. Rows 16-18 have a tile of their own in every column; row 15 only under the old strokes: made plain.
build(D) -> [(offset in D, bytes)], report, preview image"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

T0, OFF = 0x6D1, 38711 * 2048 + 0x220
TOP = [0x6CD, 0x6CE, 0x6CF, 0x6D0, 0x6D1, 0x6D2, 0x6D3, 0x6D4, 0x6D5]      # row 15
ROW = [0x6D6, 0x6E5, 0x6F4]                                              # rows 16-18, first of 15 tiles each
GROUPS = [('Th', 0, 32), ('e', 32, 56), ('En', 56, 88), ('d', 88, 120)]  # text, x range
FONT, SIZE = 'C:/Windows/Fonts/ariblk.ttf', 20
SKY, WHITE, SHADE, EDGE = 1, 15, 9, 14


def tile_px(b):
    b = np.frombuffer(bytes(b), np.uint8); out = np.zeros((8, 8), int)
    for y in range(8):
        for p, v in enumerate((b[2 * y], b[2 * y + 1], b[16 + 2 * y], b[17 + 2 * y])):
            for x in range(8): out[y, x] |= ((int(v) >> (7 - x)) & 1) << p
    return out


def tile_bytes(a):
    o = bytearray(32)
    for y in range(8):
        for x in range(8):
            for p in range(4):
                if a[y, x] >> p & 1: o[(16 if p > 1 else 0) + 2 * y + (p & 1)] |= 0x80 >> x
    return bytes(o)


def picture():
    a = np.full((24, 120), SKY); f = ImageFont.truetype(FONT, SIZE * 4)
    for s, x0, x1 in GROUPS:
        im = Image.new('L', ((x1 - x0) * 4, 96), 0); d = ImageDraw.Draw(im); x = 4
        for ch in s:
            d.text((x - f.getbbox(ch)[0], 84), ch, font=f, fill=255, anchor='ls'); x += f.getbbox(ch)[2] - f.getbbox(ch)[0] + 6
        assert x <= (x1 - x0) * 4 + 2, (s, x)
        c = np.array(im.resize((x1 - x0, 24), Image.BOX)); g = a[:, x0:x1]
        ink = c > 90; g[ink] = SHADE; g[c > 170] = WHITE
        e = np.zeros_like(ink); q = np.pad(ink, 1)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): e |= np.roll(q, (dy, dx), (0, 1))[1:-1, 1:-1]
        g[e & ~ink] = EDGE
    return a


def build(D):
    at = lambda t: OFF + (t - T0) * 32
    a = picture(); plain = tile_bytes(np.full((8, 8), SKY)); patches = []
    first = tile_px(D[at(0x6E4):at(0x6E4) + 32])
    assert set(np.unique(first)) <= set(range(16)) and WHITE in first and EDGE in first, 'not the lettering'
    for t in TOP: patches.append((at(t), plain))
    for r, t in enumerate(ROW):
        for c in range(15): patches.append((at(t + c), tile_bytes(a[r * 8:r * 8 + 8, c * 8:c * 8 + 8])))
    return patches, ['closing picture: "The End", %d tiles' % len(patches)], a
