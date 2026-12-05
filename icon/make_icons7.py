from PIL import Image, ImageDraw, ImageFont
import os

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
S = 512

FONT_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arial.ttf",
]

def font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def canvas():
    return Image.new("RGBA", (S, S), BG + (255,))

def rounded_tile(img):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=112, fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out

def bubble(d, fill, x0=88, y0=118, x1=424, y1=352, r=74):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    d.polygon([(x0 + 64, y1 - 12), (x0 + 64, y1 + 96), (x0 + 164, y1 - 8)], fill=fill)

def make(text, size=150, dy=-6):
    img = canvas()
    d = ImageDraw.Draw(img)
    bubble(d, ACCENT)
    f = font(size)
    d.text((256, 238 + dy), text, font=f, fill=BG, anchor="mm")
    return rounded_tile(img)

variants = [
    ("#@!", make("#@!", 168)),
    ("#@!*", make("#@!*", 140)),
    ("@!", make("@!", 180)),
    ("dots", None),
]

# точки для сравнения
img = canvas()
d = ImageDraw.Draw(img)
bubble(d, ACCENT)
for x in [180, 236, 292, 348]:
    d.ellipse([x - 15, 223, x + 15, 253], fill=BG)
variants[3] = ("dots", rounded_tile(img))

GAP = 24
big = 300
sheet = Image.new("RGBA", (big * 4 + GAP * 5, big + 240), (242, 242, 240, 255))
dr = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate(variants):
    x = GAP + i * (big + GAP)
    sheet.alpha_composite(t.resize((big, big), Image.LANCZOS), (x, GAP))
    dr.text((x + 8, GAP + 4), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.resize((sz, sz), Image.LANCZOS), (sx, big + GAP * 2))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet7.png")
print("ok")
