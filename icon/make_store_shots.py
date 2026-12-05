from PIL import Image, ImageDraw
import os

RAW = r"C:\ai\holywar\store\raw"
PLAY = r"C:\ai\holywar\store\play"
RU = r"C:\ai\holywar\store\rustore"
BG = (11, 11, 12)

os.makedirs(PLAY, exist_ok=True)
os.makedirs(RU, exist_ok=True)

NAMES = [
    ("00-home", "01-главный экран"),
    ("02-warm", "02-разогрев"),
    ("03-hot", "03-холивар"),
    ("04-personal", "04-личное"),
    ("05-last", "05-на-посошок"),
    ("07-themes", "06-темы"),
]

def clean(im):
    """Убираем статус-бар и полосу жестов, остальное сохраняем."""
    w, h = im.size
    return im.crop((0, 120, w, h - 60))

def to_ratio(im, height):
    """Масштабируем по высоте и добиваем бока фоном до 1080."""
    k = height / im.height
    w = int(im.width * k)
    small = im.resize((w, height), Image.LANCZOS)
    canvas = Image.new("RGB", (1080, height), BG)
    canvas.paste(small, ((1080 - w) // 2, 0))
    return canvas

for src, name in NAMES:
    im = Image.open(os.path.join(RAW, src + ".png")).convert("RGB")
    p = to_ratio(clean(im), 2160)
    p.save(os.path.join(PLAY, name + ".png"))
    r = to_ratio(clean(im), 1920)
    r.save(os.path.join(RU, name + ".png"))
    print(name, p.size, r.size)

sheet = Image.new("RGB", (6 * 220 + 7 * 12, 470), (242, 242, 240))
x = 12
for src, name in NAMES:
    t = Image.open(os.path.join(PLAY, name + ".png")).resize((220, 440), Image.LANCZOS)
    sheet.paste(t, (x, 12))
    x += 232
sheet.save(r"C:\ai\holywar\store\contact-sheet.png")
print("ok")
