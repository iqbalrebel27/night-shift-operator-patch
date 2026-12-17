#!/usr/bin/env python3
"""Night Shift Operator — retro-futuristic mission patch.
Original art, Python standard library ONLY (own rasterizer + PNG encoder,
stroke lettering drawn as polylines). Writes 1024x1024 entry.png/image.png.
"""
import math
import os
import struct
import zlib

SS = 2                 # supersample factor
SIZE = 1024
W = SIZE * SS

NAVY = (9, 14, 38)
NAVY2 = (16, 28, 66)
TEAL = (18, 165, 165)
TEAL_D = (10, 95, 110)
CREAM = (250, 238, 205)
CORAL = (238, 76, 60)
AMBER = (255, 176, 32)
INK = (7, 10, 26)

# ---- stroke glyphs on a 4x6 grid (polylines), drawn by our own rasterizer ----
GLYPHS = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)],
          [(3, 3), (4, 4.5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 2), (4, 4), (3, 6), (0, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (2, 0), (0, 2), (0, 4), (2, 6), (4, 6), (4, 3.5), (2.5, 3.5)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(0.5, 0), (3.5, 0)], [(0.5, 6), (3.5, 6)]],
    "J": [[(4, 0), (4, 5), (2, 6), (0, 5)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3)], [(1, 2.5), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1.5), (4, 4.5), (3, 6), (1, 6), (0, 4.5), (0, 1.5), (1, 0)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)]],
    "Q": [[(1, 0), (3, 0), (4, 1.5), (4, 4.5), (3, 6), (1, 6), (0, 4.5), (0, 1.5), (1, 0)],
          [(2.5, 4), (4, 6)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1.5), (3, 3), (0, 3)], [(2, 3), (4, 6)]],
    "S": [[(4, 1), (2, 0), (0, 1), (0, 2.5), (4, 3.5), (4, 5), (2, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 2), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1.5), (4, 4.5), (3, 6), (1, 6), (0, 4.5), (0, 1.5), (1, 0)]],
    "1": [[(1, 1), (2.5, 0), (2.5, 6)], [(1, 6), (4, 6)]],
    "2": [[(0, 1), (2, 0), (4, 1), (4, 2.5), (0, 6), (4, 6)]],
    "3": [[(0, 1), (3, 0), (4, 1.5), (2.5, 3), (4, 4.5), (3, 6), (0, 5)]],
    "4": [[(3, 6), (3, 0), (0, 4), (4, 4)]],
    "5": [[(4, 0), (0, 0), (0, 2.5), (3, 2.5), (4, 4), (3, 6), (0, 5)]],
    "6": [[(4, 1), (2, 0), (0, 3), (0, 5), (2, 6), (4, 5), (4, 3.5), (2, 3), (0, 4)]],
    "7": [[(0, 0), (4, 0), (2, 6)]],
    "8": [[(1, 0), (3, 0), (4, 1.5), (2, 3), (0, 1.5), (1, 0)],
          [(2, 3), (4, 4.5), (3, 6), (1, 6), (0, 4.5), (2, 3)]],
    "9": [[(0, 5), (2, 6), (4, 3), (4, 1), (2, 0), (0, 1), (0, 2.5), (2, 3), (4, 2)]],
    ":": [[(2, 1.5), (2, 1.7)], [(2, 4.5), (2, 4.7)]],
    ";": [[(2, 1.5), (2, 1.7)], [(2.4, 4), (1.6, 6)]],
    ",": [[(2.4, 4), (1.6, 6)]],
    ".": [[(2, 5.6), (2, 5.8)]],
    "!": [[(2, 0), (2, 4)], [(2, 5.6), (2, 5.8)]],
    "-": [[(0.5, 3), (3.5, 3)]],
    "✓": [[(0, 3.5), (1.5, 5.5), (4, 0.5)]],
}


class Canvas:
    def __init__(self, bg):
        self.buf = bytearray(bytes(bg) * (W * W))

    def _row(self, y, x0, x1, col):
        y = int(y); x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
        if 0 <= y < W and x1 >= x0:
            i = (y * W + x0) * 3
            self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self._row(y, x0 * SS, x1 * SS, col)

    def ellipse(self, x0, y0, x1, y1, col):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        for yy in range(int(y0 * SS), int(y1 * SS) + 1):
            t = (yy / SS - cy) / ry
            if abs(t) <= 1:
                dx = rx * math.sqrt(1 - t * t)
                self._row(yy, (cx - dx) * SS, (cx + dx) * SS, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, col)

    def rounded(self, x0, y0, x1, y1, r, col):
        self.rect(x0 + r, y0, x1 - r, y1, col)
        self.rect(x0, y0 + r, x1, y1 - r, col)
        for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
            self.circle(cx, cy, r, col)

    def polygon(self, pts, col):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._row(yy, nodes[i] * SS, nodes[i + 1] * SS, col)

    def line(self, x1, y1, x2, y2, col, width):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist * SS / max(1.0, width * SS * 0.4)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, col)

    def polyline(self, pts, col, width, close=False):
        seq = list(pts) + ([pts[0]] if close else [])
        for a, b in zip(seq, seq[1:]):
            self.line(a[0], a[1], b[0], b[1], col, width)

    def arc(self, cx, cy, rx, ry, a0, a1, col, width):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 6))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], col, width)
            prev = p

    def star(self, cx, cy, r, col):
        pts = []
        for i in range(8):
            a = math.pi / 2 + i * math.pi / 4
            rad = r if i % 2 == 0 else r * 0.32
            pts.append((cx + rad * math.cos(a), cy - rad * math.sin(a)))
        self.polygon(pts, col)

    def text(self, x, y, s, size, col, weight, align="left"):
        """Stroke text; (x,y) = top-left, or center if align='center'."""
        cw = size * 0.72
        if align == "center":
            x -= cw * len(s) / 2
            y -= size / 2
        for i, ch in enumerate(s):
            self._glyph(x + i * cw, y, ch, size, col, weight, 0.0)

    def _glyph(self, x, y, ch, size, col, weight, rot_deg):
        glyph = GLYPHS.get(ch.upper())
        if not glyph:
            return
        scale = size / 6.0
        if ch.islower():
            scale *= 0.78
            y += size * 0.22
        a = math.radians(rot_deg)
        ca, sa = math.cos(a), math.sin(a)
        cxg, cyg = x + 2 * scale, y + 3 * scale
        for stroke in glyph:
            pts = []
            for gx, gy in stroke:
                px, py = x + gx * scale, y + gy * scale
                dx, dy = px - cxg, py - cyg
                pts.append((cxg + dx * ca - dy * sa, cyg + dx * sa + dy * ca))
            if len(pts) == 1:
                self.circle(pts[0][0], pts[0][1], weight / 2, col)
            else:
                self.polyline(pts, col, weight)

    def arc_text(self, s, cx, cy, radius, a0, a1, size, col, weight):
        for i, ch in enumerate(s):
            if ch == " ":
                continue
            t = i / max(1, len(s) - 1)
            ang = a0 + (a1 - a0) * t
            a = math.radians(ang)
            x = cx + radius * math.cos(a)
            y = cy + radius * math.sin(a)
            self._glyph(x - size * 0.36, y - size / 2, ch, size, col, weight, ang + 90)

    def png_bytes(self):
        # box downscale SSxSS -> SIZE, then encode PNG (stdlib zlib)
        raw = bytearray()
        buf, stride = self.buf, W * 3
        for y in range(SIZE):
            raw.append(0)
            r0 = (y * SS) * stride
            r1 = r0 + stride
            for x in range(SIZE):
                i = r0 + x * SS * 3
                j = r1 + x * SS * 3
                raw += bytes((
                    (buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) >> 2,
                    (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4]) >> 2,
                    (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5]) >> 2,
                ))

        def chunk(tag, data):
            c = struct.pack(">I", len(data)) + tag + data
            return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def draw():
    c = Canvas(NAVY)
    for i, (x, y) in enumerate([(70, 90), (180, 60), (880, 80), (950, 210), (60, 300),
                                (960, 760), (90, 860), (900, 920), (240, 950), (760, 60),
                                (40, 560), (985, 470)]):
        c.star(x, y, 9 if i % 3 else 13, CREAM)
    for i, col in enumerate([CORAL, AMBER, TEAL]):
        c.rect(0, 930 + i * 26, 1024, 943 + i * 26, col)

    cx, cy = 512, 500
    c.circle(cx, cy, 452, CORAL)
    c.circle(cx, cy, 428, CREAM)
    c.circle(cx, cy, 404, NAVY2)
    for i in range(72):  # stitch dashes
        a = i * math.pi / 36
        c.line(cx + 410 * math.cos(a), cy + 410 * math.sin(a),
               cx + 422 * math.cos(a), cy + 422 * math.sin(a), NAVY, 4)
    # screen-print stripes, chord-clipped inside the field
    for yy, col in [(640, TEAL_D), (690, TEAL), (740, (150, 105, 25))]:
        dy = yy + 11 - cy
        hw = math.sqrt(max(0, 404 ** 2 - dy ** 2)) - 4
        c.rounded(cx - hw, yy, cx + hw, yy + 22, 11, col)

    # crescent moon
    c.ellipse(262, 205, 762, 705, CREAM)
    c.ellipse(360, 165, 830, 635, NAVY2)
    for x, y, r in [(330, 330, 26), (300, 470, 34), (345, 590, 22)]:
        c.arc(x, y, r, r, 0, 360, AMBER, 7)

    # orbit ring + stars
    c.arc(512, 485, 298, 125, 0, 360, AMBER, 13)
    c.star(800, 430, 30, AMBER)
    c.star(235, 545, 22, CREAM)
    c.star(745, 330, 20, CREAM)

    # suit + collar + chest lamp
    c.rounded(330, 640, 695, 830, 70, TEAL_D)
    c.polygon([(430, 650), (595, 650), (512, 745)], CORAL)
    c.circle(512, 738, 26, AMBER)
    c.arc(512, 738, 26, 26, 0, 360, INK, 6)
    c.rect(472, 590, 553, 665, INK)

    # head dome + face + visor
    c.rounded(345, 285, 680, 625, 120, CREAM)
    c.arc(512, 455, 168, 170, 0, 360, INK, 10)
    c.rounded(385, 345, 640, 585, 90, INK)
    c.rounded(405, 405, 620, 500, 45, TEAL_D)
    for ex in (470, 555):
        c.circle(ex, 453, 25, AMBER)
        c.circle(ex - 1, 449, 9, CREAM)
    c.arc(512, 528, 43, 32, 15, 165, CREAM, 9)          # calm mouth
    c.line(420, 525, 438, 525, TEAL, 8)
    c.line(590, 525, 608, 525, TEAL, 8)
    # headset
    c.arc(512, 485, 183, 155, 180, 360, CORAL, 20)
    c.rounded(305, 420, 365, 545, 28, CORAL)
    c.rounded(660, 420, 720, 545, 28, CORAL)
    c.line(690, 540, 610, 600, CORAL, 14)
    c.circle(608, 608, 20, AMBER)
    # antenna beacon
    c.line(512, 290, 512, 205, CREAM, 12)
    c.star(512, 182, 34, AMBER)
    c.circle(512, 182, 16, CORAL)

    c.arc(512, 485, 298, 125, 15, 165, AMBER, 13)       # orbit front arc

    # lettering: short, large, correctly spelled (stroke font)
    c.arc_text("NIGHT SHIFT", cx, cy, 352, -158, -22, 62, CREAM, 11)
    c.polygon([(205, 800), (819, 800), (775, 905), (249, 905)], CORAL)
    c.polyline([(205, 800), (819, 800), (775, 905), (249, 905)], INK, 8, close=True)
    c.polygon([(205, 800), (150, 835), (205, 880)], AMBER)
    c.polygon([(819, 800), (874, 835), (819, 880)], AMBER)
    c.text(512, 853, "OPERATOR", 66, CREAM, 12, align="center")
    c.rounded(700, 640, 845, 712, 20, INK)
    c.polyline([(720, 640), (825, 640), (845, 660), (845, 692), (825, 712),
                (720, 712), (700, 692), (700, 660)], AMBER, 6, close=True)
    c.text(772, 677, "03:00", 38, AMBER, 8, align="center")
    return c.png_bytes()


def main():
    data = draw()
    dirs = []
    for d in (os.environ.get("MAKEFUN_OUTPUT_DIR"), "/output", "output"):
        if d and d not in dirs:
            dirs.append(d)
    for d in dirs:
        for name in ("entry.png", "image.png"):
            try:
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, name), "wb") as f:
                    f.write(data)
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
