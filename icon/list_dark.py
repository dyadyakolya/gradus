import json

d = json.load(open(r"C:\ai\holywar\android\app\src\main\assets\cards.json", encoding="utf-8"))
cards = d["cards"] if isinstance(d, dict) else d
sel = [c for c in cards if c.get("risk") == "dark" and c["temp"] >= 8]
print("тёмных 8-10:", len(sel))
for c in sel:
    print(f"  [{c['temp']}] {c['kind']}: {c['text'][:110]}")
