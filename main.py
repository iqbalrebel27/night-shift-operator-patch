#!/usr/bin/env python3
"""Night Shift Operator — retro-futuristic mission patch (original PIL art).
Writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (else /output/entry.png).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 3  # supersample factor
W = 1024 * S

NAVY = (9, 14, 38)
NAVY2 = (16, 28, 66)
TEAL = (18, 165, 165)
TEAL_D = (10, 95, 110)
CREAM = (250, 238, 205)
CORAL = (238, 76, 60)
AMBER = (255, 176, 32)
INK = (7, 10, 26)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "DejaVuSans-Bold.ttf",
]


def font(size):
    for p in FONT_PATHS:
        try:
            return ImageFont.truetype(p, size * S)
        except Exception:
            pass
    return ImageFont.load_default()


def sc(*vals):
    return tuple(v * S for v in vals)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append(((cx + rad * math.cos(ang)) * S, (cy - rad * math.sin(ang)) * S))
    d.polygon(pts, fill=fill)


def arc_text(img, text, cx, cy, radius, start_deg, end_deg, fnt, fill):
    n = len(text)
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        t = i / max(1, n - 1)
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        tile = Image.new("RGBA", (220 * S, 220 * S), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((110 * S, 110 * S), ch, font=fnt, fill=fill, anchor="mm")
        rot = math.degrees(ang) + 90
        tile = tile.rotate(-rot, resample=Image.BICUBIC, center=(110 * S, 110 * S))
        img.alpha_composite(tile, (int((x - 110) * S), int((y - 110) * S)))


def draw():
    img = Image.new("RGBA", (W, W), NAVY + (255,))
    d = ImageDraw.Draw(img, "RGBA")

    # backdrop: deep-space field with fixed stars + retro horizon stripes
    stars = [(70, 90), (180, 60), (880, 80), (950, 210), (60, 300), (960, 760),
             (90, 860), (900, 920), (240, 950), (760, 60), (40, 560), (985, 470)]
    for i, (x, y) in enumerate(stars):
        star(d, x, y, 9 if i % 3 else 13, CREAM + (200,))
    for i, col in enumerate([CORAL, AMBER, TEAL]):
        y = 930 + i * 26
        d.rectangle(sc(0, y, 1024, y + 13), fill=col + (255,))

    cx, cy = 512, 500
    # patch body: coral rim, cream stitch ring, navy field
    d.ellipse(sc(cx - 452, cy - 452, cx + 452, cy + 452), fill=CORAL)
    d.ellipse(sc(cx - 428, cy - 428, cx + 428, cy + 428), fill=CREAM)
    d.ellipse(sc(cx - 404, cy - 404, cx + 404, cy + 404), fill=NAVY2)
    # stitch dashes on cream ring
    for i in range(72):
        a = i * math.pi / 36
        x1, y1 = cx + 410 * math.cos(a), cy + 410 * math.sin(a)
        x2, y2 = cx + 422 * math.cos(a), cy + 422 * math.sin(a)
        d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=NAVY, width=4 * S)

    # inner sky: screen-print stripes clipped inside the patch field
    stripes = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    for yy, col in [(640, TEAL_D), (690, TEAL), (740, AMBER)]:
        sd.rectangle(sc(cx - 404, yy, cx + 404, yy + 22), fill=col + (170,))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(sc(cx - 404, cy - 404, cx + 404, cy + 404), fill=255)
    img.alpha_composite(Image.composite(stripes, Image.new("RGBA", (W, W), (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(img, "RGBA")

    # big crescent moon behind operator
    d.ellipse(sc(262, 205, 762, 705), fill=CREAM)
    d.ellipse(sc(360, 165, 830, 635), fill=NAVY2)
    # moon craters on the crescent limb
    for (x, y, r) in [(330, 330, 26), (300, 470, 34), (345, 590, 22)]:
        d.ellipse(sc(x - r, y - r, x + r, y + r), outline=AMBER, width=7 * S)

    # orbit ring around head (behind, then front arc later)
    d.ellipse(sc(215, 360, 810, 610), outline=AMBER, width=13 * S)
    star(d, 800, 430, 30, AMBER)
    star(d, 235, 545, 22, CREAM)
    star(d, 745, 330, 20, CREAM)

    # ---- robot operator head (bold silhouette) ----
    # shoulders / suit
    d.rounded_rectangle(sc(330, 640, 695, 830), radius=70 * S, fill=TEAL_D, outline=INK, width=10 * S)
    d.polygon([sc(430, 650), sc(595, 650), sc(512, 745)], fill=CORAL)  # collar V
    d.ellipse(sc(487, 712, 538, 763), fill=AMBER, outline=INK, width=6 * S)  # chest lamp
    # neck
    d.rectangle(sc(472, 590, 553, 665), fill=INK)
    # head dome
    d.rounded_rectangle(sc(345, 285, 680, 625), radius=120 * S, fill=CREAM, outline=INK, width=12 * S)
    # face plate
    d.rounded_rectangle(sc(385, 345, 640, 585), radius=90 * S, fill=INK)
    # visor glow band + eyes (awake, on watch)
    d.rounded_rectangle(sc(405, 405, 620, 500), radius=45 * S, fill=TEAL_D)
    d.ellipse(sc(445, 428, 495, 478), fill=AMBER)
    d.ellipse(sc(530, 428, 580, 478), fill=AMBER)
    d.ellipse(sc(460, 440, 478, 458), fill=CREAM)
    d.ellipse(sc(545, 440, 563, 458), fill=CREAM)
    # calm mouth line + cheek vents
    d.arc(sc(470, 495, 555, 560), start=15, end=165, fill=CREAM, width=9 * S)
    for x in (420, 590):
        d.line(sc(x, 525, x + 18, 525), fill=TEAL, width=8 * S)
    # headset ear cups + mic boom
    d.rounded_rectangle(sc(305, 420, 365, 545), radius=28 * S, fill=CORAL, outline=INK, width=9 * S)
    d.rounded_rectangle(sc(660, 420, 720, 545), radius=28 * S, fill=CORAL, outline=INK, width=9 * S)
    d.arc(sc(330, 330, 695, 640), start=180, end=360, fill=CORAL, width=20 * S)
    d.line(sc(690, 540, 610, 600), fill=CORAL, width=14 * S)
    d.ellipse(sc(588, 588, 628, 628), fill=AMBER, outline=INK, width=6 * S)
    # antenna with beacon
    d.line(sc(512, 290, 512, 205), fill=CREAM, width=12 * S)
    star(d, 512, 182, 34, AMBER)
    d.ellipse(sc(496, 166, 528, 198), fill=CORAL, outline=INK, width=5 * S)

    # front arc of orbit ring crossing the suit
    d.arc(sc(215, 360, 810, 610), start=15, end=165, fill=AMBER, width=13 * S)

    # ---- lettering (short, large, correctly spelled) ----
    arc_text(img, "NIGHT SHIFT", cx, cy, 352, -158, -22, font(64), CREAM + (255,))
    # bottom ribbon banner
    d.polygon([sc(205, 800), sc(819, 800), sc(775, 905), sc(249, 905)], fill=CORAL, outline=INK, width=8 * S)
    d.polygon([sc(205, 800), sc(150, 835), sc(205, 880)], fill=AMBER, outline=INK, width=7 * S)
    d.polygon([sc(819, 800), sc(874, 835), sc(819, 880)], fill=AMBER, outline=INK, width=7 * S)
    d.text(sc(512, 852), "OPERATOR", font=font(72), fill=CREAM, anchor="mm",
           stroke_width=2 * S, stroke_fill=INK)
    # time chip
    d.rounded_rectangle(sc(700, 640, 845, 712), radius=20 * S, fill=INK, outline=AMBER, width=6 * S)
    d.text(sc(772, 677), "03:00", font=font(46), fill=AMBER, anchor="mm")

    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    img = draw()
    try:
        os.makedirs(out_dir, exist_ok=True)
        img.save(os.path.join(out_dir, "entry.png"), "PNG", optimize=True)
    except Exception:
        pass
    # best-effort mirror beside the program
    try:
        mirror = os.path.join(os.getcwd(), "output")
        if os.path.abspath(mirror) != os.path.abspath(out_dir):
            os.makedirs(mirror, exist_ok=True)
            img.save(os.path.join(mirror, "entry.png"), "PNG", optimize=True)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
