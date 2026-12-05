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

# верхний левый пузырь (скошенный, как в наброске)
BUB_TL = [(58, 128), (204, 94), (214, 218), (76, 250)]
TAIL_TL = [(140, 240), (198, 320), (110, 246)]

def v1():
    img = canvas(); d = ImageDraw.Draw(img)
    d.polygon(BUB_TL, fill=WHITE)
    d.polygon(TAIL_TL, fill=WHITE)
    d.polygon(rot180(BUB_TL), fill=GREY)
    d.polygon(rot180(TAIL_TL), fill=GREY)
    # молния по диагонали
    a = math.radians(-45)
    ca, sa = math.cos(a), math.sin(a)
    L, w = 214, 36
    local = [(6, -L), (-w, -L * 0.10), (-w * 0.12, -L * 0.10),
             (-w * 0.75, L), (w, L * 0.12), (w * 0.10, L * 0.12)]
    pts = [(256 + x * ca - y * sa, 256 + x * sa + y * ca) for x, y in local]
    d.polygon(pts, fill=ACCENT)
    return rounded_tile(img)

def v2():
    """Пузыри с закруглением по углам (через маску)."""
    img = canvas()
    shape = Image.new("L", (S, S), 0)
    sd = ImageDraw.Draw(shape)
    for poly in (BUB_TL, TAIL_TL, rot180(BUB_TL), rot180(TAIL_TL)):
        sd.polygon(poly, fill=255)
    smooth = shape
    layer_w = Image.new("RGBA", (S, S), WHITE + (255,))
    layer_g = Image.new("RGBA", (S, S), GREY + (255,))
    img.paste(layer_w, (0, 0), shape)
    # перекрашиваем нижнюю половину в серый по маске повёрнутых фигур
    m2 = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(m2)
    md.polygon(rot180(BUB_TL), fill=255)
    md.polygon(rot180(TAIL_TL), fill=255)
    img.paste(layer_g, (0, 0), m2)
    # молния
    d = ImageDraw.Draw(img)
    a = math.radians(-45)
    ca, sa = math.cos(a), math.sin(a)
    L, w = 214, 30
    local = [(6, -L), (-w, -L * 0.10), (-w * 0.12, -L * 0.10),
             (-w * 0.75, L), (w, L * 0.12), (w * 0.10, L * 0.12)]
    pts = [(256 + x * ca - y * sa, 256 + x * sa + y * ca) for x, y in local]
    d.polygon(pts, fill=ACCENT)
    return rounded_tile(img)

v1().save("C:/ai/holywar/icon/user_S1.png")
v2().save("C:/ai/holywar/icon/user_S2.png")

sheet = Image.new("RGBA", (320 * 2 + 24 * 3, 320 + 240), (242, 242, 240, 255))
dr = ImageDraw.Draw(sheet)
for i, (name, path) in enumerate([("S1", "C:/ai/holywar/icon/user_S1.png"), ("S2", "C:/ai/holywar/icon/user_S2.png")]):
    t = Image.open(path)
    x = 24 + i * (320 + 24)
    sheet.alpha_composite(t.resize((320, 320), Image.LANCZOS), (x, 24))
    dr.text((x + 8, 28), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, 344))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet11.png")
print("ok")
