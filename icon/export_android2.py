from PIL import Image, ImageDraw
import math

BG = (11, 11, 12)
ACCENT = (232, 163, 61)
DIM = (140, 140, 147)
RES = "C:/ai/holywar/android/app/src/main/res"

BOLT6 = [(8, -118), (-62, -12), (-16, -12), (-34, 118), (62, 2), (16, 2)]
ANGLE = 45
BOLT_SCALE = 1.12

def rot(pts, cx, cy, angle, k=1.0):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in pts:
        x2, y2 = x * k, y * k
        out.append((cx + x2 * ca - y2 * sa, cy + x2 * sa + y2 * ca))
    return out

def draw_mark(d, size, frac, mono=False):
    """Рисует знак по центру, занимая frac от стороны."""
    k = size / 512.0 * frac
    cx = cy = size / 2.0
    ox = cx - 256 * k
    oy = cy - 256 * k
    P = lambda pts: [(ox + x * k, oy + y * k) for x, y in pts]
    fill_l = (255, 255, 255, 255) if mono else DIM + (255,)
    fill_r = (255, 255, 255, 255) if mono else ACCENT + (255,)

    d.rounded_rectangle(P([(42, 70), (222, 196)])[0] + P([(42, 70), (222, 196)])[1],
                        radius=44 * k, fill=fill_l)
    d.polygon(P([(172, 186), (214, 244), (128, 192)]), fill=fill_l)

    d.rounded_rectangle(P([(290, 316), (470, 442)])[0] + P([(290, 316), (470, 442)])[1],
                        radius=44 * k, fill=fill_r)
    d.polygon(P([(340, 326), (298, 268), (384, 320)]), fill=fill_r)

    bolt = rot(BOLT6, 256, 256, ANGLE, BOLT_SCALE)
    d.polygon(P(bolt), fill=fill_r)

def render(size, frac, bg=True, mono=False):
    img = Image.new("RGBA", (size, size), BG + (255,) if bg else (0, 0, 0, 0))
    draw_mark(ImageDraw.Draw(img), size, frac, mono)
    return img

def circle_mask(size):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    return m

legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
fg = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

for dpi, size in legacy.items():
    full = render(size, 0.84, bg=True)
    full.save(f"{RES}/mipmap-{dpi}/ic_launcher.png")
    rnd = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rnd.paste(full, (0, 0), circle_mask(size))
    rnd.save(f"{RES}/mipmap-{dpi}/ic_launcher_round.png")

for dpi, size in fg.items():
    render(size, 0.60, bg=False).save(f"{RES}/mipmap-{dpi}/ic_launcher_foreground.png")
    render(size, 0.60, bg=False, mono=True).save(f"{RES}/mipmap-{dpi}/ic_launcher_monochrome.png")

# витрина
store = render(512, 0.86, bg=True)
store.save("C:/ai/holywar/icon/store-512.png")

prev = Image.new("RGBA", (1200, 560), (242, 242, 240, 255))
d = ImageDraw.Draw(prev)
prev.alpha_composite(store.resize((340, 340), Image.LANCZOS), (40, 60))
adaptive = Image.new("RGBA", (432, 432), BG + (255,))
adaptive.alpha_composite(render(432, 0.60, bg=False))
prev.alpha_composite(adaptive.resize((340, 340), Image.LANCZOS), (430, 60))
mono = Image.new("RGBA", (340, 340), (40, 90, 150, 255))
mono.alpha_composite(render(340, 0.60, bg=False, mono=True))
prev.alpha_composite(mono, (820, 60))
d.text((40, 430), "store 512", fill=(80, 80, 85))
d.text((430, 430), "adaptive", fill=(80, 80, 85))
d.text((820, 430), "themed (mono)", fill=(80, 80, 85))
prev.save("C:/ai/holywar/icon/preview.png")
print("ok")
