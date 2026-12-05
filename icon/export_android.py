from PIL import Image, ImageDraw

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
RES = "C:/ai/holywar/android/app/src/main/res"
S = 1024

BOLT = [(292, 128), (200, 276), (252, 276), (214, 372), (330, 216), (276, 216), (318, 128)]

def bubble(d, fill, x0=96, y0=128, x1=416, y1=352, r=72):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill)
    d.polygon([(x0 + 62, y1 - 12), (x0 + 62, y1 + 92), (x0 + 158, y1 - 8)], fill=fill)

def scaled(points, k):
    return [(p[0] * k, p[1] * k) for p in points]

def render_mark(size, mark_frac, transparent_bg=True, mono=False):
    """Знак в квадрате size: пузырь с молнией, вписанный в mark_frac от стороны."""
    k = size / 512.0 * mark_frac
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0) if transparent_bg else BG + (255,))
    d = ImageDraw.Draw(img)
    # смещение, чтобы центрировать знак (габарит: x 96..416, y 128..444)
    w = (416 - 96) * k
    h = (444 - 128) * k
    ox = (size - w) / 2 - 96 * k
    oy = (size - h) / 2 - 128 * k

    shift = lambda pts: [(ox + x * k, oy + y * k) for x, y in pts]

    bubble_fill = (255, 255, 255, 255) if mono else ACCENT + (255,)
    hole = (0, 0, 0, 0) if mono else BG + (255,)

    # пузырь
    rr = int(72 * k)
    x0, y0 = ox + 96 * k, oy + 128 * k
    x1, y1 = ox + 416 * k, oy + 352 * k
    d.rounded_rectangle([x0, y0, x1, y1], radius=rr, fill=bubble_fill)
    d.polygon(shift([(158, 340), (158, 444), (254, 344)]), fill=bubble_fill)
    # молния
    d.polygon(shift(BOLT), fill=hole)
    return img

def circle_mask(size, radius_ratio=0.5):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    return m

def save(img, path):
    img.save(path)

# --- legacy + adaptive layers ---
legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
fg = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

for dpi, size in legacy.items():
    full = render_mark(size, 0.78, transparent_bg=False)
    save(full, f"{RES}/mipmap-{dpi}/ic_launcher.png")
    rnd = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rnd.paste(full, (0, 0), circle_mask(size))
    save(rnd, f"{RES}/mipmap-{dpi}/ic_launcher_round.png")

for dpi, size in fg.items():
    f = render_mark(size, 0.62, transparent_bg=True)
    save(f, f"{RES}/mipmap-{dpi}/ic_launcher_foreground.png")
    mon = render_mark(size, 0.62, transparent_bg=True, mono=True)
    save(mon, f"{RES}/mipmap-{dpi}/ic_launcher_monochrome.png")

# --- витрина ---
store = render_mark(512, 0.80, transparent_bg=False)
save(store, "C:/ai/holywar/icon/store-512.png")

prev = Image.new("RGBA", (1200, 560), (242, 242, 240, 255))
d = ImageDraw.Draw(prev)
prev.alpha_composite(store.resize((360, 360), Image.LANCZOS), (30, 40))
adaptive = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
adaptive.alpha_composite(Image.new("RGBA", (432, 432), BG + (255,)))
adaptive.alpha_composite(render_mark(432, 0.62, transparent_bg=True))
prev.alpha_composite(adaptive.resize((360, 360), Image.LANCZOS), (420, 40))
mono = Image.new("RGBA", (360, 360), (40, 90, 150, 255))
mono.alpha_composite(render_mark(360, 0.62, transparent_bg=True, mono=True))
prev.alpha_composite(mono, (810, 40))
d.text((30, 420), "store 512", fill=(80, 80, 85))
d.text((420, 420), "adaptive", fill=(80, 80, 85))
d.text((810, 420), "themed (mono)", fill=(80, 80, 85))
prev.save("C:/ai/holywar/icon/preview.png")
print("ok")
