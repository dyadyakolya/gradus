import math
from PIL import Image, ImageDraw

BG = (11, 11, 12)
WHITE = (242, 242, 240)
ACCENT = (232, 163, 61)
S = 1024
SS = 2  # суперсэмплинг

def bolt(cx, cy, length, width, angle):
    """Полигон молнии с центром в (cx, cy)."""
    L = length / 2
    w = width / 2
    local = [
        (0.10 * w, -L),
        (-w, -0.12 * L),
        (-0.15 * w, -0.12 * L),
        (-0.55 * w, L),
        (w, 0.10 * L),
        (0.18 * w, 0.10 * L),
    ]
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in local]

def scaled(pts, k):
    return [(x * k, y * k) for x, y in pts]

def scale_box(box, k):
    x0, y0, x1, y1 = box
    return [x0 * k, y0 * k, x1 * k, y1 * k]

# --- геометрия (в координатах 1024) ---
LEFT_BOX = (44, 368, 392, 648)
LEFT_R = 54
LEFT_TAIL = [(148, 636), (112, 736), (246, 648)]

RIGHT_BOX = (588, 356, 962, 660)
RIGHT_R = 54
RIGHT_TAIL = [(842, 648), (902, 726), (742, 652)]

MAIN_WHITE = bolt(505, 512, 1120, 250, -9)
MAIN_ORANGE = bolt(560, 512, 1120, 250, -9)

SPARKS = [
    (712, 150, 190, 44, -22),
    (330, 706, 150, 34, -14),
    (652, 690, 170, 38, -8),
    (470, 780, 130, 30, -30),
]

def draw(k=1):
    img = Image.new("RGB", (S * k, S * k), BG)
    d = ImageDraw.Draw(img)

    # пузыри
    d.rounded_rectangle(scale_box(LEFT_BOX, k), radius=LEFT_R * k, fill=WHITE)
    d.polygon(scaled(LEFT_TAIL, k), fill=WHITE)
    d.rounded_rectangle(scale_box(RIGHT_BOX, k), radius=RIGHT_R * k, fill=ACCENT)
    d.polygon(scaled(RIGHT_TAIL, k), fill=ACCENT)

    # молния: белая подложка, оранжевая поверх со сдвигом
    d.polygon(scaled(MAIN_WHITE, k), fill=WHITE)
    d.polygon(scaled(MAIN_ORANGE, k), fill=ACCENT)

    # искры
    for cx, cy, ln, wd, ang in SPARKS:
        d.polygon(scaled(bolt(cx, cy, ln, wd, ang), k), fill=ACCENT)

    return img

big = draw(SS)
big = big.resize((S, S), Image.LANCZOS)
big.save("C:/ai/holywar/icon/newconcept-1024.png")
print("png ok")

# --- SVG с теми же координатами ---
def poly(pts, fill):
    return f'  <polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" />\n'

def hexc(c):
    return "#%02x%02x%02x" % c

svg = ['<?xml version="1.0" encoding="UTF-8"?>\n',
       f'<svg width="1024" height="1024" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">\n',
       f'  <rect width="1024" height="1024" fill="{hexc(BG)}" />\n']
svg.append(f'  <rect x="{LEFT_BOX[0]}" y="{LEFT_BOX[1]}" width="{LEFT_BOX[2]-LEFT_BOX[0]}" '
           f'height="{LEFT_BOX[3]-LEFT_BOX[1]}" rx="{LEFT_R}" fill="{hexc(WHITE)}" />\n')
svg.append(poly(LEFT_TAIL, hexc(WHITE)))
svg.append(f'  <rect x="{RIGHT_BOX[0]}" y="{RIGHT_BOX[1]}" width="{RIGHT_BOX[2]-RIGHT_BOX[0]}" '
           f'height="{RIGHT_BOX[3]-RIGHT_BOX[1]}" rx="{RIGHT_R}" fill="{hexc(ACCENT)}" />\n')
svg.append(poly(RIGHT_TAIL, hexc(ACCENT)))
svg.append(poly(MAIN_WHITE, hexc(WHITE)))
svg.append(poly(MAIN_ORANGE, hexc(ACCENT)))
for cx, cy, ln, wd, ang in SPARKS:
    svg.append(poly(bolt(cx, cy, ln, wd, ang), hexc(ACCENT)))
svg.append('</svg>\n')
open("C:/ai/holywar/logo-double.svg", "w", encoding="utf-8").write("".join(svg))
print("svg ok")
