"""draw_poster.py — draws THE WORLD IN ONE DAY, Sunday 29 November 2026.

Pure Python 3.13 stdlib (no PIL, no network). Renders a 1024x1024
broadsheet poster from a 5x7 bitmap font and flat vector scenes, and
encodes it as a deterministic PNG (fixed zlib level, no timestamps).

All text, dates and story data in this file were written fresh in this
session from web research on 29 Nov 2026; nothing is copied from the
kit starter or from any other entry.
"""

import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph: 7 rows of 5 chars, '#' = ink, '.' = empty.
# Uppercase, lowercase, digits and the punctuation this poster needs.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01000", "01110", "01000", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("00100", "00100", "01110", "00100", "00100", "00100", "00010"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '—': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '·': ("00000", "00000", "01100", "01100", "00000", "00000", "00000"),
    '•': ("00000", "00100", "01110", "01110", "01110", "00100", "00000"),
    '°': ("01100", "10010", "01100", "00000", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '→': ("00000", "00100", "00010", "11111", "00010", "00100", "00000"),
    '’': ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '“': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '”': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(s, scale):
    """Pixel width of s at the given scale (6 px advance per char)."""
    return len(s) * 6 * scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w=W, h=H, bg=(248, 244, 232)):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.buf[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, lw=1):
        self.fill_rect(x, y, w, lw, color)
        self.fill_rect(x, y + h - lw, w, lw, color)
        self.fill_rect(x, y, lw, h, color)
        self.fill_rect(x + w - lw, y, lw, h, color)

    def hline(self, x0, x1, y, color, lw=1):
        if x1 < x0:
            x0, x1 = x1, x0
        self.fill_rect(x0, y, x1 - x0 + 1, lw, color)

    def vline(self, x, y0, y1, color, lw=1):
        if y1 < y0:
            y0, y1 = y1, y0
        self.fill_rect(x, y0, lw, y1 - y0 + 1, color)

    def line(self, x0, y0, x1, y1, color, lw=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - lw // 2, y0 - lw // 2, lw, lw, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        # Filled circle via horizontal spans.
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, lw=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            dx2 = int(max(0, (r - lw) * (r - lw) - dy * dy) ** 0.5) if abs(dy) < r - lw else 0
            self.fill_rect(cx - dx, cy + dy, dx - dx2, 1, color)
            self.fill_rect(cx + dx2 + 1, cy + dy, dx - dx2, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle via scanlines.
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        def interp(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(ax, ay, bx, by, y)
                xb = interp(ax, ay, cx, cy, y)
            else:
                xa = interp(bx, by, cx, cy, y)
                xb = interp(ax, ay, cx, cy, y)
            if xa > xb:
                xa, xb = xb, xa
            self.fill_rect(int(xa), y, int(xb) - int(xa) + 1, 1, color)

    def text(self, x, y, s, scale, color):
        """Draw s with its top-left at (x, y). Unknown chars become '?'."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                glyph = FONT['?']
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == '1':
                        self.fill_rect(cx + col_i * scale, y + row_i * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx

    def text_bold(self, x, y, s, scale, color):
        """Scale-1 text drawn twice, 1 px apart vertically: thicker
        strokes, easier to read at small sizes. Only for scale 1."""
        assert scale == 1, "text_bold is for scale 1 only"
        self.text(x, y, s, scale, color)
        self.text(x, y + 1, s, scale, color)

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def text_right(self, x, y, s, scale, color):
        self.text(x - text_width(s, scale), y, s, scale, color)

    def para(self, x, y, s, max_w, scale, color, leading=None):
        """Wrapped paragraph; returns y just below the last line."""
        lh = 7 * scale + (2 if leading is None else leading)
        for line in wrap_text(s, max_w, scale):
            self.text(x, y, line, scale, color)
            y += lh
        return y

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)  # filter: none
            raw += self.buf[yy * stride:(yy + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- colors
INK = (26, 26, 26)
PAPER = (248, 244, 232)
PANEL_BG = (255, 253, 245)
RED = (185, 28, 28)
NAVY = (20, 33, 61)
GRAY = (90, 88, 80)
LIGHT = (216, 210, 192)
GREEN = (22, 101, 52)
AMBER = (180, 120, 10)
BLUE = (30, 80, 160)
SKY = (205, 225, 240)


def chip(c, x, y, label, bg, fg=(255, 255, 255)):
    """Small tag chip; returns its width."""
    w = text_width(label, 1) + 10
    c.fill_rect(x, y, w, 13, bg)
    c.text(x + 5, y + 3, label, 1, fg)
    return w


# ---------------------------------------------------------------- scenes
# Each scene draws a flat vector vignette inside box (x, y, w, h).

def scene_spain(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (246, 226, 180))
    # sun
    c.circle(x + w - 26, y + 22, 12, (240, 180, 40))
    # ballot box: red-yellow-red stripes
    bx, by, bw, bh = x + w // 2 - 52, y + h - 58, 104, 52
    c.fill_rect(bx, by, bw, 14, (200, 40, 40))
    c.fill_rect(bx, by + 14, bw, 20, (245, 200, 60))
    c.fill_rect(bx, by + 34, bw, 18, (200, 40, 40))
    c.fill_rect(bx - 6, by - 6, bw + 12, 8, (120, 30, 30))
    # ballot paper going in
    c.fill_rect(bx + 34, by - 34, 34, 30, (255, 255, 255))
    c.rect(bx + 34, by - 34, 34, 30, INK, 1)
    c.line(bx + 40, by - 22, bx + 48, by - 14, (22, 101, 52), 3)
    c.line(bx + 48, by - 14, bx + 62, by - 28, (22, 101, 52), 3)
    # ground line
    c.hline(x, x + w - 1, y + h - 6, (140, 110, 60), 2)


def scene_israel(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (214, 228, 240))
    # two flags
    c.fill_rect(x + 18, y + 14, 46, 30, (255, 255, 255))
    c.rect(x + 18, y + 14, 46, 30, INK, 1)
    c.fill_rect(x + 18, y + 20, 46, 4, (40, 90, 180))
    c.fill_rect(x + 18, y + 34, 46, 4, (40, 90, 180))
    c.fill_rect(x + w - 64, y + 14, 46, 30, (255, 255, 255))
    c.rect(x + w - 64, y + 14, 46, 30, INK, 1)
    c.fill_rect(x + w - 64, y + 20, 46, 4, (40, 90, 180))
    c.fill_rect(x + w - 64, y + 34, 46, 4, (40, 90, 180))
    # table
    c.fill_rect(x + w // 2 - 70, y + h - 34, 140, 10, (120, 84, 50))
    c.fill_rect(x + w // 2 - 64, y + h - 24, 8, 20, (90, 62, 34))
    c.fill_rect(x + w // 2 + 56, y + h - 24, 8, 20, (90, 62, 34))
    # two figures shaking hands across the table
    c.circle(x + w // 2 - 46, y + h - 62, 12, (60, 60, 60))
    c.fill_rect(x + w // 2 - 58, y + h - 50, 24, 18, (30, 60, 120))
    c.circle(x + w // 2 + 46, y + h - 62, 12, (80, 70, 60))
    c.fill_rect(x + w // 2 + 34, y + h - 50, 24, 18, (120, 40, 40))
    c.line(x + w // 2 - 34, y + h - 44, x + w // 2 + 34, y + h - 44, INK, 2)


def scene_india(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (238, 228, 200))
    # tricolor band at top
    c.fill_rect(x, y, w, 8, (255, 153, 51))
    c.fill_rect(x, y + 8, w, 8, (255, 255, 255))
    c.fill_rect(x, y + 16, w, 8, (19, 136, 8))
    # parliament building: dome + columns
    bx, by = x + w // 2, y + h - 8
    c.fill_rect(bx - 70, by - 34, 140, 34, (175, 145, 95))
    c.fill_rect(bx - 78, by - 40, 156, 6, (140, 112, 70))
    for dx in (-56, -28, 0, 28, 56):
        c.fill_rect(bx + dx - 5, by - 34, 10, 34, (225, 205, 165))
    c.circle(bx, by - 40, 22, (140, 112, 70))
    c.fill_rect(bx - 22, by - 44, 44, 6, (170, 146, 108))
    c.fill_rect(bx - 2, by - 58, 4, 14, (120, 100, 60))


def scene_brazil(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (200, 225, 190))
    # plane flying up-right
    c.triangle(x + 16, y + h - 8, x + w - 20, y + 8, x + w - 44, y + 14, (60, 90, 140))
    c.triangle(x + 24, y + h - 18, x + 58, y + h - 10, x + 40, y + h - 4, (60, 90, 140))
    c.fill_rect(x + 12, y + h - 12, 44, 5, (60, 90, 140))
    # coins / money trail
    for dx, dy in ((26, 12), (42, 20)):
        c.circle(x + dx, y + dy, 5, (230, 190, 60))
        c.text(x + dx - 2, y + dy - 3, "$", 1, (120, 90, 10))
    # dashed path
    for i in range(4):
        c.fill_rect(x + 20 + i * 14, y + h - 24 - i * 3, 8, 2, GRAY)


def scene_france(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (226, 224, 238))
    # tricolor
    c.fill_rect(x, y, w // 3, h, (0, 85, 164))
    c.fill_rect(x + w // 3, y, w // 3, h, (255, 255, 255))
    c.fill_rect(x + 2 * w // 3, y, w, h, (239, 65, 53))
    # Eiffel silhouette
    bx = x + w // 2
    c.triangle(bx - 14, y + h, bx, y + 4, bx + 14, y + h, (40, 40, 48))
    c.fill_rect(bx - 18, y + h - 4, 36, 4, (40, 40, 48))
    c.fill_rect(bx - 12, y + h - 14, 24, 3, (40, 40, 48))
    # flame / flare
    c.triangle(bx + 30, y + 14, bx + 44, y + 30, bx + 26, y + 32, (240, 140, 30))
    c.triangle(bx - 44, y + 22, bx - 30, y + 38, bx - 48, y + 40, (240, 140, 30))


def scene_ukraine(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (30, 90, 170))
    c.fill_rect(x, y + h // 2, w, h - h // 2, (245, 200, 40))
    # shield
    sx, sy = x + w // 2, y + h // 2
    c.fill_rect(sx - 16, sy - 13, 32, 24, (255, 255, 255))
    c.rect(sx - 16, sy - 13, 32, 24, INK, 1)
    c.triangle(sx - 16, sy + 11, sx + 16, sy + 11, sx, sy + 19, (255, 255, 255))
    # burst star
    for dx, dy in ((-9, -7), (0, -10), (9, -7)):
        c.line(sx, sy - 2, sx + dx, sy + dy, (200, 30, 30), 2)
    c.circle(sx, sy - 2, 3, (200, 30, 30))


def scene_syria(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (232, 222, 200))
    # prison wall + bars
    c.fill_rect(x, y, w, h, (120, 110, 96))
    for dx in range(0, w, 22):
        c.fill_rect(x + dx + 6, y, 6, h, (60, 55, 48))
    # open door of light
    dx0 = x + w // 2 - 26
    c.fill_rect(dx0, y + 10, 52, h - 10, (250, 230, 160))
    c.rect(dx0, y + 10, 52, h - 10, INK, 2)
    c.circle(x + w // 2, y + h // 2, 8, (240, 180, 40))
    # figure walking out
    c.circle(x + w // 2, y + h - 26, 6, INK)
    c.fill_rect(x + w // 2 - 3, y + h - 20, 6, 14, INK)


def scene_dwp(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (210, 220, 235))
    # monitor
    mx, my, mw, mh = x + w // 2 - 40, y + 5, 80, 24
    c.fill_rect(mx, my, mw, mh, (30, 40, 60))
    c.rect(mx, my, mw, mh, INK, 1)
    c.fill_rect(mx + 3, my + 3, mw - 6, mh - 6, (180, 220, 200))
    c.fill_rect(mx + 28, my + mh, 24, 4, (30, 40, 60))
    c.fill_rect(mx + 18, my + mh + 4, 44, 3, (30, 40, 60))
    # warning triangle
    tx, ty = mx + mw // 2, my + mh // 2
    c.triangle(tx - 8, ty + 6, tx + 8, ty + 6, tx, ty - 7, (230, 170, 20))
    c.fill_rect(tx - 1, ty - 4, 2, 6, INK)
    c.fill_rect(tx - 1, ty + 3, 2, 2, INK)


def scene_pant(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (210, 235, 200))
    # pitch
    c.fill_rect(x, y + h - 8, w, 8, (190, 160, 100))
    # stumps
    for dx in (-8, 0, 8):
        c.fill_rect(x + w // 2 + dx - 2, y + h - 22, 4, 14, (240, 210, 120))
    c.fill_rect(x + w // 2 - 12, y + h - 24, 24, 2, (240, 210, 120))
    # bat swung up
    c.line(x + 26, y + h - 10, x + 66, y + 8, (150, 110, 60), 5)
    # ball flying
    c.circle(x + w - 26, y + 10, 6, (200, 40, 40))
    # "6" marker
    c.text(x + w - 46, y + 4, "6", 2, RED)


def scene_australia(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (200, 215, 235))
    # flag pole + flag
    c.fill_rect(x + 12, y + 4, 3, h - 4, INK)
    c.fill_rect(x + 15, y + 4, 44, 20, (0, 40, 120))
    for dx, dy in ((6, 4), (14, 8), (26, 14), (34, 8), (38, 16)):
        c.fill_rect(x + 15 + dx, y + 4 + dy, 2, 2, (255, 255, 255))
    # parliament house silhouette
    bx = x + w - 52
    c.fill_rect(bx - 30, y + h - 12, 60, 12, (180, 180, 170))
    c.triangle(bx - 30, y + h - 12, bx + 30, y + h - 12, bx, y + h - 26, (150, 150, 140))
    c.fill_rect(bx - 1, y + h - 34, 2, 8, INK)
    c.circle(bx, y + h - 35, 3, (240, 200, 60))


def scene_ship(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (200, 225, 235))
    # containers
    cols = [(220, 60, 60), (40, 110, 170), (230, 170, 40)]
    for i, col in enumerate(cols):
        c.fill_rect(x + 14 + i * 38, y + 4, 34, 14, col)
        c.rect(x + 14 + i * 38, y + 4, 34, 14, INK, 1)
    # hull
    c.triangle(x + 10, y + h - 16, x + w - 10, y + h - 16, x + w - 26, y + h - 2, (30, 60, 100))
    c.fill_rect(x + 10, y + h - 16, w - 36, 6, (30, 60, 100))
    # waves
    for i in range(4):
        c.fill_rect(x + 12 + i * 40, y + h - 4, 24, 2, (60, 130, 180))


def scene_aap(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (235, 225, 205))
    # podium
    c.fill_rect(x + w // 2 - 26, y + h - 14, 52, 14, (120, 70, 40))
    c.fill_rect(x + w // 2 - 30, y + h - 17, 60, 3, (90, 50, 30))
    # figure + mic
    c.circle(x + w // 2, y + 9, 8, (60, 60, 60))
    c.fill_rect(x + w // 2 - 11, y + 17, 22, 8, (40, 80, 140))
    c.line(x + w // 2 + 14, y + 20, x + w // 2 + 22, y + 12, INK, 2)
    c.circle(x + w // 2 + 23, y + 11, 3, INK)
    # speech lines
    for i, ln in enumerate((22, 16)):
        c.fill_rect(x + 10, y + 8 + i * 8, ln, 2, RED)


def scene_indiabloc(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (225, 230, 215))
    # benches: two rows of seats
    for row, ry in enumerate((y + 12, y + 26)):
        for i in range(5):
            sx = x + 16 + i * 32
            c.fill_rect(sx, ry, 22, 8, (60, 100, 160) if (i + row) % 2 else (200, 80, 60))
            c.circle(sx + 11, ry - 5, 4, (70, 60, 50))
    # raised hands
    c.line(x + 30, y + 6, x + 33, y + 2, INK, 2)
    c.line(x + w - 30, y + 6, x + w - 33, y + 2, INK, 2)

# ---------------------------------------------------------------- stories
# Every story happened, or was first reported, on Sunday 29 November 2026
# in some time zone (morning editions / overnight wires dated 29 Nov, or
# the event itself on 29 Nov). Sources are named on each story. Tags:
# CONFIRMED = officially confirmed; REPORTED = reported by a named source.

HEROES = [
    {
        "scene": scene_spain,
        "tag": "CONFIRMED",
        "tag_bg": GREEN,
        "headline": "SPAIN VOTES TODAY",
        "dek": "38.7m voters choose 350 Congress seats; 176 for a majority. "
               "Polls 09:00-20:00 CET. PP leads, about 31%, PSOE 29%, Vox 18% "
               "- Feijoo likely needs Vox to govern.",
        "source": "SOURCE: REUTERS / EL PAIS",
    },
    {
        "scene": scene_israel,
        "tag": "REPORTED",
        "tag_bg": AMBER,
        "headline": "NETANYAHU OFFERS RIVAL THE TOP JOB",
        "dek": "PM offers ex-military chief Gadi Eisenkot the premiership "
               "first in a rotation deal for a unity government. The two hold "
               "coalition talks today; the deal is stalled over rotation and "
               "compromises.",
        "source": "SOURCE: BBC / NYT",
    },
    {
        "scene": scene_india,
        "tag": "CONFIRMED",
        "tag_bg": GREEN,
        "headline": "DELHI REDRAWS THE MAP",
        "dek": "DMK backs the delimitation bill: Lok Sabha to grow 50% to a "
               "max 850 seats, a third reserved for women, state shares "
               "frozen 25 years. 97 MPs reseated; special session opens Monday.",
        "source": "SOURCE: NDTV / PTI",
    },
]

PANELS = [
    ("BRAZILIANS DUPED INTO PUTIN'S WAR",
     "NYT: men lured by high pay, tricked into fighting for Russia.",
     "NYT · REPORTED", scene_brazil),
    ("FAR-RIGHT VIGILANTES FUEL FRANCE UNREST",
     "Officials say vigilantes have inflamed the unrest in France.",
     "NYT · REPORTED", scene_france),
    ("UKRAINE'S DEEP STRIKES GROW",
     "Kyiv's long-range strikes grow in scale and scope across Russia.",
     "NYT · REPORTED", scene_ukraine),
    ("FREED FROM PRISON, STILL TRAPPED",
     "Freed from a notorious Syrian prison, but its terror holds him.",
     "NYT · REPORTED", scene_syria),
    ("DWP ATTACK CONFIRMED",
     "UK confirms the pensions outage was a deliberate cyber-attack.",
     "PA · REPORTED", scene_dwp),
    ("PANT PASSES STOKES",
     "Pant passes Ben Stokes as the top six-hitter in Test history.",
     "THE HINDU · CONFIRMED", scene_pant),
    ("CANBERRA JOINS CALL FOR PA VOTE",
     "Australia joins 8 nations urging the PA to vote in early 2027.",
     "PERTH NOW · REPORTED", scene_australia),
    ("INDIA RIDES SHIP-RECYCLING SURGE",
     "India set to gain as disruption sends more ships to its yards.",
     "BW BUSINESSWORLD · REPORTED", scene_ship),
    ("AAP: BILL KEEPS BJP IN POWER 25 YEARS",
     "AAP calls delimitation a bid to entrench BJP rule for 25 years.",
     "NEWSMRITI · REPORTED", scene_aap),
    ("INDIA BLOC TO OPPOSE BILL TOGETHER",
     "Opposition bloc agrees to jointly oppose the delimitation bills.",
     "INDIA TODAY · REPORTED", scene_indiabloc),
]

INDEX = [
    "Gukesh-Sindarov game 4 drawn; scores level 2-2 — CHESS.COM",
    "Wordle #1989, the Sunday puzzle — NYT / CNET",
    "BJP hails women's quota and delimitation reforms — DECCAN CHRONICLE",
    "Pension funds urged into India's venture capital — BW BUSINESSWORLD",
    "Kerala sets hygiene code for public toilets — METRO MALAYALAM",
    "Bharat rice reaches Supplyco at Rs 36 a kilo — METRO MALAYALAM",
    "Final polls: PP about 31%, PSOE 29%, Vox 18% — VOTE-SCOPE",
    "Peermade estate lockout lifted; work resumes 3 Dec — METRO MALAYALAM",
    "Kollengode people's library turns 80 — METRO MALAYALAM",
    "Karl Blake named Deputy Chief Judge from 7 Dec — METRO MALAYALAM",
    "Student-visa change: most new applicants can't add family — METRO MALAYALAM",
    "Kurrama, Pinikura dictionaries keep Pilbara tongues alive — METRO MALAYALAM",
    "Rowan Rex Rupesh to represent Victoria at nationals — METRO MALAYALAM",
    "Ex-engineer runs a climate-controlled mushroom farm — METRO MALAYALAM",
    "BRS, JDS, TDP, AIADMK also back the delimitation bill — DAILY JAGRAN",
    "Kanimozhi: Tamil Nadu would rise to 59 Lok Sabha MPs — INDIA TODAY",
    "DMK delegation met Amit Shah in Delhi — INDIA TODAY",
    "Vox campaigns on mass deportations, Spaniards first — DNN",
    "Sanchez: a PP-Vox win is 'a step backward' — DNN",
    "Vox could enter government for the first time since Franco — DNN",
    "Spain: polls open 09:00, close 20:00 CET; results in hours — REUTERS",
    "Parliament's special session opens Monday 30 Nov — LOK SABHA",
]

# (number, place, label, lon, lat, pin_dx, pin_dy) — dx/dy nudge pins apart
# where two cities would overlap on a 640x92 map.
PINS = [
    (1, "MADRID", "Spain votes", -3.7, 40.4, 0, 0),
    (2, "PARIS", "France unrest", 2.35, 48.85, 8, 7),
    (3, "LONDON", "DWP attack", -0.1, 51.5, -7, -8),
    (4, "KYIV", "Ukraine strikes", 30.5, 50.4, 0, 0),
    (5, "JERUSALEM", "Unity talks", 35.2, 31.8, -7, 7),
    (6, "DAMASCUS", "Freed prisoner", 36.3, 33.5, 8, -7),
    (7, "NEW DELHI", "Delimitation", 77.2, 28.6, 0, 0),
    (8, "KOCHI", "Kerala news", 76.3, 10.0, 0, 0),
    (9, "BRASILIA", "Fighters duped", -47.9, -15.8, 0, 0),
    (10, "CANBERRA", "PA vote call", 149.1, -35.3, 0, 0),
]

TIMELINE = [
    ("00:46 IST", "NDTV: 97 MPs reseated as DMK backs bill"),
    ("01:08 IST", "INDIA TODAY: INDIA bloc to oppose bill"),
    ("02:36 IST", "NYT: Brazil, France, Ukraine strikes"),
    ("02:36 IST", "BBC: Netanyahu offers Eisenkot PM-first"),
    ("09:00 CET", "SPAIN: polls open, 38.7m eligible"),
    ("20:00 CET", "SPAIN: polls close, results within hours"),
]

DATE_CHECK = [
    "Taiwan elections + nuclear vote — 28 Nov",
    "LA quake M5.0; Myanmar wedding strike — 28 Nov",
    "Kunar school blast, 10 killed — 28 Nov",
    "Davis Cup semi, Spain 2-0 Britain — 28 Nov",
    "Macy's 100th parade (postponed) — 28 Nov",
    "Saudi intercepts of Houthi missiles — 28 Nov",
    "Yemen hijack, Marsa Virgo — 28 Nov",
    "Hormuz tanker + drone claims — 28 Nov",
    "Ukraine 1,246-drone claim — 28 Nov",
    "NZ final count deadlock — 27 Nov",
    "Costa Rica bars Albanese — 26-27 Nov",
    "Hamas al-Hayya strike — 27 Nov",
    "Cloud One breach; Victoria win — 27-28 Nov",
    "Guardian AI-crypto 'bombshell' — 28 Nov",
    "Merkury sinking — 22 Nov; Spain result not in yet",
]

# Rough continent outlines (lon, lat), schematic only.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-75, 45), (-80, 32), (-97, 26), (-105, 20), (-115, 28), (-125, 40),
     (-125, 49), (-150, 60)],
    [(-80, 10), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-70, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (0, 44), (3, 43), (8, 44), (12, 45), (18, 40),
     (23, 40), (28, 41), (30, 36), (23, 36), (19, 42), (12, 44), (3, 48),
     (-2, 50), (-5, 48), (-10, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -26),
     (26, -33), (20, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 4),
     (-13, 8)],
    [(30, 36), (40, 37), (48, 38), (55, 40), (60, 45), (70, 55), (80, 60),
     (90, 65), (100, 68), (110, 70), (130, 72), (160, 70), (178, 66),
     (170, 60), (160, 55), (150, 45), (140, 40), (130, 35), (127, 35),
     (122, 30), (120, 25), (110, 20), (105, 10), (100, 8), (95, 15),
     (90, 22), (85, 20), (80, 15), (75, 10), (72, 20), (65, 25), (58, 26),
     (52, 28), (48, 30), (42, 35), (36, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (137, -35),
     (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (146, -19),
     (142, -11), (136, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
]


def _poly(c, pts, color):
    """Fill a polygon given as (x, y) pixel points via scanline fill."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            c.fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)


# ---------------------------------------------------------------- layout
def build_poster():
    c = Canvas()
    MX = 16  # side margin

    # ---- masthead ------------------------------------------------------
    c.fill_rect(0, 0, W, 6, NAVY)
    c.text_center(W // 2, 14, "THE WORLD IN ONE DAY", 5, INK)
    c.fill_rect(MX, 60, W - 2 * MX, 3, RED)
    c.text_center(W // 2, 68, "SUNDAY, 29 NOVEMBER 2026", 4, RED)
    c.text_center(W // 2, 98,
                  "Spain votes  ·  Netanyahu offers his rival the top job  ·  "
                  "Delhi redraws the map", 2, GRAY)
    c.hline(MX, W - MX - 1, 114, INK, 2)

    # ---- stats strip ---------------------------------------------------
    c.fill_rect(0, 116, W, 32, NAVY)
    c.text_center(W // 2, 124,
                  "35 STORIES · 10 COUNTRIES · 3 HEROES · 10 PANELS · "
                  "22 IN INDEX · 38.7M VOTERS", 2, (255, 255, 255))

    # ---- heroes --------------------------------------------------------
    c.text_bold(MX, 152, "TOP STORIES", 1, RED)
    c.text_right(W - MX, 152, "ALL STORIES DATED 29 NOV 2026", 1, GRAY)
    hero_y, hero_h, hero_w = 166, 222, 325
    hero_xs = [MX, 349, 682]
    for hero, hx in zip(HEROES, hero_xs):
        c.fill_rect(hx, hero_y, hero_w, hero_h, PANEL_BG)
        c.rect(hx, hero_y, hero_w, hero_h, INK, 1)
        # illustration
        hero["scene"](c, hx + 1, hero_y + 1, hero_w - 2, 100)
        chip(c, hx + 8, hero_y + 8, hero["tag"], hero["tag_bg"])
        # headline (scale 2, up to 2 lines)
        y = hero_y + 108
        for line in wrap_text(hero["headline"], hero_w - 16, 2):
            c.text(hx + 8, y, line, 2, INK)
            y += 16
        # dek (scale 1, up to 5 lines)
        y = c.para(hx + 8, y + 4, hero["dek"], hero_w - 16, 1, INK, leading=2)
        # source
        c.text(hx + 8, hero_y + hero_h - 16, hero["source"], 1, GRAY)
        assert y <= hero_y + hero_h - 18, "hero dek overflow: %s" % hero["headline"]

    # ---- panels --------------------------------------------------------
    c.text_bold(MX, 396, "MORE OF THE DAY", 1, RED)
    c.text_right(W - MX, 396, "EACH WITH ITS OWN PICTURE", 1, GRAY)
    panel_w, panel_h = 192, 110
    panel_xs = [MX, 216, 416, 616, 816]
    panel_ys = [410, 524]
    for i, (headline, dek, source, scene) in enumerate(PANELS):
        px = panel_xs[i % 5]
        py = panel_ys[i // 5]
        c.fill_rect(px, py, panel_w, panel_h, PANEL_BG)
        c.rect(px, py, panel_w, panel_h, INK, 1)
        scene(c, px + 1, py + 1, panel_w - 2, 38)
        y = py + 42
        for line in wrap_text(headline, panel_w - 12, 1):
            c.text_bold(px + 6, y, line, 1, INK)
            y += 9
        y = c.para(px + 6, y + 1, dek, panel_w - 12, 1, INK, leading=1)
        c.text(px + 6, py + panel_h - 11, source, 1, RED)
        assert y <= py + panel_h - 12, "panel overflow: %s" % headline

    # ---- index ---------------------------------------------------------
    c.text(MX, 646, "ALSO ON SUNDAY 29 NOVEMBER — 22 MORE STORIES", 2, RED)
    idx_cols = [(MX, 0), (520, 11)]
    for col_x, start in idx_cols:
        y = 664
        for n in range(start, start + 11):
            item = INDEX[n]
            assert text_width("%02d  %s" % (n + 1, item), 1) <= 484, \
                "index line too long: %s" % item
            c.text(col_x, y, "%02d" % (n + 1), 1, RED)
            c.text(col_x + 18, y, item, 1, INK)
            y += 10
    c.hline(MX, W - MX - 1, 782, LIGHT, 1)

    # ---- world map -----------------------------------------------------
    c.text_bold(MX, 786, "WHERE IT HAPPENED — 10 PLACES", 1, RED)
    c.text_right(W - MX, 786, "SCHEMATIC MAP", 1, GRAY)
    map_x, map_y, map_w, map_h = MX, 800, 684, 120

    def to_px(lon, lat):
        lat = max(-55, min(85, lat))
        return (map_x + int((lon + 180) / 360 * map_w),
                map_y + int((85 - lat) / 140 * map_h))

    c.fill_rect(map_x, map_y, map_w, map_h, (212, 226, 240))
    c.rect(map_x, map_y, map_w, map_h, INK, 1)
    for cont in CONTINENTS:
        _poly(c, [to_px(lon, lat) for lon, lat in cont], (192, 182, 158))
    # UK dot
    ux, uy = to_px(-2, 54)
    c.circle(ux, uy, 2, (192, 182, 158))
    pin_pos = {}
    for num, place, label, lon, lat, dx, dy in PINS:
        px, py = to_px(lon, lat)
        pin_pos[num] = (px, py)
        if dx or dy:
            c.line(px, py, px + dx, py + dy, RED, 1)
            px, py = px + dx, py + dy
        c.circle(px, py, 7, RED)
        c.ring(px, py, 7, (255, 255, 255), 1)
        c.text(px - 2 if num < 10 else px - 5, py - 3, str(num), 1,
               (255, 255, 255))
    # map legend (right column)
    lx = 712
    for num, place, label, lon, lat, dx, dy in PINS:
        y = 800 + (num - 1) * 12
        c.text(lx, y, "%02d" % num, 1, RED)
        c.text(lx + 18, y, "%s — %s" % (place, label), 1, INK)

    # ---- timeline ------------------------------------------------------
    tl_y = 940
    c.text_bold(MX, tl_y - 13, "TIMELINE", 1, RED)
    c.hline(32, W - 32 - 1, tl_y, INK, 2)
    tick_xs = [200, 340, 480, 620, 760, 900]
    for (when, what), tx in zip(TIMELINE, tick_xs):
        c.fill_rect(tx - 2, tl_y - 4, 5, 9, RED)
        c.text_center(tx, tl_y - 13, when, 1, RED)
        yy = tl_y + 7
        for line in wrap_text(what, 130, 1):
            c.text_center(tx, yy, line, 1, INK)
            yy += 8

    # ---- date check ----------------------------------------------------
    c.fill_rect(MX, 966, W - 2 * MX, 1, INK)
    c.text_bold(MX, 970,
           "DATE CHECK — LEFT OUT BECAUSE IT HAPPENED ON ANOTHER DAY  ·  "
           "CONFIRMED = official  ·  REPORTED = named source  ·  "
           "CLAIM = one side's claim", 1, RED)
    col_xs = [MX, 348, 680]
    for ci in range(3):
        y = 980
        for item in DATE_CHECK[ci * 5:(ci + 1) * 5]:
            assert text_width("x  " + item, 1) <= 324, \
                "date-check line too long: %s" % item
            c.text(col_xs[ci], y, "x  " + item, 1, GRAY)
            y += 8
    return c.png_bytes()


def story_count():
    return len(HEROES) + len(PANELS) + len(INDEX)
