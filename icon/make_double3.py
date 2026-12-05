import math
from PIL import Image, ImageDraw, ImageChops

BG = (11, 11, 12)
WHITE = (242, 242, 240)
ACCENT = (232, 163, 61)
S = 1024
SS = 2

# широкая молния: длина 2L, амплитуда amp*L
def bolt(cx, cy, half_len, angle, amp=0.42):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    unit = [
        (0.00, -1.00),
        (-amp, -0.12),
        (-0.10 * amp, -0.12),
        (-0.46 * amp, 1.00),
        (0.62 * amp, 0.12),
        (0.12 * amp, 0.12),
    ]
    pts = []
    for nx, ny in unit:
        x = nx * half_len
        y = ny * half_len
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts

def scaled(pts, k):
    return [(x * k, y * k) for x, y in pts]

def scale_box(box, k):
    x0, y0, x1, y1 = box
    return [x0 * k, y0 * k, x1 * k, y1 * k]

LEFT_BOX = (36, 362, 384, 650)
LEFT_R = 50
LEFT_TAIL = [(132, 636), (92, 744), (244, 650)]

RIGHT_BOX = (598, 352, 978, 664)
RIGHT_R = 50
RIGHT_TAIL = [(862, 650), (924, 736), (752, 656)]

MAIN = bolt(512, 512, 580, -7)
SPARKS = [
    (720, 132, 96, -24),
    (300, 742, 80, -10),
    (648, 726, 88, -2),
]

def render(k, bg=BG):
    W = S * k
    img = Image.new("RGB", (W, W), bg)
    d = ImageDraw.Draw(img)

    # пузыри
    d.rounded_rectangle(scale_box(LEFT_BOX, k), radius=LEFT_R * k, fill=WHITE)
    d.polygon(scaled(LEFT_TAIL, k), fill=WHITE)
    d.rounded_rectangle(scale_box(RIGHT_BOX, k), radius=RIGHT_R * k, fill=ACCENT)
    d.polygon(scaled(RIGHT_TAIL, k), fill=ACCENT)

    m = scaled(MAIN, k)

    # тёмный контур молнии
    d.polygon(m, fill=bg)

    # белая молния чуть меньше (контур остаётся)
    inner = scaled(bolt(512, 512, 562, -7), k)
    d.polygon(inner, fill=WHITE)

    # оранжевая часть: маска «молния правее шва»
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(inner, fill=255)
    seam = Image.new("L", (W, W), 0)
    seam_x = (556 + 20) * k
    ImageDraw.Draw(seam).rectangle([seam_x, 0, W, W], fill=255)
    mask = ImageChops.multiply(mask, seam)
    orange = Image.new("RGB", (W, W), ACCENT)
    img.paste(orange, (0, 0), mask)

    # искры
    for cx, cy, hl, ang in SPARKS:
        p = scaled(bolt(cx, cy, hl, ang, 0.5), k)
        d.polygon(p, fill=ACCENT)

    return img

render(SS).resize((S, S), Image.LANCZOS).save("C:/ai/holywar/icon/newconcept-1024.png")
print("ok")
