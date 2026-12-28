"""Game 2: the command icons of the eight fights (殴ル ケル ツボ突キ ...) and of chapters 2 and 3 -> English.

The fights (the scenes without a numbered label group, see FIGHTS) bring their own icon sheet: raw sprite cells
$190.. at the fight block's sector + 26, in the same icon layout as the normal commands (r2_icons). Most cells
are unlike the normal sheet's, so r2_icons' search never matched them (v1.0 left them Japanese). Each sheet is patched
by position; only cells that belong to an icon's lettering change.
build(D) -> (patches [(offset in D, bytes)], report)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_font, r2_icons

LAYOUT = [(0x190, 0x1A0, 0), (0x194, 0x1A4, 0), (0x198, 0x1A8, 0), (0x19C, 0x1AC, 0), (0x1B0, 0x1A1, 1), (0x1B4, 0x1A5, 1)]
FIGHTS = [   # first sector of the block, icons in LAYOUT order
    (13281, ['PUNCH', 'KICK', 'JAB', 'HOT', 'COLD', 'CAKE']),            # Kuno; hot / cold water
    (19804, ['PUNCH', 'KICK', 'BITE', 'BRA', 'PANTY', 'BOARD']),         # the shark
    (22435, ['PUNCH', 'KICK', 'MELON', 'SAND', 'SHAMPOO', 'POKE']),      # Cologne
    (25579, ['EAT', 'MEAT', 'FISH', 'VEG', 'SAKE']),                     # the eating match
    (27097, ['WHISK', 'SCOOP', 'MATCHA', 'KETTLE']),                     # tea ceremony
    (27913, ['PUNCH', 'KICK', 'PINS', 'VASE', 'FLOWER', 'GLASSES']),     # Mousse
    (34957, ['PUNCH', 'KICK', 'CHOP', 'SLAP']),                          # Happosai
    (36232, ['KICK', 'CHAIN', 'COLD', 'HOT', 'THINK']),                  # Sanpakutei
]
# The normal commands: each chapter program has its own sheet (cell $190 = its sector + 34, cell 1). r2_icons patches
# every copy of chapter 1's cells; chapters 2 and 3 have other pictures, so v1.0 left parts of their icons Japanese.
CHAPTERS = [16399, 30343]
COMMANDS = ['LOOK', 'TALK', 'TOUCH', 'THINK', 'FIGHT', 'MOVE']
X0, X1, Y0 = 12, 43, 3             # panel interior
TEXT_Y = 5
# 3-pixel-wide capitals (M, W: 5) for words of more than 5 letters
NARROW = {k: v.split() for k, v in dict(
    A='.#. #.# #.# ### #.# #.# #.#', C='.## #.. #.. #.. #.. #.. .##', E='### #.. #.. ##. #.. #.. ###',
    F='### #.. #.. ##. #.. #.. #..', G='.## #.. #.. #.# #.# #.# .##', H='#.# #.# #.# ### #.# #.# #.#',
    K='#.# #.# #.# ##. #.# #.# #.#', L='#.. #.. #.. #.. #.. #.. ###', M='#...# ##.## #.#.# #.#.# #...# #...# #...#',
    O='.#. #.# #.# #.# #.# #.# .#.', P='##. #.# #.# ##. #.. #.. #..', R='##. #.# #.# ##. #.# #.# #.#',
    S='.## #.. #.. .#. ..# ..# ##.', T='### .#. .#. .#. .#. .#. .#.',
    W='#...# #...# #...# #.#.# #.#.# ##.## #...#').items()}


def mask(word):
    if len(word) <= 5: return r2_icons.text_mask(word)
    cols = []
    for ch in word:
        g = np.array([[c == '#' for c in r] for r in NARROW[ch]])
        cols += [g, np.zeros((7, 1), bool)]
    return np.concatenate(cols[:-1], 1)


LOW = {'FISH': 16}                # 魚: its last strokes hang down to row 15, among the picture's (other) colours


def lettering(a, word=''):
    """Pixels of the Japanese word: 8-connected groups of the letter colours (2, 4, 6) that start in the word's rows
    and end above the picture."""
    H = np.zeros_like(a, bool); H[Y0:, X0:X1] = np.isin(a[Y0:, X0:X1], (2, 4, 6))
    seen = np.zeros_like(H); out = np.zeros_like(H)
    for y in range(Y0, 13):
        for x in range(X0, X1):
            if not H[y, x] or seen[y, x]: continue
            comp = []; st = [(y, x)]; seen[y, x] = True
            while st:
                p, q = st.pop(); comp.append((p, q))
                for i in range(p - 1, p + 2):
                    for j in range(q - 1, q + 2):
                        if 0 <= i < 32 and 0 <= j < 48 and H[i, j] and not seen[i, j]: seen[i, j] = True; st.append((i, j))
            if max(p for p, _ in comp) <= 17:
                for p, q in comp: out[p, q] = True
            else:
                for p, q in comp:
                    if p <= 13: out[p, q] = True          # touches the picture: only the word's rows
    low = LOW.get(word, 0)
    out[:low] |= H[:low]
    return out


def new_icon(a, word):
    bg = a[Y0, X0 + 1]; b = a.copy(); b[lettering(a, word)] = bg
    m = mask(word); w = m.shape[1]; x = (X0 + X1 - w) // 2
    assert x >= X0 and x + w + 1 <= X1, (word, w)
    sh = np.zeros_like(a, bool); ink = np.zeros_like(a, bool)
    ink[TEXT_Y:TEXT_Y + 7, x:x + w] = m; sh[TEXT_Y + 1:TEXT_Y + 8, x + 1:x + 1 + w] = m
    b[sh & ~ink] = r2_icons.SHADE; b[ink] = r2_icons.INK
    return b


def build(D):
    patches = []
    sheets = [((sec + 26) * 2048, words) for sec, words in FIGHTS] + [((s + 34) * 2048 + 128, COMMANDS) for s in CHAPTERS]
    for o, words in sheets:
        V = bytes(0x190 * 128) + bytes(D[o:o + 0x30 * 128])
        for word, (bl, st, l) in zip(words, LAYOUT):
            lay = r2_icons.icon_layout(bl, st, l)
            a = r2_icons.compose(V, lay, 48, 32)
            assert (a[1, 9:40] == 6).all() and a[Y0, X0 + 1] == 7, (o, word, 'not an icon')
            b = new_icon(a, word)
            for c, x, y in lay:
                # every cell, changed or not: a few equal a normal icon's cell, which r2_icons patched by search
                patches.append((o + (c - 0x190) * 128, r2_icons.px_cell(b[y:y + 16, x:x + 16])))
    return patches, ['fight + chapter 2/3 icons: %d icons, %d cells in %d sheets' % (sum(len(w) for _, w in sheets), len(patches), len(sheets))]
