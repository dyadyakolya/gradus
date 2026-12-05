import re

SRC = "C:/ai/holywar/logo-sym.svg"
FINAL = "C:/ai/holywar/logo-final.svg"
MARK = "C:/ai/holywar/logo-mark.svg"

src = open(SRC, encoding="utf-8").read()
W = 270.93333
CX = CY = W / 2
SCALE = 0.92  # 4% отступа с каждой стороны

# вытаскиваем три path-элемента целиком
paths = re.findall(r'<path[\s\S]*?/>', src)
assert len(paths) == 3, f"ожидал 3 пути, нашёл {len(paths)}"

def clean(p):
    """Убираем атрибуты Inkscape, которым не объявлены пространства имён."""
    p = re.sub(r'\s+sodipodi:[a-zA-Z-]+="[^"]*"', '', p)
    p = re.sub(r'\s+inkscape:[a-zA-Z-]+="[^"]*"', '', p)
    return p

paths = [clean(p) for p in paths]

HEAD = f'''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<svg width="1024" height="1024" viewBox="0 0 {W} {W}" version="1.1"
   xmlns="http://www.w3.org/2000/svg">
'''
FOOT = '</svg>\n'
RECT = f'  <rect style="fill:#0b0b0c;stroke:none" width="{W}" height="{W}" x="0" y="0" />\n'
GROUP_OPEN = (f'  <g transform="translate({CX:.3f},{CY:.3f}) scale({SCALE}) '
              f'translate({-CX:.3f},{-CY:.3f})">\n')
GROUP_CLOSE = '  </g>\n'

body = "".join("    " + p + "\n" for p in paths)

# с фоном — для стора, mipmap и превью
open(FINAL, "w", encoding="utf-8").write(HEAD + RECT + GROUP_OPEN + body + GROUP_CLOSE + FOOT)
# без фона — для адаптивного слоя и монохрома
open(MARK, "w", encoding="utf-8").write(HEAD + GROUP_OPEN + body + GROUP_CLOSE + FOOT)
print("ok", FINAL, MARK)
