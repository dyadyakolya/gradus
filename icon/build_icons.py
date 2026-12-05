from PIL import Image, ImageDraw, ImageChops

RES = "C:/ai/holywar/android/app/src/main/res"
FINAL = Image.open("C:/ai/holywar/icon/final-1024.png").convert("RGB")
MARK = Image.open("C:/ai/holywar/icon/mark-1024.png").convert("RGBA")

# если фон не прозрачный — вырезаем по цвету
if MARK.getpixel((5, 5))[3] < 200:
    pass
else:
    # делаем прозрачным всё, что близко к чёрному
    px = MARK.load()
    w, h = MARK.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if r < 18 and g < 18 and b < 18:
                px[x, y] = (0, 0, 0, 0)

bbox = MARK.split()[3].getbbox()
content = MARK.crop(bbox)
print("контент:", content.size, "bbox:", bbox)

def place(canvas_size, frac, src):
    """Вписывает src в квадрат canvas_size так, чтобы контент занял frac."""
    target = int(canvas_size * frac)
    w, h = src.size
    k = target / max(w, h)
    small = src.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS)
    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    canvas.paste(small, ((canvas_size - small.width) // 2, (canvas_size - small.height) // 2), small)
    return canvas

def circle_mask(size):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255)
    return m

legacy = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
fg = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

for dpi, size in legacy.items():
    full = FINAL.resize((size, size), Image.LANCZOS).convert("RGBA")
    full.save(f"{RES}/mipmap-{dpi}/ic_launcher.png")
    rnd = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rnd.paste(full, (0, 0), circle_mask(size))
    rnd.save(f"{RES}/mipmap-{dpi}/ic_launcher_round.png")

for dpi, size in fg.items():
    place(size, 0.60, content).save(f"{RES}/mipmap-{dpi}/ic_launcher_foreground.png")
    mono_src = Image.new("RGBA", content.size, (255, 255, 255, 255))
    mono_src.putalpha(content.split()[3])
    place(size, 0.60, mono_src).save(f"{RES}/mipmap-{dpi}/ic_launcher_monochrome.png")

# витрина 512 и превью
FINAL.resize((512, 512), Image.LANCZOS).save("C:/ai/holywar/icon/store-512.png")

prev = Image.new("RGBA", (1180, 560), (242, 242, 240, 255))
d = ImageDraw.Draw(prev)
prev.alpha_composite(FINAL.resize((340, 340), Image.LANCZOS).convert("RGBA"), (30, 60))
adaptive = Image.new("RGBA", (432, 432), (11, 11, 12, 255))
adaptive.alpha_composite(place(432, 0.60, content))
prev.alpha_composite(adaptive.resize((340, 340), Image.LANCZOS), (410, 60))
mono = Image.new("RGBA", (340, 340), (40, 90, 150, 255))
mono.alpha_composite(place(340, 0.60, mono_src))
prev.alpha_composite(mono, (790, 60))
d.text((30, 430), "store 512", fill=(80, 80, 85))
d.text((410, 430), "adaptive", fill=(80, 80, 85))
d.text((790, 430), "themed (mono)", fill=(80, 80, 85))
prev.save("C:/ai/holywar/icon/preview.png")

# превью в размерах иконки
sheet = Image.new("RGBA", (4 * 120 + 5 * 10, 140), (242, 242, 240, 255))
x = 10
for dpi in ["mdpi", "hdpi", "xhdpi", "xxhdpi"]:
    im = Image.open(f"{RES}/mipmap-{dpi}/ic_launcher.png").convert("RGBA")
    sheet.alpha_composite(im, (x, 20))
    x += 120
sheet.save("C:/ai/holywar/icon/sizes.png")
print("ok")
