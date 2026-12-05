from PIL import Image, ImageDraw

SRC = (r"C:\Users\petro\.dsh\attachments\v1\objects\1d"
       r"\1d27089b7b6000196e43455e8525e6d9baae0a65109b75f7ada74101a256580e")
im = Image.open(SRC).convert("RGBA")
print("исходник:", im.size)

# текущая иконка для сравнения
cur = Image.open(r"C:\ai\holywar\icon\store-512.png").convert("RGBA")

def scaled(icon, size):
    return icon.resize((size, size), Image.LANCZOS)

sizes = [192, 144, 96, 72, 48]
sheet = Image.new("RGB", (1100, 420), (242, 242, 240))
d = ImageDraw.Draw(sheet)

x = 20
for s in sizes:
    sheet.paste(scaled(im, s), (x, 30), scaled(im, s))
    d.text((x, 240), f"{s}px", fill=(90, 90, 95))
    x += s + 24

x2 = 620
for s in sizes:
    sheet.paste(scaled(cur, s), (x2, 30), scaled(cur, s))
    d.text((x2, 240), f"{s}px", fill=(90, 90, 95))
    x2 += s + 24
d.text((20, 6), "референс-растр", fill=(60, 60, 65))
d.text((620, 6), "текущая иконка", fill=(60, 60, 65))
sheet.save(r"C:\ai\holywar\icon\compare-ref.png")

im.resize((512, 512), Image.LANCZOS).save(r"C:\ai\holywar\icon\ref-512.png")
print("ok")
