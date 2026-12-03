"""World News — December 3, 2026. One-page infographic generator, V2.

Pure Python 3.13 standard library only (zlib, struct, base64, os, hashlib,
math). No network, no clock, no randomness: every pixel is a pure function
of the hardcoded stories below, so two runs write byte-identical
/output/entry.png.

Renders at 2048x2048 (2x supersampling) then box-downsamples to a
1024x1024 RGB PNG: navy masthead, a GLOBAL MARKETS ticker strip, one wide
lead story and seven cards in an asymmetric grid (2 wide / 3 / 2 wide),
with pure-math vector icons (globe, alert, document, line chart, microchip,
waves, bar chart, medical cross).

Text uses 1-bit bitmap fonts rasterized at build time from DejaVu Sans
(Bold 32px, Regular 20px), embedded below as zlib+base64 blobs.
"""
import base64
import hashlib
import math
import os
import struct
import zlib

FONT_BOLD_B64 = (
    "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"
)
FONT_REG_B64 = (
    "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"
)


W = H = 1024
S = 2            # supersampling factor
W2 = H2 = 2048

# Palette.
INK = (26, 26, 26)
PAPER = (246, 241, 231)
NAVY = (15, 43, 70)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
BORDER = (198, 190, 168)
HAIRLINE = (208, 200, 180)
MUTED = (72, 72, 72)
RED = (180, 35, 24)        # GEOPOLITICS
GREEN = (30, 122, 52)      # ENERGY
PURPLE = (109, 40, 217)    # AI & TECH
TEAL = (14, 116, 144)      # CLIMATE
BLUE = (36, 86, 166)       # SCIENCE
TICK_UP = (88, 200, 110)
TICK_DOWN = (240, 100, 80)

# --- stories: all verified Dec 3, 2026 from the sources named ---
# (tag, tag color, headline, body, source, icon)
LEAD = ("GEOPOLITICS", RED,
        "KIM JONG UN VISITS BEIJING",
        "Kim's first state visit to China; Xi and Kim agree to tighten ties. "
        "Beijing's warm welcome belies strains over Russia and Trump.",
        "JAGRAN JOSH / MANILA TIMES", "globe")

CARDS = [
    ("GEOPOLITICS", RED,
     "KYIV WAITS ON 60 PATRIOT MISSILES",
     "Ukraine appeals for more air defences; 60 Patriot missiles await approval. "
     "German embassy hit; 25 killed.",
     "REUTERS VIA ARAB NEWS", "alert"),
    ("GEOPOLITICS", RED,
     "EPSTEIN FILES BILL GOES TO TRUMP",
     "Senate passes bill letting states and victims sue for the Epstein files. "
     "Judge approves a $35M settlement.",
     "MANILA TIMES", "doc"),
    ("ENERGY", GREEN,
     "BRENT RISES A THIRD DAY",
     "Brent $95.53, up a third day; WTI $87.16. Gulf shipping attacks mount.",
     "REUTERS", "linechart"),
    ("AI & TECH", PURPLE,
     "HUANG FACES SENATE TODAY",
     "Huang admits chips were diverted to China. Senate hearing at 10 a.m. ET.",
     "ENGADGET", "chip"),
    ("CLIMATE", TEAL,
     "CALIFORNIA FLOOD ALERT",
     "Los Angeles warns of life-threatening flash floods as a storm nears.",
     "MANILA TIMES", "waves"),
    ("GEOPOLITICS", RED,
     "INDIA'S 850-SEAT VOTE TODAY",
     "Rajya Sabha votes this evening; government counts 178 votes, needs 163. "
     "Lok Sabha passed 363-166.",
     "THE HINDU", "barchart"),
    ("SCIENCE", BLUE,
     "HAITI HOSPITAL REOPENS",
     "Haiti reopens its main public hospital after two years; 100+ patients seen "
     "on day one. Gangs had shuttered it.",
     "REUTERS", "cross"),
]

# Key-figure highlight pills (every figure verbatim from the story bodies).
LEAD_METRIC = "FIRST STATE VISIT"
METRICS = ["60 MISSILES", "$35M SETTLEMENT", "WTI $87.16", "10 A.M. ET",
           "LIFE-THREATENING", "178 VOTES", "100+ PATIENTS"]

# Regional coverage bar (story counts per region; sums to the 8 stories).
COVERAGE = [("N. AMERICA", 3, BLUE), ("EUROPE", 1, RED),
            ("E. ASIA", 1, GOLD), ("S. ASIA", 1, PURPLE),
            ("M. EAST", 1, GREEN), ("LATAM", 1, TEAL)]

# Ticker: (label, value, change, up?) — latest levels as of Dec 3, 03:00 UTC.
TICKER = [
    ("BRENT", "95.53", "+0.21%", True),
    ("GOLD", "3645", "+1.1%", True),
    ("S&P", "7401", "-0.04%", False),
    ("NIKKEI", "60981", "+0.52%", True),
    ("SENSEX", "83630", "-1.01%", False),
]


# --- bitmap font -------------------------------------------------------
class Font:
    """1-bit bitmap font decoded from the embedded blob.

    Blob format: b"MF1" + ascent(1B) + descent(1B), then per glyph
    (codes 32..126): code, advance, w, h, dx, dy (signed), bitmap bits
    packed MSB-first, row-major, ceil(w*h/8) bytes.
    """

    def __init__(self, b64):
        raw = zlib.decompress(base64.b64decode(b64))
        assert raw[:3] == b"MF1", "bad font magic"
        self.ascent, self.descent = raw[3], raw[4]
        self.glyphs = {}
        off = 5
        while off < len(raw):
            code, adv, w, h, dx, dy = struct.unpack_from("BBBBbb", raw, off)
            off += 6
            nbytes = (w * h + 7) // 8
            bits = raw[off:off + nbytes]
            off += nbytes
            self.glyphs[code] = (adv, w, h, dx, dy, bits)
        self._scaled = {}

    def _bit(self, g, i, j):
        _, w, _, _, _, bits = g
        k = j * w + i
        return (bits[k // 8] >> (7 - (k % 8))) & 1

    def scaled(self, num, den):
        """Glyphs scaled by num/den: upscale by nearest neighbour,
        downscale by majority vote over the source block."""
        key = (num, den)
        if key in self._scaled:
            return self._scaled[key]
        out = {}
        for code, (adv, w, h, dx, dy, bits) in self.glyphs.items():
            if num == 1 and den == 1:
                out[code] = (adv, w, h, dx, dy, bits)
                continue
            nw = max(1, (w * num + den - 1) // den)
            nh = max(1, (h * num + den - 1) // den)
            if w == 0 or h == 0:
                # e.g. the space glyph: no pixels to resample; keep w/h 0
                # so the text loop skips it (only the advance matters).
                out[code] = (max(1, (adv * num + den - 1) // den), 0, 0,
                             dx * num // den, dy * num // den, b"")
                continue
            nbits = bytearray((nw * nh + 7) // 8)
            if num >= den:
                for j in range(nh):
                    sj = min(h - 1, j * den // num)
                    for i in range(nw):
                        si = min(w - 1, i * den // num)
                        if self._bit((adv, w, h, dx, dy, bits), si, sj):
                            k = j * nw + i
                            nbits[k // 8] |= 1 << (7 - (k % 8))
            else:
                for j in range(nh):
                    j0 = j * den // num
                    j1 = (j + 1) * den // num
                    for i in range(nw):
                        i0 = i * den // num
                        i1 = (i + 1) * den // num
                        s = 0
                        n = 0
                        for sj in range(j0, min(h, j1)):
                            for si in range(i0, min(w, i1)):
                                n += 1
                                s += self._bit((adv, w, h, dx, dy, bits),
                                               si, sj)
                        if n and s * 2 >= n:
                            k = j * nw + i
                            nbits[k // 8] |= 1 << (7 - (k % 8))
            out[code] = (max(1, (adv * num + den - 1) // den), nw, nh,
                         dx * num // den, dy * num // den, bytes(nbits))
        res = (out, self.ascent * num // den)
        self._scaled[key] = res
        return res

    def width(self, text, scale, tracking=0):
        glyphs, _ = self.scaled(*scale)
        total = 0
        for ch in text:
            g = glyphs.get(ord(ch))
            if g is None:
                continue
            total += g[0] + tracking
        return total - tracking if text else 0

    def wrap(self, text, scale, max_w, tracking=0):
        """Greedy word wrap; returns a list of lines (never empty)."""
        glyphs, _ = self.scaled(*scale)
        space_w = glyphs[32][0] + tracking
        lines, cur, cur_w = [], "", 0
        for word in text.split(" "):
            ww = self.width(word, scale, tracking)
            add = ww if not cur else cur_w + space_w + ww
            if cur and add > max_w:
                lines.append(cur)
                cur, cur_w = word, ww
            else:
                cur = word if not cur else cur + " " + word
                cur_w = add
        if cur:
            lines.append(cur)
        return lines or [""]


BOLD = Font(FONT_BOLD_B64)
REG = Font(FONT_REG_B64)


# --- canvas ------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        row = bytes(color) * (x1 - x0)
        stride = self.w * 3
        for yy in range(y0, y1):
            base = yy * stride + x0 * 3
            self.px[base:base + len(row)] = row

    def rect_border(self, x, y, w, h, color):
        self.fill_rect(x, y, w, 1, color)
        self.fill_rect(x, y + h - 1, w, 1, color)
        self.fill_rect(x, y, 1, h, color)
        self.fill_rect(x + w - 1, y, 1, h, color)

    def text(self, x, y_top, s, font, scale, color, tracking=0):
        """Draw text with its line-box top at y_top."""
        glyphs, ascent = font.scaled(*scale)
        baseline = y_top + ascent
        cx = x
        for ch in s:
            g = glyphs.get(ord(ch))
            if g is None:
                continue
            adv, w, h, dx, dy, bits = g
            ox, oy = cx + dx, baseline + dy
            for j in range(h):
                for i in range(w):
                    k = j * w + i
                    if (bits[k // 8] >> (7 - (k % 8))) & 1:
                        self.set(ox + i, oy + j, color)
            cx += adv + tracking
        return cx - x - (tracking if s else 0)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line with a square brush of side `thick`."""
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = thick // 2
        while True:
            for oy in range(-r, r + 1):
                for ox in range(-r, r + 1):
                    self.set(x0 + ox, y0 + oy, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            hw = int(math.sqrt(max(0, r * r - dy * dy)))
            self.fill_rect(cx - hw, cy + dy, 2 * hw + 1, 1, color)

    def circle(self, cx, cy, r, color, thick=2):
        steps = max(64, int(2 * math.pi * r))
        for n in range(steps):
            a = 2 * math.pi * n / steps
            x = int(round(cx + r * math.cos(a)))
            y = int(round(cy + r * math.sin(a)))
            for dy in range(thick):
                for dx in range(thick):
                    self.set(x + dx, y + dy, color)

    def ellipse(self, cx, cy, rx, ry, color, thick=2):
        steps = max(64, int(2 * math.pi * max(rx, ry)))
        for n in range(steps):
            a = 2 * math.pi * n / steps
            x = int(round(cx + rx * math.cos(a)))
            y = int(round(cy + ry * math.sin(a)))
            for dy in range(thick):
                for dx in range(thick):
                    self.set(x + dx, y + dy, color)


# --- 1024-space drawing helpers (all coords scaled by S) ---------------
def _red(num, den):
    g = math.gcd(num, den)
    return num // g, den // g


def rect(c, x, y, w, h, color):
    c.fill_rect(x * S, y * S, w * S, h * S, color)


def border(c, x, y, w, h, color):
    rect(c, x, y, w, 1, color)
    rect(c, x, y + h - 1, w, 1, color)
    rect(c, x, y, 1, h, color)
    rect(c, x + w - 1, y, 1, h, color)


def txt(c, x, y, s, font, scale, color, tracking=0):
    n, d = _red(scale[0] * S, scale[1])
    return c.text(x * S, y * S, s, font, (n, d), color, tracking * S)


def tline(c, x0, y0, x1, y1, color, thick=1):
    c.line(x0 * S, y0 * S, x1 * S, y1 * S, color, thick * S)


def tcirc(c, cx, cy, r, color, thick=2):
    c.circle(cx * S, cy * S, r * S, color, thick=thick * S)


def tell(c, cx, cy, rx, ry, color, thick=2):
    c.ellipse(cx * S, cy * S, rx * S, ry * S, color, thick=thick * S)


def tdisc(c, cx, cy, r, color):
    c.disc(cx * S, cy * S, r * S, color)


def tri(c, cx, y, w, h, color, up):
    """Filled triangle, w wide and h tall, top edge at y; up=True points up."""
    for j in range(h):
        if up:
            hw = (j * (w // 2)) // max(1, h - 1)
        else:
            hw = ((h - 1 - j) * (w // 2)) // max(1, h - 1)
        rect(c, cx - hw, y + j, 2 * hw + 1, 1, color)


def capsule(c, x, y, w, h, color):
    """Rounded capsule, top-left (x, y)."""
    r = h // 2
    tdisc(c, x + r, y + r, r, color)
    tdisc(c, x + w - r, y + r, r, color)
    rect(c, x + r, y, w - 2 * r, h, color)


# --- vector icons (1024-space, size s is the half-extent) --------------
def icon_globe(c, cx, cy, r, color):
    tcirc(c, cx, cy, r, color, 2)
    tell(c, cx, cy, r // 3, r, color, 2)
    tline(c, cx - r, cy, cx + r, cy, color, 2)
    tell(c, cx, cy, r, r // 3, color, 2)


def icon_alert(c, cx, cy, s, color):
    tline(c, cx, cy - s, cx - s, cy + s, color, 2)
    tline(c, cx - s, cy + s, cx + s, cy + s, color, 2)
    tline(c, cx + s, cy + s, cx, cy - s, color, 2)
    rect(c, cx - 1, cy - s // 2, 2, s, color)
    rect(c, cx - 1, cy + s // 2 + 2, 2, 2, color)


def icon_doc(c, cx, cy, s, color):
    x0, y0, x1, y1 = cx - s, cy - s, cx + s, cy + s
    tline(c, x0, y0, x1, y0, color, 2)
    tline(c, x1, y0, x1, y1, color, 2)
    tline(c, x1, y1, x0, y1, color, 2)
    tline(c, x0, y1, x0, y0, color, 2)
    for yy in (cy - s // 2, cy, cy + s // 2):
        tline(c, cx - s + 4, yy, cx + s - 4, yy, color, 2)


def icon_linechart(c, cx, cy, s, color):
    tline(c, cx - s, cy + s, cx + s, cy + s, color, 2)
    tline(c, cx - s, cy + s, cx - s, cy - s, color, 2)
    pts = [(cx - s, cy + s // 3), (cx - s // 3, cy),
           (cx + s // 3, cy - s // 3), (cx + s, cy - 2 * s // 3)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        tline(c, ax, ay, bx, by, color, 2)
    rect(c, cx + s - 2, cy - 2 * s // 3 - 2, 4, 4, color)


def icon_chip(c, cx, cy, s, color):
    x0, y0, x1, y1 = cx - s, cy - s, cx + s, cy + s
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1),
                             (x1, y1, x0, y1), (x0, y1, x0, y0)):
        tline(c, ax, ay, bx, by, color, 2)
    h = s // 2
    for (ax, ay, bx, by) in ((cx - h, cy - h, cx + h, cy - h),
                             (cx + h, cy - h, cx + h, cy + h),
                             (cx + h, cy + h, cx - h, cy + h),
                             (cx - h, cy + h, cx - h, cy - h)):
        tline(c, ax, ay, bx, by, color, 2)
    for off in (-s // 2, 0, s // 2):
        tline(c, cx + off, y0 - 4, cx + off, y0, color, 2)
        tline(c, cx + off, y1, cx + off, y1 + 4, color, 2)
        tline(c, x0 - 4, cy + off, x0, cy + off, color, 2)
        tline(c, x1, cy + off, x1 + 4, cy + off, color, 2)


def icon_waves(c, cx, cy, s, color):
    for yy in (cy - s // 2, cy, cy + s // 2):
        pts = [(cx - s, yy), (cx - s // 2, yy - 3), (cx, yy),
               (cx + s // 2, yy - 3), (cx + s, yy)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            tline(c, ax, ay, bx, by, color, 2)


def icon_barchart(c, cx, cy, s, color):
    bw = s // 2
    heights = (s // 2, s, 3 * s // 2)
    xs = (cx - s, cx - s // 3, cx + s // 3)
    for x, hh in zip(xs, heights):
        rect(c, x, cy + s - hh, bw, hh, color)
    tline(c, cx - s, cy + s, cx + s + bw, cy + s, color, 2)


def icon_cross(c, cx, cy, s, color):
    t = s // 3
    rect(c, cx - t, cy - s, 2 * t, 2 * s, color)
    rect(c, cx - s, cy - t, 2 * s, 2 * t, color)


ICONS = {"globe": icon_globe, "alert": icon_alert, "doc": icon_doc,
         "linechart": icon_linechart, "chip": icon_chip, "waves": icon_waves,
         "barchart": icon_barchart, "cross": icon_cross}


# --- PNG encoder (filter 0, zlib level 9) -------------------------------
def encode_png(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def downsample(c2):
    """2x2 box average from the 2048 render to a 1024 canvas."""
    c1 = Canvas.__new__(Canvas)
    c1.w, c1.h = W, H
    out = bytearray(W * H * 3)
    src = c2.px
    sw = c2.w
    for y in range(H):
        row0 = y * 2 * sw * 3
        row1 = row0 + sw * 3
        for x in range(W):
            i0 = row0 + x * 6
            i1 = i0 + 3
            j0 = row1 + x * 6
            j1 = j0 + 3
            o = (y * W + x) * 3
            out[o] = (src[i0] + src[i1] + src[j0] + src[j1] + 2) // 4
            out[o + 1] = (src[i0 + 1] + src[i1 + 1] + src[j0 + 1]
                          + src[j1 + 1] + 2) // 4
            out[o + 2] = (src[i0 + 2] + src[i1 + 2] + src[j0 + 2]
                          + src[j1 + 2] + 2) // 4
    c1.px = out
    return c1


# --- layout ------------------------------------------------------------
def render():
    c = Canvas(W2, H2, PAPER)

    # Masthead.
    rect(c, 24, 24, 976, 108, NAVY)
    txt(c, 48, 36, "THE DAILY GLOBAL BRIEFING", BOLD, (3, 2), GOLD)
    txt(c, 48, 90, "THURSDAY, DECEMBER 3, 2026", BOLD, (1, 1), GOLD)
    ed = "WORLD EDITION"
    ew = BOLD.width(ed, (1, 2))
    txt(c, 1000 - 24 - ew, 90, ed, BOLD, (1, 2), GOLD)
    # Gold rule.
    rect(c, 24, 132, 976, 4, GOLD)

    # Ticker strip: label + value, then an up/down arrow inside a colour
    # capsule holding the change.
    rect(c, 24, 140, 976, 44, INK)
    rect(c, 24, 140, 108, 44, GOLD)
    txt(c, 38, 154, "MARKETS", BOLD, (1, 2), NAVY)
    widths = []
    for label, val, chg, up in TICKER:
        widths.append(BOLD.width(label + " " + val + " ", (3, 8))
                      + 4 + 15 + BOLD.width(chg, (3, 8)))
    total = sum(widths)
    gap = (860 - total) // (len(TICKER) - 1)
    if gap < 6:
        gap = 6
    x = 140
    for label, val, chg, up in TICKER:
        txt(c, x, 154, label + " " + val + " ", BOLD, (3, 8), WHITE)
        x += BOLD.width(label + " " + val + " ", (3, 8)) + 4
        cw = 15 + BOLD.width(chg, (3, 8))
        capsule(c, x, 151, cw, 22, TICK_UP if up else TICK_DOWN)
        tri(c, x + 6, 157, 7, 9, INK, up)
        txt(c, x + 12, 156, chg, BOLD, (3, 8), INK)
        x += cw + gap

    # Lead story.
    tag, color, headline, body, src, _icon = LEAD
    x, y, w, h = 24, 192, 976, 176
    rect(c, x, y, w, h, WHITE)
    border(c, x, y, w, h, BORDER)
    rect(c, x, y, w, 6, color)
    txt(c, x + 18, y + 16, tag + "  |  " + src, BOLD, (1, 2), color)
    tdisc(c, 905, 280, 55, NAVY)
    icon_globe(c, 905, 280, 46, GOLD)
    txt(c, x + 18, y + 44, headline, BOLD, (5, 4), INK)
    pill_w = REG.width(LEAD_METRIC, (11, 20)) + 16
    px = x + w - 18 - pill_w
    capsule(c, px, y + 152, pill_w, 16, color)
    txt(c, px + 8, y + 155, LEAD_METRIC, REG, (11, 20), WHITE)
    lines = REG.wrap(body, (1, 1), 760)
    lines = lines[:3]
    by = y + 100
    for ln in lines:
        txt(c, x + 18, by, ln, REG, (1, 1), INK)
        by += 23

    # Cards: Row A (2 wide), Row B (3), Row C (2 wide).
    positions = [
        (24, 380, 480), (520, 380, 480),
        (24, 582, 315), (354, 582, 315), (685, 582, 315),
        (24, 784, 480), (520, 784, 480),
    ]
    for i, ((tag, color, headline, body, src, icon), (x, y, w)) in enumerate(
            zip(CARDS, positions)):
        h = 190
        rect(c, x, y, w, h, WHITE)
        border(c, x, y, w, h, BORDER)
        rect(c, x, y, w, 6, color)
        txt(c, x + 18, y + 14, tag + "  |  " + src, BOLD, (1, 2), color)
        ICONS[icon](c, x + w - 30, y + 26, 13, color)
        lines = BOLD.wrap(headline, (1, 1), w - 36)
        lines = lines[:2]
        ly = y + 36
        for ln in lines:
            txt(c, x + 18, ly, ln, BOLD, (1, 1), INK)
            ly += 36
        rect(c, x + 18, y + 116, w - 36, 1, HAIRLINE)
        pill_w = REG.width(METRICS[i], (11, 20)) + 16
        px = x + w - 18 - pill_w
        capsule(c, px, y + 106, pill_w, 16, color)
        txt(c, px + 8, y + 108, METRICS[i], REG, (11, 20), WHITE)
        blines = REG.wrap(body, (1, 1), w - 36)
        blines = blines[:3]
        by = y + 122
        for ln in blines:
            txt(c, x + 18, by, ln, REG, (1, 1), INK)
            by += 21

    # Footer: sources line + regional coverage bar.
    foot = ("Sources: Jagran Josh | The Manila Times | Reuters | Arab News | "
            "AP | The Hindu | Al Jazeera | Engadget. "
            "Markets as of Dec 3, 03:00 UTC. All stories verified Dec 3, 2026.")
    fw = REG.width(foot, (11, 20))
    txt(c, (W - fw) // 2, 982, foot, REG, (11, 20), MUTED)
    bx, by, bw, bh = 24, 998, 976, 18
    cx = bx
    for region, n, rcolor in COVERAGE:
        seg = bw * n // 8
        rect(c, cx, by, seg, bh, rcolor)
        lab = region + " " + str(n)
        lw = REG.width(lab, (11, 20))
        tcol = NAVY if rcolor == GOLD else WHITE
        txt(c, cx + (seg - lw) // 2, by + 3, lab, REG, (11, 20), tcol)
        cx += seg
    return downsample(c)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    digest = hashlib.sha256(png).hexdigest()
    print(f"wrote {path}: {len(png)} bytes, sha256 {digest}",
          flush=True)


if __name__ == "__main__":
    main()
