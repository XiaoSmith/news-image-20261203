"""World News — December 3, 2026. One-page infographic generator.

Pure Python 3.13 standard library only (zlib, struct, base64, os, hashlib).
No network, no clock, no randomness: every pixel is a pure function of the
hardcoded stories below, so two runs write byte-identical /output/entry.png.

Renders a 1024x1024 PNG: navy masthead with the date, then a 2x3 grid of six
verified Dec 3, 2026 world-news stories (tag, headline, facts, source).
Text uses 1-bit bitmap fonts rasterized at build time from DejaVu Sans
(Bold 32px, Regular 20px), embedded below as zlib+base64 blobs.
"""
import base64
import hashlib
import os
import struct
import zlib

# --- embedded fonts (build-time rasterization of DejaVu Sans) ---
FONT_BOLD_B64 = (
    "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"
)
FONT_REG_B64 = (
    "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"
)

W = H = 1024

# Palette: deep navy / off-white newsprint + category color bars.
INK = (26, 26, 26)
PAPER = (246, 241, 231)
NAVY = (15, 43, 70)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
BORDER = (217, 210, 192)
HAIRLINE = (227, 220, 203)
MUTED = (90, 90, 90)

# --- stories: all verified Dec 3, 2026 from the sources named ---
# (tag, tag color, headline, fact 1, fact 2, source)
STORIES = [
    ("GEOPOLITICS", (180, 35, 24),
     "KIM JONG UN VISITS BEIJING",
     "Kim's first state visit to China; Xi and Kim agree to tighten ties.",
     "Beijing's welcome belies strains over Russia and Trump.",
     "JAGRAN JOSH | MANILA TIMES"),
    ("GEOPOLITICS", (180, 35, 24),
     "KYIV WAITS ON 60 PATRIOT MISSILES",
     "Ukraine appeals for more air defences as 60 Patriot interceptors await approval.",
     "Rubio calls Ukraine's concern 'valid'; hints at 'some news soon'.",
     "REUTERS VIA ARAB NEWS"),
    ("POLITICS", (36, 86, 166),
     "EPSTEIN FILES BILL GOES TO TRUMP",
     "Senate passes bill letting states and victims sue for the Epstein files.",
     "A judge approves a $35M Epstein estate settlement with accusers.",
     "MANILA TIMES | REUTERS"),
    ("ECONOMY", (30, 122, 52),
     "BRENT CRUDE TOPS $96 A BARREL",
     "Brent futures climb above $96 a barrel on fears of shipping disruption.",
     "India's Sensex falls 852 points to 83,630 for a second straight day.",
     "JAGRAN JOSH"),
    ("TECH & AI", (109, 40, 217),
     "AI AGENTS BEAT PUBLISHED RESEARCH",
     "Claude Opus 5.5 passes 28 of 48 FrontierCS 2 tasks (58%) in five hours.",
     "Gemini 4 Carbon and Argon each pass 26; 16 tasks are passed by no agent.",
     "THE NEURON | BERKELEY BAIR"),
    ("CLIMATE", (14, 116, 144),
     "FLASH FLOODS HIT SOUTHERN CALIFORNIA",
     "Los Angeles warns of life-threatening flash floods as a winter storm nears.",
     "Extreme rainfall brings floods and mudslides across the region.",
     "MANILA TIMES | JAGRAN JOSH"),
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
        """Glyphs scaled by num/den: (2,1) doubles, (1,2) halves by majority."""
        key = (num, den)
        if key in self._scaled:
            return self._scaled[key]
        out = {}
        for code, (adv, w, h, dx, dy, bits) in self.glyphs.items():
            if num == 1 and den == 1:
                out[code] = (adv, w, h, dx, dy, bits)
                continue
            if num == 2 and den == 1:
                nw, nh = w * 2, h * 2
                nbits = bytearray((nw * nh + 7) // 8)
                for j in range(nh):
                    for i in range(nw):
                        if self._bit((adv, w, h, dx, dy, bits), i // 2, j // 2):
                            k = j * nw + i
                            nbits[k // 8] |= 1 << (7 - (k % 8))
                out[code] = (adv * 2, nw, nh, dx * 2, dy * 2, bytes(nbits))
            elif num == 1 and den == 2:
                nw, nh = (w + 1) // 2, (h + 1) // 2
                nbits = bytearray((nw * nh + 7) // 8)
                for j in range(nh):
                    for i in range(nw):
                        s = 0
                        for dj in (0, 1):
                            for di in (0, 1):
                                si, sj = 2 * i + di, 2 * j + dj
                                if si < w and sj < h:
                                    s += self._bit((adv, w, h, dx, dy, bits), si, sj)
                        if s >= 2:
                            k = j * nw + i
                            nbits[k // 8] |= 1 << (7 - (k % 8))
                out[code] = (max(1, adv // 2), nw, nh, dx // 2, dy // 2,
                             bytes(nbits))
            else:
                raise ValueError("unsupported scale")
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
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + (xx - max(0, x)) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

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

    def circle(self, cx, cy, r, color, thick=2):
        import math
        steps = max(64, int(2 * math.pi * r))
        for n in range(steps):
            a = 2 * math.pi * n / steps
            x = int(round(cx + r * math.cos(a)))
            y = int(round(cy + r * math.sin(a)))
            for dy in range(thick):
                for dx in range(thick):
                    self.set(x + dx, y + dy, color)

    def ellipse(self, cx, cy, rx, ry, color, thick=2):
        import math
        steps = max(64, int(2 * math.pi * max(rx, ry)))
        for n in range(steps):
            a = 2 * math.pi * n / steps
            x = int(round(cx + rx * math.cos(a)))
            y = int(round(cy + ry * math.sin(a)))
            for dy in range(thick):
                for dx in range(thick):
                    self.set(x + dx, y + dy, color)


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


# --- layout ------------------------------------------------------------
def render():
    c = Canvas(W, H, PAPER)

    # Masthead.
    c.fill_rect(24, 24, 976, 146, NAVY)
    c.text(48, 40, "THE WORLD IN ONE PAGE", BOLD, (1, 2), GOLD, tracking=2)
    c.text(48, 60, "WORLD NEWS", BOLD, (2, 1), WHITE)
    c.text(48, 130, "THURSDAY, DECEMBER 3, 2026", BOLD, (1, 1), GOLD)
    # Globe motif, right of the masthead.
    gx, gy = 905, 97
    c.circle(gx, gy, 46, GOLD, thick=2)
    c.ellipse(gx, gy, 20, 46, GOLD, thick=2)
    c.fill_rect(gx - 46, gy - 1, 92, 2, GOLD)
    c.ellipse(gx, gy, 46, 16, GOLD, thick=2)
    # Gold rule + standfirst.
    c.fill_rect(24, 170, 976, 4, GOLD)
    c.text(24, 186, "SIX STORIES THAT DEFINED THE DAY", BOLD, (1, 2), NAVY,
           tracking=2)

    # Story grid: 2 cols x 3 rows.
    col_w, row_h = 480, 245
    for idx, (tag, color, headline, f1, f2, src) in enumerate(STORIES):
        x = 24 + (idx % 2) * (col_w + 16)
        y = 212 + (idx // 2) * (row_h + 12)
        c.fill_rect(x, y, col_w, row_h, WHITE)
        c.rect_border(x, y, col_w, row_h, BORDER)
        c.fill_rect(x, y, col_w, 6, color)
        c.text(x + 18, y + 20, tag + "  |  " + src, BOLD, (1, 2), color,
               tracking=1)
        lines = BOLD.wrap(headline, (1, 1), col_w - 36)
        lines = lines[:2]  # never overflow into the body block
        ly = y + 48
        for ln in lines:
            c.text(x + 18, ly, ln, BOLD, (1, 1), INK)
            ly += 38
        c.fill_rect(x + 18, y + 132, col_w - 36, 1, HAIRLINE)
        body = REG.wrap(f1 + " " + f2, (1, 1), col_w - 36)
        body = body[:4]  # never overflow the card
        by = y + 142
        for ln in body:
            c.text(x + 18, by, ln, REG, (1, 1), INK)
            by += 25

    # Footer: sources line.
    foot = ("Sources: Jagran Josh | The Manila Times | Arab News / Reuters | "
            "The Neuron / Berkeley BAIR. All stories dated 3 December 2026.")
    fw = REG.width(foot, (1, 2))
    c.text((W - fw) // 2, 980, foot, REG, (1, 2), MUTED)
    return c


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
