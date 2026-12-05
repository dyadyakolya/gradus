import re
from PIL import Image, ImageDraw

SVG = "C:/ai/holywar/logo.svg"
OUT = "C:/ai/holywar/icon/user-logo-512.png"
S = 512
K = S / 270.93333   # viewBox -> pixels
TX = 1.4721284      # translate группы

def parse_path(d):
    """M/L только прямые: возвращаем список точек."""
    nums = re.findall(r"-?\d+\.?\d*", d)
    pts = [(float(nums[i]), float(nums[i + 1])) for i in range(0, len(nums), 2)]
    return [(TX + x, y) for x, y in pts]

def to_px(pts):
    return [(x * K, y * K) for x, y in pts]

# пути из файла
ORANGE = "M 259.09294,11.776952 113.35316,119.24163 132.12268,139.11524 17.297399,255.04461 157.1487,142.42751 139.11524,123.65799"
WHITE = "m 16.193308,19.137546 6.992565,67.717472 17.665428,1.47212 67.717469,49.684012 -41.587357,-48.947953 52.996277,-4.416356 20.9777,-58.1487"
GREY = "m 252.96973,243.36512 -6.99256,-67.71747 -17.66543,-1.47212 -67.71747,-49.68402 41.58736,48.94796 -52.99628,4.41635 -20.9777,58.1487"

# вторая и третья — относительные (m). Переведём в абсолютные.
def absolutize(d):
    nums = re.findall(r"-?\d+\.?\d*", d)
    pts = [(float(nums[i]), float(nums[i + 1])) for i in range(0, len(nums), 2)]
    out = [pts[0]]
    x, y = pts[0]
    for dx, dy in pts[1:]:
        x += dx
        y += dy
        out.append((x, y))
    return [(TX + px, py) for px, py in out]

img = Image.new("RGBA", (S, S), (0, 0, 0, 255))
dr = ImageDraw.Draw(img)
dr.polygon(to_px(parse_path(ORANGE)), fill=(232, 163, 61, 255))
dr.polygon(to_px(absolutize(WHITE)), fill=(255, 255, 255, 255))
dr.polygon(to_px(absolutize(GREY)), fill=(77, 77, 77, 255))
img.save(OUT)

# сравнение с моей симметричной версией
mine = Image.open("C:/ai/holywar/icon/symA.png")
sheet = Image.new("RGBA", (300 * 3 + 24 * 4, 300 + 230), (242, 242, 240, 255))
sd = ImageDraw.Draw(sheet)
items = [("ваш SVG", img), ("мой перекрас", mine)]
for i, (name, t) in enumerate(items):
    x = 24 + i * (300 + 24)
    sheet.alpha_composite(t.convert("RGBA").resize((300, 300), Image.LANCZOS), (x, 24))
    sd.text((x + 8, 28), name, fill=(110, 110, 115))
    sx = x
    for sz in [96, 72, 56, 48]:
        sheet.alpha_composite(t.convert("RGBA").resize((sz, sz), Image.LANCZOS), (sx, 330))
        sx += sz + 6
sheet.save("C:/ai/holywar/icon/sheet14.png")
print("ok")
