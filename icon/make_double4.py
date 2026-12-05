import math
from PIL import Image, ImageDraw

BG = (11, 11, 12)
WHITE = (242, 242, 240)
ACCENT = (232, 163, 61)
S = 1024
SS = 2

def bolt(cx, cy, half_len, angle, w=0.30):
    """Классическая молния: 6 точек, ширина w от полудины."""
    A = (0.00 * half_len, -1.00 * half_len)
    B = (-1.00 * w * half_len, -0.18 * half_len)
    C = (-0.12 * w * half_len, -0.18 * half_len)
    D = (-0.95 * w * half_len, 1.00 * half_len)
    E = (1.00 * w * half_len, 0.18 * half_len)
    F = (0.12 * w * half_len, 0.18 * half_len)
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in (A, B, C, D, E, F)]

def scaled(pts, k):
    return [(x * k, y * k) for x, y in pts]

def scale_box(box, k):
    x0, y0, x1, y1 = box
    return [x0 * k, y0 * k, x1 * k, y1 * k]

def grow(pts, d):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        vx, vy = x - cx, y - cy
        ln = math.hypot(vx, vy) or 1
        out.append((x + vx / ln * d, y + vy / ln * d))
    return out

LEFT_BOX = (34, 360, 382, 648)
LEFT_R = 52
LEFT_TAIL = [(130, 634), (88, 744), (246, 648)]

RIGHT_BOX = (600, 350, 980, 662)
RIGHT_R = 52
RIGHT_TAIL = [(866, 648), (928, 736), (754, 654)]

WHITE_BOLT = bolt(455, 512, 570, -10, 0.32)
ORANGE_BOLT = bolt(560, 512, 570, -10, 0.32)

SPARKS = [(726, 128, 92, -26), (296, 748, 78, -8), (664, 730, 84, 4)]

def render(k):
    W = S * k
    img = Image.new("RGB", (W, W), BG)
    d = ImageDraw.Draw(img)

    d.rounded_rectangle(scale_box(LEFT_BOX, k), radius=LEFT_R * k, fill=WHITE)
    d.polygon(scaled(LEFT_TAIL, k), fill=WHITE)
    d.rounded_rectangle(scale_box(RIGHT_BOX, k), radius=RIGHT_R * k, fill=ACCENT)
    d.polygon(scaled(RIGHT_TAIL, k), fill=ACCENT)

    # белая молния
    d.polygon(scaled(grow(WHITE_BOLT, 14), k), fill=BG)
    d.polygon(scaled(WHITE_BOLT, k), fill=WHITE)

    # оранжевая поверх, с контуром
    d.polygon(scaled(grow(ORANGE_BOLT, 14), k), fill=BG)
    d.polygon(scaled(ORANGE_BOLT, k), fill=ACCENT)

    for cx, cy, hl, ang in SPARKS:
        p = bolt(cx, cy, hl, ang, 0.34)
        d.polygon(scaled(grow(p, 6), k), fill=BG)
        d.polygon(scaled(p, k), fill=ACCENT)
    return img

render(SS).resize((S, S), Image.LANCZOS).save("C:/ai/holywar/icon/newconcept-1024.png")
print("ok")
