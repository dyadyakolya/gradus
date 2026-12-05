from PIL import Image, ImageDraw

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
S = 512

def canvas():
    img = Image.new("RGBA", (S, S), BG + (255,))
    return img, ImageDraw.Draw(img)

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def v1_break():
    img, d = canvas()
    y = S // 2
    d.rounded_rectangle([70, y - 11, 232, y + 11], radius=11, fill=DIM)
    d.rounded_rectangle([280, y - 11, 442, y + 11], radius=11, fill=DIM)
    for x, r in [(70, 30), (170, 24), (342, 24), (442, 30)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=ACCENT)
    return rounded_tile(img)

def v2_thermo():
    img, d = canvas()
    x = 236
    d.rounded_rectangle([x - 26, 96, x + 26, 330], radius=26, fill=DIM)
    d.rounded_rectangle([x - 26, 236, x + 26, 330], radius=26, fill=ACCENT)
    d.ellipse([x - 66, 296, x + 66, 428], fill=ACCENT)
    d.ellipse([x - 30, 332, x + 30, 392], fill=BG)
    for ty in [140, 176, 212, 248]:
        d.rounded_rectangle([x + 44, ty - 6, x + 82, ty + 6], radius=6, fill=DIM)
    d.ellipse([336, 96, 424, 184], outline=ACCENT, width=22)
    return rounded_tile(img)

def v3_dot():
    img, d = canvas()
    y = 330
    for i in range(11):
        x = 66 + i * 38
        h = 26 if i % 5 == 0 else 16
        d.rounded_rectangle([x - 5, y - h, x + 5, y + h], radius=5, fill=DIM)
    cx = 66 + 7 * 38
    d.ellipse([cx - 74, y - 74, cx + 74, y + 74], fill=ACCENT)
    d.ellipse([cx - 30, y - 30, cx + 30, y + 30], fill=BG)
    return rounded_tile(img)

def v4_degree():
    img, d = canvas()
    d.ellipse([96, 96, 300, 300], outline=ACCENT, width=34)
    d.rounded_rectangle([150, 330, 420, 372], radius=21, fill=DIM)
    return rounded_tile(img)

def v5_bubble():
    """Пузырь разговора с уровнем внутри."""
    img, d = canvas()
    d.rounded_rectangle([92, 96, 420, 344], radius=76, fill=ACCENT)
    d.polygon([(148, 330), (148, 436), (250, 336)], fill=ACCENT)
    d.rounded_rectangle([128, 132, 384, 308], radius=52, fill=BG)
    d.rounded_rectangle([128, 236, 384, 308], radius=36, fill=ACCENT)
    return rounded_tile(img)

def v6_break2():
    """Разлом: один стоит особняком."""
    img, d = canvas()
    y = 300
    d.rounded_rectangle([84, y - 11, 268, y + 11], radius=11, fill=DIM)
    d.rounded_rectangle([316, y - 11, 428, y + 11], radius=11, fill=DIM)
    for x, r in [(84, 34), (188, 24), (316, 24)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=ACCENT)
    d.ellipse([428 - 48, y - 48 - 74, 428 + 48, y + 48 - 74], fill=ACCENT)
    return rounded_tile(img)

variants = [v1_break, v2_thermo, v3_dot, v4_degree, v5_bubble, v6_break2]
tiles = []
for i, fn in enumerate(variants):
    t = fn()
    t.save(f"C:/ai/holywar/icon/var{i+1}.png")
    tiles.append(t)

GAP = 28
cols, rows = 2, 3
sheet = Image.new("RGBA", (S * cols + GAP * (cols + 1), S * rows + GAP * (rows + 1)), (242, 242, 240, 255))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(tiles):
    r, c = divmod(i, cols)
    x = GAP + c * (S + GAP)
    y = GAP + r * (S + GAP)
    sheet.alpha_composite(t, (x, y))
    d.text((x + 18, y + 14), str(i + 1), fill=(150, 150, 155))
sheet.save("C:/ai/holywar/icon/sheet.png")
print("ok", sheet.size)
