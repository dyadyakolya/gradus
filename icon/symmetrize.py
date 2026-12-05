import re, math

SRC = "C:/ai/holywar/logo.svg"
DST = "C:/ai/holywar/logo-sym.svg"
W = 270.93333
CX = CY = W / 2

src = open(SRC, encoding="utf-8").read()

def get_d(path_id):
    m = re.search(r'id="' + path_id + r'"[^>]*', src, re.S)
    # d идёт до id, поэтому ищем блок path целиком
    m2 = re.search(r'<path[^>]*id="' + path_id + r'"[^>]*/>', src, re.S)
    if not m2:
        return None
    blk = m2.group(0)
    dm = re.search(r'd="([^"]+)"', blk)
    return dm.group(1), blk

def to_abs(d):
    """Поддержка m/M с относительными шагами."""
    tokens = re.findall(r'([Mm])|(-?\d+\.?\d*)', d)
    pts = []
    x = y = 0.0
    mode = 'M'
    i = 0
    flat = []
    for cmd, num in tokens:
        if cmd:
            mode = cmd
            continue
        flat.append(float(num))
    for j in range(0, len(flat), 2):
        dx, dy = flat[j], flat[j + 1]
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

def fmt(pts):
    return "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in pts)

d_white, _ = get_d("path3")
white = to_abs(d_white)

d_grey, _ = get_d("path3-8")
grey_old = to_abs(d_grey)

d_bolt, _ = get_d("path2")
bolt_old = to_abs(d_bolt)

# насколько белый и серый уже симметричны
shifts = [( (W - p[0]) - q[0], (W - p[1]) - q[1] ) for p, q in zip(white, grey_old)]
avg = (sum(s[0] for s in shifts) / len(shifts), sum(s[1] for s in shifts) / len(shifts))
print("сдвиг серого относительно зеркала белого:", [round(v, 2) for v in avg])

# симметризуем молнию: точка i = среднее между собой и зеркалом парной точки
n = len(bolt_old)
bolt_sym = []
for i in range(n):
    p = bolt_old[i]
    q = rot(bolt_old[(i + n // 2) % n])
    bolt_sym.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))

grey_sym = [rot(p) for p in white]

new = src
new = new.replace(f'd="{d_white}"', f'd="{fmt(white)}"')
new = new.replace(f'd="{d_grey}"', f'd="{fmt(grey_sym)}"')
new = new.replace(f'd="{d_bolt}"', f'd="{fmt(bolt_sym)}"')
open(DST, "w", encoding="utf-8").write(new)
print("записан:", DST)

# проверка симметрии самой молнии
err = max(math.dist(rot(bolt_sym[i]), bolt_sym[(i + n // 2) % n]) for i in range(n))
print("макс. отклонение молнии от симметрии:", round(err, 3), "мм")
