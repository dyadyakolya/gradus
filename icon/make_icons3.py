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

BOLT = [(292, 128), (200, 276), (252, 276), (214, 372), (330, 216), (276, 216), (318, 128)]

def bubble(d, fill, x0=96, y0=128, x1=416, y1=352, r=72, tail=True):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    if tail:
        d.polygon([(x0 + 62, y1 - 12), (x0 + 62, y1 + 92), (x0 + 158, y1 - 8)], fill=fill)

def vC1():
    """Молния вырезана из пузыря."""
    img, d = canvas()
    bubble(d, ACCENT)
    d.polygon(BOLT, fill=BG)
    return rounded_tile(img)

def vC2():
    """Серый пузырь, оранжевая молния."""
    img, d = canvas()
    bubble(d, DIM)
    d.polygon(BOLT, fill=ACCENT)
    return rounded_tile(img)

def vA2():
    """Два пузыря, наклонённых друг к другу."""
    img, d = canvas()
    left = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dl = ImageDraw.Draw(left)
    dl.rounded_rectangle([22, 150, 214, 330], radius=54, fill=DIM)
    dl.polygon([(58, 320), (58, 418), (128, 324)], fill=DIM)
    left = left.rotate(-8, resample=Image.BICUBIC, center=(256, 256))
    img.alpha_composite(left)

    right = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(right)
    dr.rounded_rectangle([298, 150, 490, 330], radius=54, fill=ACCENT)
    dr.polygon([(454, 320), (454, 418), (384, 324)], fill=ACCENT)
    right = right.rotate(8, resample=Image.BICUBIC, center=(256, 256))
    img.alpha_composite(right)
    return rounded_tile(img)

def vB2():
    """Пузырь, аккуратно расколотый зигзагом."""
    zig = [(256, -20), (206, 168), (296, 250), (206, 334), (256, 532)]
    left_poly = [(0, -20)] + zig + [(0, 532)]
    right_poly = [(512, -20)] + zig[::-1] + [(512, 532)]

    m = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(m)
    bubble(md, 255)

    ml = Image.new("L", (S, S), 0)
    ImageDraw.Draw(ml).polygon(left_poly, fill=255)
    mr = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mr).polygon(right_poly, fill=255)

    left = ImageChops.multiply(m, ml)
    right = ImageChops.multiply(m, mr)
    left = ImageChops.offset(left, -14, 0)
    right = ImageChops.offset(right, 14, 0)

    img = Image.new("RGBA", (S, S), BG + (255,))
    img.paste(Image.new("RGBA", (S, S), DIM + (255,)), (0, 0), left)
    img.paste(Image.new("RGBA", (S, S), ACCENT + (255,)), (0, 0), right)
    return rounded_tile(img)

variants = [("C1-cut", vC1), ("C2-accent", vC2), ("A2-tilt", vA2), ("B2-split", vB2)]
tiles = []
for name, fn in variants:
    t = fn()
    t.save(f"C:/ai/holywar/icon/fin_{name}.png")
    tiles.append(t)

GAP = 28
sheet = Image.new("RGBA", (S * 2 + GAP * 3, S * 2 + GAP * 3), (242, 242, 240, 255))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(tiles):
    r, c = divmod(i, 2)
    x = GAP + c * (S + GAP)
    y = GAP + r * (S + GAP)
    sheet.alpha_composite(t, (x, y))
    d.text((x + 18, y + 14), variants[i][0], fill=(150, 150, 155))
sheet.save("C:/ai/holywar/icon/sheet3.png")

# превью размера иконки в списке приложений
tiny = sheet.resize((276, 276), Image.LANCZOS)
tiny.save("C:/ai/holywar/icon/sheet3_small.png")
print("ok")
