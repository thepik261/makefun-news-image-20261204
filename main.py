#!/usr/bin/env python3
"""THE WORLD TODAY - front page summing up Friday 4 December 2026.

Pure Python standard library. Draws a 1024x1024 newspaper front page to
/output/entry.png (or argv[1] when given). Deterministic: no time, no
randomness, no network. Stories verified against reporting published on
4 December 2026 (Reuters, KCNA via Reuters, Indian press roundups of the
day, AFAD, Senate Banking Committee coverage).
"""
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024
INK = (18, 18, 18)
PAPER = (255, 253, 246)
RED = (176, 30, 36)
BLUE = (29, 78, 137)
GREY = (96, 96, 96)
LIGHT = (238, 236, 228)
GOLD = (198, 158, 40)
SKY = (168, 208, 226)
SKY_DARK = (74, 110, 138)
SUN = (232, 148, 52)
GREEN = (46, 110, 62)
BROWN = (122, 84, 52)

# 5x7 bitmap font, uppercase + digits + punctuation.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    '$': ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '>': ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    '<': ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    '•': (".....", ".....", ".##..", ".##..", ".##..", ".....", "....."),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_w, scale):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self):
        self.buf = bytearray(PAPER * (W * H))

    def _set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self._set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            inner = int(math.sqrt(max(0, (r - t) * (r - t) - dy * dy))) if abs(dy) < r - t else 0
            self.hline(cx - dx, cy + dy, dx - inner, c)
            self.hline(cx + inner + 1, cy + dy, dx - inner, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for y in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2)), ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= y < max(ay, by):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                self.hline(int(min(xs)), y, int(max(xs)) - int(min(xs)) + 1, c)

    def text(self, x, y, s, scale, c=INK):
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '#':
                        self.rect(x + col * scale, y + r * scale, scale, scale, c)
            x += 6 * scale
        return x

    def text_c(self, cx, y, s, scale, c=INK):
        return self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, max_w, c=INK, lh=None):
        lh = lh or (7 * scale + 4)
        for line in wrap(s, max_w, scale):
            self.text(x, y, line, scale, c)
            y += lh
        return y

    def png_bytes(self):
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            raw += self.buf[y * W * 3:(y + 1) * W * 3]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(kind, data):
            out = struct.pack('>I', len(data)) + kind + data
            return out + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)

        ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
                + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- illustrations
def draw_train_dawn(cv, x, y, w, h):
    """Dawn sky, sun, hills, a train crossing home at first light."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y, w, h // 3, SKY_DARK)
    cv.rect(x, y + h // 3, w, h // 6, (236, 164, 92))
    cv.circle(x + int(w * 0.78), y + int(h * 0.30), 26, SUN)
    cv.triangle([(x, y + h), (x + int(w * 0.35), y + int(h * 0.55)),
                 (x + int(w * 0.62), y + h)], (58, 96, 74))
    cv.triangle([(x + int(w * 0.45), y + h), (x + int(w * 0.8), y + int(h * 0.48)),
                 (x + w, y + h)], (40, 76, 58))
    # ground + rails
    cv.rect(x, y + int(h * 0.78), w, h - int(h * 0.78), (52, 48, 44))
    cv.hline(x, y + int(h * 0.82), w, INK, 3)
    cv.hline(x, y + int(h * 0.90), w, INK, 3)
    # train
    tx, ty, tw, th = x + 18, y + int(h * 0.52), w - 36, int(h * 0.26)
    cv.rect(tx, ty, tw, th, RED)
    cv.rect(tx, ty, tw, 6, (120, 20, 24))
    for i in range(5):
        wx = tx + 12 + i * ((tw - 24) // 5)
        cv.rect(wx, ty + 12, 22, 18, (255, 244, 200))
    cv.rect(tx + tw - 26, ty + 8, 14, th - 16, INK)
    for i in range(4):
        cx = tx + 22 + i * ((tw - 44) // 3)
        cv.circle(cx, ty + th + 4, 7, INK)
        cv.circle(cx, ty + th + 4, 3, GREY)
    # small flags on the train roof
    cv.vline(tx + 14, ty - 16, 16, INK, 2)
    cv.rect(tx + 16, ty - 16, 14, 9, RED)
    cv.vline(tx + tw - 30, ty - 16, 16, INK, 2)
    cv.rect(tx + tw - 28, ty - 16, 14, 9, BLUE)


def draw_mall(cv, x, y, w, h):
    """Shopping centre hit: roof, smoke, flame."""
    cv.rect(x, y, w, h, (214, 226, 232))
    cv.rect(x, y + int(h * 0.78), w, h - int(h * 0.78), (96, 96, 96))
    bx, by, bw, bh = x + 14, y + int(h * 0.34), w - 28, int(h * 0.44)
    cv.rect(bx, by, bw, bh, (176, 176, 168))
    cv.rect(bx, by, bw, 6, INK)
    for i in range(4):
        cv.rect(bx + 8 + i * ((bw - 16) // 4), by + 10, 18, 10, (255, 244, 200))
    cv.rect(bx + 8, by + bh - 10, bw - 16, 10, (120, 120, 112))
    # flame on the roof
    fbase = by
    cv.triangle([(bx + bw // 2 - 14, fbase), (bx + bw // 2, fbase - 18),
                 (bx + bw // 2 + 14, fbase)], (232, 120, 30))
    cv.triangle([(bx + bw // 2 - 7, fbase), (bx + bw // 2, fbase - 9),
                 (bx + bw // 2 + 7, fbase)], (250, 200, 60))
    # smoke, kept inside the box
    cv.circle(bx + bw // 2 - 30, by - 6, 7, (120, 120, 120))
    cv.circle(bx + bw // 2 + 26, by - 4, 8, (150, 150, 150))


def draw_parliament(cv, x, y, w, h):
    """Parliament building: colonnade, entablature, dome, flag."""
    cv.rect(x, y, w, h, (214, 226, 232))
    ground = y + int(h * 0.82)
    cv.rect(x, ground, w, h - int(h * 0.82), (96, 96, 96))
    cx = x + w // 2
    plat = ground - 4
    col_h = int(h * 0.30)
    entab = plat - col_h
    # building body
    cv.rect(cx - 120, entab, 240, col_h, (216, 208, 188))
    # colonnade: dark columns on the light body
    for i in range(7):
        colx = cx - 105 + i * 32
        cv.rect(colx, entab + 2, 7, col_h - 2, INK)
    # entablature
    cv.rect(cx - 126, entab - 5, 252, 5, (150, 116, 74))
    # dome on the entablature
    cv.ellipse(cx, entab - 5, 48, 15, (178, 140, 92))
    cv.rect(cx - 48, entab - 7, 96, 4, (150, 116, 74))
    # flag on the dome
    cv.vline(cx, y + 2, entab - 20 - y + 2, INK, 2)
    cv.rect(cx + 2, y + 2, 24, 9, (255, 153, 51))
    cv.rect(cx + 2, y + 11, 24, 9, (19, 136, 8))
    # steps
    cv.rect(cx - 126, plat, 252, 4, (150, 116, 74))


def draw_tents(cv, x, y, w, h):
    """Flooded camp: tents, rain, standing water."""
    cv.rect(x, y, w, h, (186, 206, 214))
    cv.rect(x, y + int(h * 0.72), w, h - int(h * 0.72), (90, 130, 160))
    for i, tx in enumerate((x + 8, x + w // 2 - 26, x + w - 62)):
        tw = 56
        cv.triangle([(tx, y + int(h * 0.72)), (tx + tw // 2, y + int(h * 0.30)),
                     (tx + tw, y + int(h * 0.72))],
                    ((210, 190, 160), (190, 170, 140), (224, 204, 172))[i])
        cv.triangle([(tx + tw // 2 - 8, y + int(h * 0.72)), (tx + tw // 2, y + int(h * 0.52)),
                     (tx + tw // 2 + 8, y + int(h * 0.72))], INK)
    for i in range(8):
        rx = x + 12 + (i * 37) % (w - 20)
        ry = y + 6 + (i * 23) % int(h * 0.5)
        cv.line(rx, ry, rx - 5, ry + 12, BLUE, 2)


def draw_chip(cv, x, y, w, h):
    """AI chip under scrutiny, sized to the box."""
    cv.rect(x, y, w, h, (214, 226, 232))
    cx, cy = x + w // 2, y + h // 2
    s = h - 10
    cv.rect(cx - s // 2, cy - s // 2, s, s, INK)
    cv.rect(cx - s // 2 + 5, cy - s // 2 + 5, s - 10, s - 10, (40, 44, 52))
    cv.text(cx - text_width('AI', 2) // 2, cy - 7, 'AI', 2, (255, 244, 200))
    for i in range(3):
        px = cx - s // 2 + 6 + i * ((s - 12) // 2)
        cv.vline(px, cy - s // 2 - 6, 6, INK, 2)
        cv.vline(px, cy + s // 2, 6, INK, 2)
        py = cy - s // 2 + 6 + i * ((s - 12) // 2)
        cv.hline(cx - s // 2 - 6, py, 6, INK, 2)
        cv.hline(cx + s // 2, py, 6, INK, 2)


def draw_medal(cv, x, y, w, h):
    """Peace prize medal and ribbon, sized to the box."""
    cv.rect(x, y, w, h, (214, 226, 232))
    cx = x + w // 2
    r = int(h * 0.30)
    cy = y + h // 2 + 6
    cv.triangle([(cx - 20, y + 4), (cx, cy - r + 2), (cx - 6, y + 4)], RED)
    cv.triangle([(cx + 20, y + 4), (cx, cy - r + 2), (cx + 6, y + 4)], BLUE)
    cv.circle(cx, cy, r, GOLD)
    cv.ring(cx, cy, r, (150, 116, 20), 2)
    cv.circle(cx, cy, max(3, r // 2), (255, 244, 200))

def draw_quake(cv, x, y, w, h):
    """Seismograph zigzag over cracked ground."""
    cv.rect(x, y, w, h, (214, 226, 232))
    pts = [(x + 6, y + h // 2), (x + 18, y + h // 2), (x + 26, y + h // 2 - 22),
           (x + 34, y + h // 2 + 20), (x + 42, y + h // 2 - 30), (x + 50, y + h // 2 + 12),
           (x + 58, y + h // 2), (x + w - 6, y + h // 2)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED, 2)
    cv.rect(x, y + int(h * 0.74), w, h - int(h * 0.74), (122, 84, 52))
    cv.line(x + w // 3, y + int(h * 0.74), x + w // 3 + 8, y + h - 4, INK, 2)
    cv.line(x + 2 * w // 3, y + int(h * 0.74), x + 2 * w // 3 - 8, y + h - 4, INK, 2)


# ---------------------------------------------------------------- layout
def rule(cv, y, t=2):
    cv.hline(30, y, W - 60, INK, t)


def kicker(cv, x, y, s):
    return cv.text(x, y, s, 2, RED)


def headline(cv, x, y, s, scale, max_w):
    lines = wrap(s, max_w, scale)
    for ln in lines:
        cv.text(x, y, ln, scale, INK)
        y += 7 * scale + 5
    return y


def story_block(cv, x, y, w, kick, head, deck, draw, img_h, head_scale=4):
    kicker(cv, x, y, kick)
    y += 20
    y = headline(cv, x, y, head, head_scale, w)
    y += 6
    draw(cv, x, y, w, img_h)
    y += img_h + 8
    y = cv.para(x, y, deck, 2, w, INK)
    return y


def build():
    cv = Canvas()
    cv.rect(8, 8, W - 16, H - 16, INK)
    cv.rect(11, 11, W - 22, H - 22, PAPER)

    # ---- masthead
    cv.text_c(W // 2, 34, 'THE WORLD TODAY', 8, INK)
    cv.hline(30, 106, 250, RED, 3)
    cv.hline(W - 280, 106, 250, RED, 3)
    cv.text_c(W // 2, 96, 'FRIDAY, 4 DECEMBER 2026', 3, RED)
    cv.text_c(W // 2, 128, "THE WORLD'S NEWS IN ONE IMAGE", 2, GREY)
    rule(cv, 152, 4)
    rule(cv, 158, 1)

    # ---- lead story: Kim comes home
    ly = 172
    draw_train_dawn(cv, 30, ly + 8, 300, 250)
    cv.text(30, ly + 266, 'KIM RIDES HOME AT DAWN', 1, GREY)
    tx = 352
    kicker(cv, tx, ly, 'ASIA - BEIJING TO PYONGYANG')
    hy = headline(cv, tx, ly + 22, 'KIM COMES HOME AT DAWN', 4, 964 - 352)
    hy += 4
    hy = cv.para(tx, hy,
                 "NORTH KOREA'S LEADER CROSSES THE BORDER AT DAWN ON FRIDAY, "
                 "ENDING HIS FIRST STATE VISIT TO CHINA IN 44 YEARS. AFTER "
                 "TALKS WITH XI JINPING IN BEIJING, KIM SAYS THE TRIP LIFTED "
                 "TIES TO A 'NEW HIGHER STAGE'.", 2, 964 - 352)
    hy += 8
    cv.hline(tx, hy, 964 - 352, LIGHT, 2)
    cv.text(tx, hy + 10, "XI CALLED FOR MORE TRADE AND CROSS-BORDER PROJECTS.",
            2, GREY)
    rule(cv, 456, 2)

    # ---- row 2: Kyiv + India
    ry = 470
    story_block(cv, 30, ry, 472, 'EUROPE - UKRAINE',
                'MISSILE HITS KYIV MALL; FOUR KILLED',
                "A RUSSIAN MISSILE STRIKES THE ROOF OF A SHOPPING CENTRE "
                "IN OBOLON AND SETS IT ABLAZE, THE THIRD DAY OF HEAVY "
                "ATTACKS ON THE CAPITAL.", draw_mall, 64)
    story_block(cv, 522, ry, 472, 'ASIA - NEW DELHI',
                "INDIA PASSES WOMEN'S QUOTA BILLS",
                "PARLIAMENT CLEARS THE DELIMITATION BILL AND THE WOMEN'S "
                "RESERVATION BILL. THE HOUSE WILL GROW TO 850 SEATS, A "
                "THIRD OF THEM RESERVED FOR WOMEN.", draw_parliament, 64)
    rule(cv, 714, 2)

    # ---- row 3: Gaza, Nvidia, Nobel, Quake
    ry = 728
    col_w, gap = 232, 10
    xs = [30, 30 + col_w + gap, 30 + 2 * (col_w + gap), 30 + 3 * (col_w + gap)]
    story_block(cv, xs[0], ry, col_w, 'MIDDLE EAST - GAZA',
                'STORM FLOODS GAZA CAMPS',
                "HEAVY RAIN FLOODS DISPLACEMENT CAMPS AND DAMAGES 20,000 "
                "TENTS.", draw_tents, 48, 3)
    story_block(cv, xs[1], ry, col_w, 'TECH - WASHINGTON',
                'SENATORS GRILL NVIDIA CHIEF',
                "JENSEN HUANG FACES THE SENATE OVER AI CHIPS REACHING "
                "CHINA.", draw_chip, 48, 3)
    story_block(cv, xs[2], ry, col_w, 'OSLO - WASHINGTON',
                "TRUMP: NOBEL PRIZE 'POLITICAL'",
                "NORWAY OUSTS THE PEACE PRIZE CHAIR. TRUMP CALLS THE AWARD "
                "POLITICAL.", draw_medal, 48, 3)
    story_block(cv, xs[3], ry, col_w, 'TURKEY - ANKARA',
                'QUAKE SHAKES CENTRAL TURKEY',
                "A MAGNITUDE 5.5 EARTHQUAKE STRIKES CORUM AND IS FELT IN "
                "ANKARA.", draw_quake, 48, 3)
    rule(cv, 968, 2)

    # ---- footer briefs
    cv.text(30, 978, 'IN BRIEF:', 2, RED)
    bx = 30 + text_width('IN BRIEF: ', 2)
    cv.text(bx, 978,
            "FRANCE'S HOTTEST YEAR ON RECORD - STRONGEST EL NINO PEAKS",
            2, INK)
    cv.text(30, 998,
            'GUKESH DRAWS GAME 7 - U.N. SEEKS $2.8BN FOR HORN OF AFRICA',
            2, INK)
    return cv


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else '/output/entry.png'
    cv = build()
    data = cv.png_bytes()
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, 'wb') as f:
        f.write(data)
    os.chmod(out, 0o644)
    print('wrote %s (%d bytes)' % (out, len(data)))


if __name__ == '__main__':
    main()
