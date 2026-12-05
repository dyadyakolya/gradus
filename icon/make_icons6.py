from PIL import Image, ImageDraw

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

def two_bubbles(bolt=True, bolt_w=1.0):
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 186, 196, 326], radius=46, fill=DIM)
    d.polygon([(72, 316), (72, 402), (136, 320)], fill=DIM)
    d.rounded_rectangle([316, 186, 472, 326], radius=46, fill=ACCENT)
    d.polygon([(440, 316), (440, 402), (376, 320)], fill=ACCENT)
    if bolt:
        pts = [(276, 140), (218, 248), (254, 248), (228, 372), (300, 244), (262, 244), (296, 140)]
        cx, cy = 258, 256
        pts = [(cx + (x - cx) * bolt_w, cy + (y - cy) * bolt_w) for x, y in pts]
        d.polygon(pts, fill=ACCENT)
    return rounded_tile(img)

a = two_bubbles(True, 1.0)
b = two_bubbles(True, 0.9)
c = two_bubbles(False)

GAP = 26
big = 330
sheet = Image.new("RGBA", (big * 3 + GAP * 4, big + 250), (242, 242, 240, 255))
d = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate([("B1", a), ("B2", b), ("B-nobolt", c)]):
    x = GAP + i * (big + GAP)
    sheet.alpha_composite(t.resize((big, big), Image.LANCZOS), (x, GAP))
    d.text((x + 8, GAP + 4), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, big + GAP * 2))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet6.png")
a.save("C:/ai/holywar/icon/final_b.png")
print("ok")
