from PIL import Image, ImageDraw, ImageChops
import math

BG = (11, 11, 12)
WHITE = (242, 242, 240)
GREY = (140, 140, 147)
ACCENT = (232, 163, 61)
S = 512

# проверенная форма молнии (вертикальная, остриё вверх)
BOLT6 = [(8, -118), (-62, -12), (-16, -12), (-34, 118), (62, 2), (16, 2)]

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

def bolt(d, angle, scale, color):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for x, y in BOLT6:
        x2, y2 = x * scale, y * scale
        pts.append((S / 2 + x2 * ca - y2 * sa, S / 2 + x2 * sa + y2 * ca))
    d.polygon(pts, fill=color)

TL_BOX = [62, 92, 236, 210]
TL_TAIL = [(186, 198), (250, 256), (150, 204)]

def bubble(d, box, tail, color, r=28):
    d.rounded_rectangle(box, radius=r, fill=color)
    d.polygon(tail, fill=color)

def make(bolt_scale, angle=45, bigger=False):
    img = canvas(); d = ImageDraw.Draw(img)
    box = TL_BOX if not bigger else [54, 84, 244, 216]
    tail = TL_TAIL if not bigger else [(190, 204), (254, 258), (152, 210)]
    bubble(d, box, tail, WHITE)
    bubble(d, [S - box[2], S - box[3], S - box[0], S - box[1]], rot180(tail), GREY)
    bolt(d, angle, bolt_scale, ACCENT)
    return rounded_tile(img)

a = make(1.45)
b = make(1.30)
c = make(1.40, bigger=True)

for name, im in [("symA", a), ("symB", b), ("symC", c)]:
    im.save(f"C:/ai/holywar/icon/{name}.png")

# симметрия: сравниваем маски альфы после поворота на 180
alpha = a.split()[3]
alpha_rot = alpha.rotate(180)
diff = ImageChops.difference(alpha, alpha_rot)
bbox = diff.getbbox()
sym_ok = bbox is None or max(diff.getextrema()) <= 8

sheet = Image.new("RGBA", (320 * 4 + 24 * 5, 320 + 240), (242, 242, 240, 255))
dr = ImageDraw.Draw(sheet)
items = [("A", a), ("B", b), ("C-big", c), ("alpha-diff", diff.convert("RGBA"))]
for i, (name, t) in enumerate(items):
    x = 24 + i * (320 + 24)
    sheet.alpha_composite(t.convert("RGBA").resize((320, 320), Image.LANCZOS), (x, 24))
    dr.text((x + 8, 28), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.convert("RGBA").resize((sz, sz), Image.LANCZOS), (sx, 344))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet13.png")
print("sym_ok:", sym_ok, "bbox:", bbox, "max_diff:", max(diff.getextrema()))
