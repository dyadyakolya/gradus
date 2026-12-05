from PIL import Image, ImageDraw
import math

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
LIGHT = (242, 242, 240)
GREY = (140, 140, 147)
DARKGREY = (86, 86, 92)
S = 512

def canvas():
    return Image.new("RGBA", (S, S), BG + (255,))

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def long_bolt(d, cx, cy, angle, length, thick, color):
    """Молния: два зуба, длина и толщина в пикселях."""
    L = length / 2.0
    w = thick / 2.0
    local = [
        (6, -L), (-w, -L * 0.10), (-w * 0.12, -L * 0.10),
        (-w * 0.75, L), (w, L * 0.12), (w * 0.10, L * 0.12),
    ]
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in local]
    d.polygon(pts, fill=color)

def bubble(d, box, color, tail):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=40, fill=color)
    d.polygon(tail, fill=color)

def v1():
    img = canvas(); d = ImageDraw.Draw(img)
    bubble(d, [44, 84, 204, 208], LIGHT, [(160, 198), (214, 262), (128, 202)])
    bubble(d, [308, 304, 468, 428], GREY, [(340, 314), (286, 250), (376, 310)])
    long_bolt(d, 256, 256, 45, 430, 74, ACCENT)
    return rounded_tile(img)

def v2():
    img = canvas(); d = ImageDraw.Draw(img)
    bubble(d, [44, 84, 204, 208], GREY, [(160, 198), (214, 262), (128, 202)])
    bubble(d, [308, 304, 468, 428], ACCENT, [(340, 314), (286, 250), (376, 310)])
    long_bolt(d, 256, 256, 45, 430, 74, LIGHT)
    return rounded_tile(img)

def v3():
    img = canvas(); d = ImageDraw.Draw(img)
    bubble(d, [52, 96, 200, 212], LIGHT, [(156, 202), (206, 258), (128, 206)])
    bubble(d, [312, 300, 460, 416], GREY, [(344, 310), (294, 254), (372, 306)])
    long_bolt(d, 256, 256, 45, 380, 88, ACCENT)
    return rounded_tile(img)

variants = [("K1", v1), ("K2", v2), ("K3-thick", v3)]
tiles = []
for name, fn in variants:
    t = fn()
    t.save(f"C:/ai/holywar/icon/konc_{name}.png")
    tiles.append((name, t))

GAP = 24
big = 320
sheet = Image.new("RGBA", (big * 3 + GAP * 4, big + 250), (242, 242, 240, 255))
dr = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate(tiles):
    x = GAP + i * (big + GAP)
    sheet.alpha_composite(t.resize((big, big), Image.LANCZOS), (x, GAP))
    dr.text((x + 8, GAP + 4), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, big + GAP * 2))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet10.png")
print("ok")
