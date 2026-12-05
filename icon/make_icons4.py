from PIL import Image, ImageDraw

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
S = 512

def canvas():
    return Image.new("RGBA", (S, S), BG + (255,)), None

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def bubble(d, fill, x0=96, y0=128, x1=416, y1=352, r=72):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    d.polygon([(x0 + 62, y1 - 12), (x0 + 62, y1 + 92), (x0 + 158, y1 - 8)], fill=fill)

def bolt_poly(scale=1.0, dx=0, dy=0):
    base = [(292, 128), (200, 276), (252, 276), (214, 372), (330, 216), (276, 216), (318, 128)]
    cx, cy = 256, 250
    return [(cx + (x - cx) * scale + dx, cy + (y - cy) * scale + dy) for x, y in base]

def make(bubble_color, bolt_color, scale, dy):
    img = Image.new("RGBA", (S, S), BG + (255,))
    d = ImageDraw.Draw(img)
    bubble(d, bubble_color)
    d.polygon(bolt_poly(scale, 0, dy), fill=bolt_color)
    return rounded_tile(img)

variants = [
    ("C1-margin", make(ACCENT, BG, 0.82, 14)),
    ("C3-crack", make(ACCENT, BG, 1.06, 0)),
    ("C4-gray", make(DIM, ACCENT, 0.86, 10)),
]

tiles = []
for name, t in variants:
    t.save(f"C:/ai/holywar/icon/f2_{name}.png")
    tiles.append((name, t))

# лист: большие + колонка мелких размеров
GAP = 26
big = 420
small_sizes = [144, 96, 72, 56, 48]
sheet_w = big * len(tiles) + GAP * (len(tiles) + 1)
sheet_h = big + GAP * 2 + 170
sheet = Image.new("RGBA", (sheet_w, sheet_h), (242, 242, 240, 255))
d = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate(tiles):
    x = GAP + i * (big + GAP)
    sheet.alpha_composite(t.resize((big, big), Image.LANCZOS), (x, GAP))
    d.text((x + 10, GAP + 6), name, fill=(120, 120, 125))
    sx = x
    for sz in small_sizes:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, big + GAP * 2 + 10))
        sx += sz + 8
sheet.save("C:/ai/holywar/icon/sheet4.png")
print("ok", sheet.size)
