from PIL import Image, ImageDraw, ImageChops

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
S = 512

def canvas():
    return Image.new("RGBA", (S, S), BG + (255,))

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def bubble(d, fill, x0=88, y0=120, x1=424, y1=356, r=74):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    d.polygon([(x0 + 64, y1 - 12), (x0 + 64, y1 + 96), (x0 + 164, y1 - 8)], fill=fill)

def zA_dots():
    """Пузырь со шкалой внутри."""
    img = canvas()
    d = ImageDraw.Draw(img)
    bubble(d, ACCENT)
    ys = 246
    xs = [176, 232, 288, 344]
    rs = [14, 14, 14, 14]
    for x, r in zip(xs, rs):
        d.ellipse([x - r, ys - 10 - r, x + r, ys - 10 + r], fill=BG)
    # крайняя точка оторвалась выше
    d.ellipse([392, 150, 452, 210], fill=BG)
    return rounded_tile(img)

def zB_two_bolt():
    """Два пузыря, между ними разряд."""
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([36, 168, 214, 332], radius=54, fill=DIM)
    d.polygon([(72, 322), (72, 412), (140, 326)], fill=DIM)
    d.rounded_rectangle([298, 168, 476, 332], radius=54, fill=ACCENT)
    d.polygon([(440, 322), (440, 412), (372, 326)], fill=ACCENT)
    # разряд в зазоре
    bolt = [(280, 150), (222, 250), (258, 250), (232, 344), (300, 236), (264, 236), (296, 150)]
    d.polygon(bolt, fill=ACCENT)
    return rounded_tile(img)

def zC_crack():
    """Пузырь, треснувший молнией."""
    img = canvas()
    d = ImageDraw.Draw(img)
    bubble(d, ACCENT)
    crack = [(330, 110), (250, 210), (300, 250), (222, 330), (268, 372)]
    d.line(crack, fill=BG, width=26, joint="curve")
    return rounded_tile(img)

variants = [("A-dots", zA_dots), ("B-two", zB_two_bolt), ("C-crack", zC_crack)]
tiles = []
for name, fn in variants:
    t = fn()
    t.save(f"C:/ai/holywar/icon/safe_{name}.png")
    tiles.append((name, t))

GAP = 26
big = 340
small_sizes = [96, 72, 56, 48]
sheet = Image.new("RGBA", (big * 3 + GAP * 4, big + 260), (242, 242, 240, 255))
d = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate(tiles):
    x = GAP + i * (big + GAP)
    sheet.alpha_composite(t.resize((big, big), Image.LANCZOS), (x, GAP))
    d.text((x + 8, GAP + 4), name, fill=(110, 110, 115))
    sx = x
    for sz in small_sizes:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, big + GAP * 2))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet5.png")
print("ok")
