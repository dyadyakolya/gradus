import re

SRC = "C:/ai/holywar/logo-3d.svg"
DST = "C:/ai/holywar/logo-app.svg"

src = open(SRC, encoding="utf-8").read()

# палитра приложения -> производные оттенки для объёма
MAP = {
    # белый пузырь: тень и верх
    "#D4D4D4": "#C9C9C6",
    "#8C8C8C": "#9A9A9E",
    "#FFFFFF": "#F2F2F0",
    "#EAEAEA": "#DEDEDC",
    # оранжевый пузырь: тень и верх
    "#D65800": "#C07F1F",
    "#993200": "#8F5C10",
    "#FFAB2E": "#F0B763",
    "#FF8008": "#E8A33D",
    "#E65100": "#C07F1F",
    # молния
    "#FFAE00": "#F6D08F",
    "#FF6D00": "#E8A33D",
    "#D50000": "#B87418",
    "#FFFDE7": "#FFF8E7",
    "#FFF176": "#F6D08F",
    "#FFB300": "#E8A33D",
    # искры
    "#FFD54F": "#F6D08F",
    "#FF6F00": "#C07F1F",
    # фон и точки
    "#121212": "#0B0B0C",
    "#141414": "#0B0B0C",
}

out = src
for old, new in MAP.items():
    out = out.replace(old, new)

open(DST, "w", encoding="utf-8").write(out)
left = re.findall(r'#[0-9A-Fa-f]{6}', out)
print("осталось цветов:", sorted(set(left)))
