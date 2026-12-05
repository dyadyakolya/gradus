from PIL import Image, ImageDraw
import math

BG = (11, 11, 12)
WHITE = (242, 242, 240)
GREY = (140, 140, 147)
ACCENT = (232, 163, 61)
S = 512

def canvas():
    return Image.new("RGBA", (S, S), BG + (255,))

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def rot180(pts):
    return [(S - x, S - y) for x, y in pts]

# верхний левый пузырь: скруглённый прямоугольник + хвост к центру
TL_BOX = [66, 96, 234, 208]
TL_R = 26
TL_TAIL = [(186, 200), (238, 254), (152, 204)]

def draw_bubble(d, box, r, tail, color):
    d.rounded_rectangle(box, radius=r, fill=color)
    d.polygon(tail, fill=color)

def bolt_along_axis(d, thick, length, color, kink=0.34, steps=2):
    """Молния вдоль диагонали x+y=512, симметричная относительно центра."""
    cx, cy = S / 2, S / 2
    a = math.radians(-45)
    ca, sa = math.cos(a), math.sin(a)
    L = length / 2
    w = thick / 2
    # половина молнии: от верхнего острия до центра
    top = [(0, -L), (-w, -L * kink), (-w * 0.15, -L * kink), (-w * 0.85, 0)]
    bottom = [(S - 0, S - 0)]  # placeholder
    pts = list(top)
    # нижняя половина — поворот верхней на 180 вокруг центра
    for x, y in top:
        pts.append((-x, -y))
    screen = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]
    d.polygon(screen, fill=color)

def v1():
    img = canvas(); d = ImageDraw.Draw(img)
    draw_bubble(d, TL_BOX, TL_R, TL_TAIL, WHITE)
    draw_bubble(d, [S - TL_BOX[2], S - TL_BOX[3], S - TL_BOX[0], S - TL_BOX[1]], TL_R, rot180(TL_TAIL), GREY)
    bolt_along_axis(d, 86, 470, ACCENT)
    return rounded_tile(img)

def v2():
    """Пузыри крупнее, молния короче."""
    img = canvas(); d = ImageDraw.Draw(img)
    box = [58, 88, 242, 212]
    tail = [(190, 204), (244, 258), (154, 208)]
    draw_bubble(d, box, 30, tail, WHITE)
    draw_bubble(d, [S - box[2], S - box[3], S - box[0], S - box[1]], 30, rot180(tail), GREY)
    bolt_along_axis(d, 80, 420, ACCENT)
    return rounded_tile(img)

v1().save("C:/ai/holywar/icon/sym_1.png")
v2().save("C:/ai/holywar/icon/sym_2.png")

# проверка симметрии: поворот на 180 и наложение
a = Image.open("C:/ai/holywar/icon/sym_1.png")
b = a.rotate(180)
diff = Image.new("RGBA", a.size, (0, 0, 0, 255))
from PIL import ImageChops
d1 = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
diff.paste(d1, (0, 0))

sheet = Image.new("RGBA", (320 * 3 + 24 * 4, 320 + 240), (242, 242, 240, 255))
dr = ImageDraw.Draw(sheet)
items = [("S1", a), ("S2", Image.open("C:/ai/holywar/icon/sym_2.png")), ("diff180", d1)]
for i, (name, t) in enumerate(items):
    x = 24 + i * (320 + 24)
    sheet.alpha_composite(t.convert("RGBA").resize((320, 320), Image.LANCZOS), (x, 24))
    dr.text((x + 8, 28), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.convert("RGBA").resize((sz, sz), Image.LANCZOS), (sx, 344))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet12.png")
print("ok")
