import re, math

SRC = "C:/ai/holywar/logo.svg"
FINAL = "C:/ai/holywar/logo-final.svg"
MARK = "C:/ai/holywar/logo-mark.svg"
W = 270.93333
CX = CY = W / 2
MARGIN = 0.04          # 4% с каждой стороны
BG = "#0b0b0c"

src = open(SRC, encoding="utf-8").read()

def blocks():
    out = []
    for m in re.finditer(r'<path[\s\S]*?/>', src):
        blk = m.group(0)
        fill = re.search(r'fill:(#[0-9a-fA-F]{6})', blk).group(1)
        d = re.search(r'd="([^"]+)"', blk).group(1)
        out.append((fill.lower(), d, blk))
    return out

def to_abs(d):
    parts = re.findall(r'([Mm])|(-?\d+\.?\d*)', d)
    mode = 'M'
    nums = []
    for cmd, num in parts:
        if cmd:
            mode = cmd
        else:
            nums.append(float(num))
    pts = []
    x = y = 0.0
    for j in range(0, len(nums), 2):
        dx, dy = nums[j], nums[j + 1]
        if j == 0:
            x, y = dx, dy
        elif mode == 'm':
            x, y = x + dx, y + dy
        else:
            x, y = dx, dy
        pts.append((x, y))
    return pts

def rot(p):
    return (W - p[0], W - p[1])

shapes = {}
for fill, d, blk in blocks():
    shapes[fill] = to_abs(d)

white = shapes["#ffffff"]
grey_src = shapes["#999999"]
bolt_src = shapes["#e8a33d"]

# насколько серый не совпадает с зеркалом белого
diffs = [math.dist(rot(p), q) for p, q in zip(white, grey_src)]
print(f"серый: средний сдвиг от зеркала {sum(diffs)/len(diffs):.2f} мм")

# симметризуем молнию: первую половину оставляем как есть, вторую — точное зеркало
n = len(bolt_src)
half = n // 2
bolt = list(bolt_src[:half]) + [rot(p) for p in bolt_src[:half]]
err = max(math.dist(rot(bolt[i]), bolt[(i + half) % n]) for i in range(n))

grey = [rot(p) for p in white]

# общий габарит и центрирование с равными полями
allp = white + grey + bolt
minx = min(p[0] for p in allp); maxx = max(p[0] for p in allp)
miny = min(p[1] for p in allp); maxy = max(p[1] for p in allp)
bw, bh = maxx - minx, maxy - miny
target = W * (1 - 2 * MARGIN)
sx, sy = target / bw, target / bh
bx, by = (minx + maxx) / 2, (miny + maxy) / 2

print(f"габарит до: {bw:.1f} x {bh:.1f} мм, растяжение по осям: {sx:.4f} / {sy:.4f}, молния симметрична: отклонение {err:.2f}")

def place(pts):
    return [((p[0] - bx) * sx + CX, (p[1] - by) * sy + CY) for p in pts]

def fmt(pts):
    return "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in pts)

def svg(with_bg):
    head = (f'<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
            f'<svg width="1024" height="1024" viewBox="0 0 {W} {W}" version="1.1"\n'
            f'   xmlns="http://www.w3.org/2000/svg">\n')
    body = ""
    if with_bg:
        body += f'  <rect style="fill:{BG};stroke:none" width="{W}" height="{W}" x="0" y="0" />\n'
    body += f'  <path style="fill:#e8a33d;stroke:none" d="{fmt(place(bolt))}" />\n'
    body += f'  <path style="fill:#999999;stroke:none" d="{fmt(place(grey))}" />\n'
    body += f'  <path style="fill:#ffffff;stroke:none" d="{fmt(place(white))}" />\n'
    return head + body + "</svg>\n"

open(FINAL, "w", encoding="utf-8").write(svg(True))
open(MARK, "w", encoding="utf-8").write(svg(False))

# проверка полей в координатах
allt = place(white) + place(grey) + place(bolt)
mx = min(p[0] for p in allt); Mx = max(p[0] for p in allt)
my = min(p[1] for p in allt); My = max(p[1] for p in allt)
print(f"поля, мм: слева {mx:.2f}, справа {W-Mx:.2f}, сверху {my:.2f}, снизу {W-My:.2f}")
