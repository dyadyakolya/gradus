import math
from PIL import Image, ImageDraw

BG = (11, 11, 12)
WHITE = (242, 242, 240)
ACCENT = (232, 163, 61)
S = 1024
SS = 2

def bolt(cx, cy, half_len, angle, w=0.34, kink=0.26):
    """Молния: две точки-острия и два колена."""
    A = (0.00, -1.00)
    B = (-1.00 * w, -1.00 * kink)
    C = (-0.14 * w, -1.00 * kink)
    D = (-0.90 * w, 1.00)
    E = (1.00 * w, 1.00 * kink)
    F = (0.14 * w, 1.00 * kink)
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for nx, ny in (A, B, C, D, E, F):
        x, y = nx * half_len, ny * half_len
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts

def scaled(pts, k):
    return [(x * k, y * k) for x, y in pts]

def scale_box(box, k):
    x0, y0, x1, y1 = box
    return [x0 * k, y0 * k, x1 * k, y1 * k]

def solid(d, pts, color, outline=0, outline_color=BG):
    if outline > 0:
        d.line(pts + [pts[0]], fill=outline_color, width=outline, joint="curve")
    d.polygon(pts, fill=color)

LEFT_BOX = (34, 362, 380, 646)
LEFT_R = 52
LEFT_TAIL = [(128, 632), (86, 742), (244, 646)]

RIGHT_BOX = (604, 352, 982, 660)
RIGHT_R = 52
RIGHT_TAIL = [(868, 646), (930, 734), (756, 652)]

WHITE_BOLT = bolt(452, 512, 575, -9, 0.34, 0.24)
ORANGE_BOLT = bolt(566, 512, 575, -9, 0.34, 0.24)

SPARKS = [(730, 126, 90, -26), (292, 752, 76, -6), (668, 736, 82, 6)]

def render(k):
    W = S * k
    img = Image.new("RGB", (W, W), BG)
    d = ImageDraw.Draw(img)

    d.rounded_rectangle(scale_box(LEFT_BOX, k), radius=LEFT_R * k, fill=WHITE)
    d.polygon(scaled(LEFT_TAIL, k), fill=WHITE)
    d.rounded_rectangle(scale_box(RIGHT_BOX, k), radius=RIGHT_R * k, fill=ACCENT)
    d.polygon(scaled(RIGHT_TAIL, k), fill=ACCENT)

    solid(d, scaled(WHITE_BOLT, k), WHITE, outline=int(18 * k))
    solid(d, scaled(ORANGE_BOLT, k), ACCENT, outline=int(20 * k))

    for cx, cy, hl, ang in SPARKS:
        solid(d, scaled(bolt(cx, cy, hl, ang, 0.38), k), ACCENT, outline=int(8 * k))
    return img

render(SS).resize((S, S), Image.LANCZOS).save("C:/ai/holywar/icon/newconcept-1024.png")
print("ok")
