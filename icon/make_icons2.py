from PIL import Image, ImageDraw, ImageChops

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

def bolt(d, ox=0, oy=0, s=1.0, color=ACCENT):
    pts = [(300, 120), (196, 300), (256, 300), (206, 424), (352, 232), (288, 232), (336, 120)]
    d.polygon([(ox + x * s, oy + y * s) for x, y in pts], fill=color)

def bubble_mask():
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([96, 128, 416, 352], radius=72, fill=255)
    d.polygon([(150, 340), (150, 444), (252, 344)], fill=255)
    return m

def vA_two_bubbles():
    """Два пузыря друг напротив друга."""
    img, d = canvas()
    d.rounded_rectangle([48, 168, 232, 320], radius=52, fill=DIM)
    d.polygon([(86, 310), (86, 392), (152, 312)], fill=DIM)
    d.rounded_rectangle([280, 168, 464, 320], radius=52, fill=ACCENT)
    d.polygon([(426, 310), (426, 392), (360, 312)], fill=ACCENT)
    return rounded_tile(img)

def vB_split_bubble():
    """Пузырь, расколотый зигзагом на две половины."""
    base = bubble_mask()
    cut = Image.new("L", (S, S), 0)
    cd = ImageDraw.Draw(cut)
    zig = [(256, 90), (212, 190), (292, 250), (206, 330), (256, 430)]
    cd.line(zig, fill=255, width=42, joint="curve")
    left = ImageChops.subtract(base, cut)
    right = ImageChops.subtract(base, cut)

    # сдвигаем половины
    left = ImageChops.offset(left, -12, 0)
    right = ImageChops.offset(right, 12, 0)
    # каждая половина — только своя сторона зигзага
    half_l = Image.new("L", (S, S), 0)
    half_r = Image.new("L", (S, S), 0)
    dl = ImageDraw.Draw(half_l)
    dr = ImageDraw.Draw(half_r)
    dl.polygon([(0, 0), (256, 0), (256, 512), (0, 512)], fill=255)
    dr.polygon([(256, 0), (512, 0), (512, 512), (256, 512)], fill=255)
    left = ImageChops.multiply(left, half_l)
    # правая половина: сдвинутый cut даёт рваный край
    right = ImageChops.multiply(right, half_r)
    right = ImageChops.offset(right, 0, 0)

    img = Image.new("RGBA", (S, S), BG + (255,))
    layer = Image.new("RGBA", (S, S), DIM + (255,))
    img.paste(layer, (0, 0), left)
    layer2 = Image.new("RGBA", (S, S), ACCENT + (255,))
    img.paste(layer2, (0, 0), right)
    return rounded_tile(img)

def vC_bolt_inside():
    """Пузырь с молнией внутри."""
    img, d = canvas()
    d.rounded_rectangle([92, 110, 420, 340], radius=72, fill=ACCENT)
    d.polygon([(146, 328), (146, 436), (250, 332)], fill=ACCENT)
    bolt(d, ox=-6, oy=-6, s=0.92, color=BG)
    return rounded_tile(img)

def vD_bubbles_bolt():
    """Два пузыря, между ними молния."""
    img, d = canvas()
    d.rounded_rectangle([44, 148, 214, 316], radius=52, fill=DIM)
    d.polygon([(78, 306), (78, 392), (146, 308)], fill=DIM)
    d.rounded_rectangle([298, 148, 468, 316], radius=52, fill=DIM)
    d.polygon([(434, 306), (434, 392), (366, 308)], fill=DIM)
    bolt(d, ox=150, oy=120, s=0.62, color=ACCENT)
    return rounded_tile(img)

variants = [vA_two_bubbles, vB_split_bubble, vC_bolt_inside, vD_bubbles_bolt]
names = ["A-two-bubbles", "B-split", "C-bolt", "D-bubbles-bolt"]
tiles = []
for i, fn in enumerate(variants):
    t = fn()
    t.save(f"C:/ai/holywar/icon/idea_{names[i]}.png")
    tiles.append(t)

GAP = 28
cols, rows = 2, 2
sheet = Image.new("RGBA", (S * cols + GAP * (cols + 1), S * rows + GAP * (rows + 1)), (242, 242, 240, 255))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(tiles):
    r, c = divmod(i, cols)
    x = GAP + c * (S + GAP)
    y = GAP + r * (S + GAP)
    sheet.alpha_composite(t, (x, y))
    d.text((x + 18, y + 14), names[i], fill=(150, 150, 155))
sheet.save("C:/ai/holywar/icon/sheet2.png")
print("ok")
