import json

SRC = r"C:\ai\holywar\backup\cards.json"
DST = r"C:\ai\holywar\android\app\src\main\assets\cards.json"

data = json.load(open(SRC, encoding="utf-8"))
cards = data["cards"]

want = [
    "Окрошка: квас, кефир или тыквенный раф?",
    "Должен ли партнёр знать, сколько ты зарабатываешь?",
    "Похудеть препаратом, который нужен диабетикам: норма?",
    "Говорить ли умирающему, что он умирает?",
]

picked = []
for w in want:
    m = [c for c in cards if c["text"].strip() == w]
    if not m:
        print("НЕ НАЙДЕНО:", w)
        continue
    c = dict(m[0])
    c["risk"] = "safe"          # временно, чтобы тёмная карточка прошла без настройки
    picked.append(c)
    print(f"  [{c['temp']}] {c['kind']}/{c['type']}: {c['text'][:60]}")

data["cards"] = picked
data["counts"] = {"cards": len(picked)}
json.dump(data, open(DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("записано карточек:", len(picked))
