import math
from PIL import Image, ImageDraw

BG = (11, 11, 12)
WHITE = (242, 242, 240)
ACCENT = (232, 163, 61)
S = 1024
SS = 2

# нормированная молния: длина 2L, амплитуда ~0.4L
NORM = [
    (0.00, -1.00),
    (-0.20, -0.10),
    (-0.04, -0.10),
    (-0.14, 1.00),
    (0.20, 0.10),
    (0.04, 0.10),
]

def bolt(cx, cy, half_len, angle, amp=0.20):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for nx, ny in NORM:
        x = nx * half_len * (amp / 0.20)
        y = ny * half_len
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts

def scaled(pts, k):
    return [(x * k, y * k) for x, y in pts]

def scale_box(box, k):
    x0, y0, x1, y1 = box
    return [x0 * k, y0 * k, x1 * k, y1 * k]

def offset_poly(pts, d):
    """Грубое расширение полигона от центра для контура."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        vx, vy = x - cx, y - cy
        ln = math.hypot(vx, vy) or 1
        out.append((x + vx / ln * d, y + vy / ln * d))
    return out

LEFT_BOX = (44, 368, 392, 648)
LEFT_R = 54
LEFT_TAIL = [(140, 632), (104, 740), (248, 646)]

RIGHT_BOX = (588, 356, 962, 660)
RIGHT_R = 54
RIGHT_TAIL = [(850, 646), (912, 728), (744, 652)]

WHITE_BOLT = bolt(500, 520, 560, -9)
ORANGE_BOLT = bolt(566, 520, 560, -9)

SPARKS = [
    (716, 150, 100, -22),
    (330, 720, 86, -12),
    (640, 700, 96, -6),
]

def draw(k=1, bg=BG):
    img = Image.new("RGB", (S * k, S * k), bg)
    d = ImageDraw.Draw(img)

    # пузыри
    d.rounded_rectangle(scale_box(LEFT_BOX, k), radius=LEFT_R * k, fill=WHITE)
    d.polygon(scaled(LEFT_TAIL, k), fill=WHITE)
    d.rounded_rectangle(scale_box(RIGHT_BOX, k), radius=RIGHT_R * k, fill=ACCENT)
    d.polygon(scaled(RIGHT_TAIL, k), fill=ACCENT)

    # белая молния с контуром
    d.polygon(scaled(offset_poly(WHITE_BOLT, 16), k), fill=bg)
    d.polygon(scaled(WHITE_BOLT, k), fill=WHITE)

    # оранжевая молния с контуром — поверх
    d.polygon(scaled(offset_poly(ORANGE_BOLT, 16), k), fill=bg)
    d.polygon(scaled(ORANGE_BOLT, k), fill=ACCENT)

    # искры
    for cx, cy, hl, ang in SPARKS:
        p = bolt(cx, cy, hl, ang)
        d.polygon(scaled(offset_poly(p, 7), k), fill=bg)
        d.polygon(scaled(p, k), fill=ACCENT)

    return img

big = draw(SS).resize((S, S), Image.LANCZOS)
big.save("C:/ai/holywar/icon/newconcept-1024.png")

# --- SVG ---
def hexc(c):
    return "#%02x%02x%02x" % c

def poly(pts, fill):
    return f'  <polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" />\n'

svg = ['<?xml version="1.0" encoding="UTF-8"?>\n',
       '<svg width="1024" height="1024" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">\n',
       f'  <rect width="1024" height="1024" fill="{hexc(BG)}" />\n']
svg.append(f'  <rect x="{LEFT_BOX[0]}" y="{LEFT_BOX[1]}" width="{LEFT_BOX[2]-LEFT_BOX[0]}" height="{LEFT_BOX[3]-LEFT_BOX[1]}" rx="{LEFT_R}" fill="{hexc(WHITE)}" />\n')
svg.append(poly(LEFT_TAIL, hexc(WHITE)))
svg.append(f'  <rect x="{RIGHT_BOX[0]}" y="{RIGHT_BOX[1]}" width="{RIGHT_BOX[2]-RIGHT_BOX[0]}" height="{RIGHT_BOX[3]-RIGHT_BOX[1]}" rx="{RIGHT_R}" fill="{hexc(ACCENT)}" />\n')
svg.append(poly(RIGHT_TAIL, hexc(ACCENT)))
svg.append(poly(offset_poly(WHITE_BOLT, 16), hexc(BG)))
svg.append(poly(WHITE_BOLT, hexc(WHITE)))
svg.append(poly(offset_poly(ORANGE_BOLT, 16), hexc(BG)))
svg.append(poly(ORANGE_BOLT, hexc(ACCENT)))
for cx, cy, hl, ang in SPARKS:
    p = bolt(cx, cy, hl, ang)
    svg.append(poly(offset_poly(p, 7), hexc(BG)))
    svg.append(poly(p, hexc(ACCENT)))
svg.append('</svg>\n')
open("C:/ai/holywar/logo-double.svg", "w", encoding="utf-8").write("".join(svg))
print("ok")
