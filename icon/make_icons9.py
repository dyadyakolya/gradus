from PIL import Image, ImageDraw
import math

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
S = 512

# простая молния: 6 точек, толстая
BOLT6 = [(8, -118), (-62, -12), (-16, -12), (-34, 118), (62, 2), (16, 2)]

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
    for x, y in BOLT6:
        x2, y2 = x * scale, y * scale
        pts.append((cx + x2 * ca - y2 * sa, cy + x2 * sa + y2 * ca))
    d.polygon(pts, fill=color)

def pair(d, left_color, right_color, inset=0):
    # верхний левый
    d.rounded_rectangle([42 + inset, 70 + inset, 222 - inset, 196 - inset], radius=44, fill=left_color)
    d.polygon([(172 - inset, 186 - inset), (214 - inset, 244 - inset), (128 - inset, 192 - inset)], fill=left_color)
    # нижний правый
    d.rounded_rectangle([290 - inset, 316 + inset, 470 - inset, 442 + inset], radius=44, fill=right_color)
    d.polygon([(340 + inset, 326 + inset), (298 + inset, 268 + inset), (384 - inset, 320 + inset)], fill=right_color)

def v1():
    img = canvas(); d = ImageDraw.Draw(img)
    pair(d, DIM, ACCENT)
    bolt(d, 256, 256, 45, 1.0)
    return rounded_tile(img)

def v2():
    img = canvas(); d = ImageDraw.Draw(img)
    pair(d, DIM, ACCENT)
    bolt(d, 256, 256, 45, 1.12)
    return rounded_tile(img)

def v3():
    img = canvas(); d = ImageDraw.Draw(img)
    pair(d, DIM, ACCENT, inset=8)
    bolt(d, 256, 256, 45, 1.05)
    return rounded_tile(img)

variants = [("D1", v1), ("D2-thick", v2), ("D3-air", v3)]
tiles = []
for name, fn in variants:
    t = fn()
    t.save(f"C:/ai/holywar/icon/diag2_{name}.png")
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
sheet.save("C:/ai/holywar/icon/sheet9.png")
print("ok")
