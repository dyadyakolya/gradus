from PIL import Image, ImageDraw
import math

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
S = 512

BOLT = [(30, -104), (-52, -4), (-8, -4), (-30, 104), (52, 0), (8, 0), (34, -104)]

def canvas():
    return Image.new("RGBA", (S, S), BG + (255,))

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def bolt(d, cx, cy, angle_deg, scale=1.0, color=ACCENT):
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for x, y in BOLT:
        x2, y2 = x * scale, y * scale
        pts.append((cx + x2 * ca - y2 * sa, cy + x2 * sa + y2 * ca))
    d.polygon(pts, fill=color)

def bubble_TL(d, fill):
    """Верхний левый пузырь, хвост вниз-вправо."""
    d.rounded_rectangle([46, 74, 226, 200], radius=44, fill=fill)
    d.polygon([(176, 190), (216, 246), (136, 196)], fill=fill)

def bubble_BR(d, fill):
    """Нижний правый пузырь, хвост вверх-влево."""
    d.rounded_rectangle([286, 312, 466, 438], radius=44, fill=fill)
    d.polygon([(336, 322), (296, 266), (376, 316)], fill=fill)

def bubble_TR(d, fill):
    d.rounded_rectangle([286, 74, 466, 200], radius=44, fill=fill)
    d.polygon([(336, 190), (296, 246), (376, 196)], fill=fill)

def bubble_BL(d, fill):
    d.rounded_rectangle([46, 312, 226, 438], radius=44, fill=fill)
    d.polygon([(176, 322), (216, 266), (136, 316)], fill=fill)

def v1():
    img = canvas(); d = ImageDraw.Draw(img)
    bubble_TL(d, DIM); bubble_BR(d, ACCENT)
    bolt(d, 256, 256, 45, 0.95)
    return rounded_tile(img)

def v2():
    img = canvas(); d = ImageDraw.Draw(img)
    bubble_TR(d, DIM); bubble_BL(d, ACCENT)
    bolt(d, 256, 256, -45, 0.95)
    return rounded_tile(img)

def v3():
    """Молния вертикальная, пузыри по диагонали."""
    img = canvas(); d = ImageDraw.Draw(img)
    bubble_TL(d, DIM); bubble_BR(d, ACCENT)
    bolt(d, 256, 256, 0, 1.05)
    return rounded_tile(img)

def v4():
    """Пузыри крупнее, молния тоньше и по диагонали."""
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle([34, 62, 224, 196], radius=46, fill=DIM)
    d.polygon([(172, 186), (214, 244), (130, 192)], fill=DIM)
    d.rounded_rectangle([288, 316, 478, 450], radius=46, fill=ACCENT)
    d.polygon([(340, 326), (298, 268), (382, 320)], fill=ACCENT)
    bolt(d, 256, 256, 45, 0.9)
    return rounded_tile(img)

variants = [("V1-TLBR", v1), ("V2-TRBL", v2), ("V3-vert", v3), ("V4-big", v4)]
tiles = []
for name, fn in variants:
    t = fn()
    t.save(f"C:/ai/holywar/icon/diag_{name}.png")
    tiles.append((name, t))

GAP = 24
big = 300
sheet = Image.new("RGBA", (big * 4 + GAP * 5, big + 240), (242, 242, 240, 255))
dr = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate(tiles):
    x = GAP + i * (big + GAP)
    sheet.alpha_composite(t.resize((big, big), Image.LANCZOS), (x, GAP))
    dr.text((x + 8, GAP + 4), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, big + GAP * 2))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet8.png")
print("ok")
