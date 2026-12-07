import json
from collections import Counter

d = json.load(open(r"C:\ai\holywar\android\app\src\main\assets\cards.json", encoding="utf-8"))
cards = d["cards"] if isinstance(d, dict) else d

print("всего карточек:", len(cards))
print()
print("температура × риск:")
tab = {}
for c in cards:
    tab.setdefault(c["temp"], Counter())[c["risk"]] += 1
for t in sorted(tab):
    print(f"  {t:2d}: " + ", ".join(f"{k}={v}" for k, v in sorted(tab[t].items())))

print()
for lo, name in [(0, "Разогрев (<=2)"), (3, "Холивар (3-6)"), (6, "Личное (>=6)"), (8, "На посошок (>=8)")]:
    if name.startswith("Холивар"):
        sel = [c for c in cards if c["type"] == "scale" and 3 <= c["temp"] <= 6]
    elif name.startswith("Разогрев"):
        sel = [c for c in cards if c["temp"] <= 2]
    elif name.startswith("Личное"):
        sel = [c for c in cards if c["temp"] >= 6]
    else:
        sel = [c for c in cards if c["temp"] >= 8]
    safe = [c for c in sel if c["risk"] != "dark"]
    print(f"{name}: всего {len(sel)}, без тёмных {len(safe)}")
