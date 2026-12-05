import math, struct, wave, os

SR = 44100
OUT = r"C:\ai\holywar\android\app\src\main\res\raw\timer_end.wav"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

def bell(freq, dur, amp=1.0, decay=6.0, partials=((1, 1.0), (2, 0.32), (3, 0.13), (4.2, 0.06))):
    n = int(SR * dur)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        env = math.exp(-t * decay)
        # атака 6 мс, чтобы не было щелчка
        atk = min(1.0, i / (0.006 * SR))
        s = 0.0
        for mult, a in partials:
            s += a * math.sin(2 * math.pi * freq * mult * t)
        out[i] = s * env * atk * amp
    return out

# два удара: си-бемоль и соль — «динь-дон»
first = bell(932.33, 0.55, 1.0, 5.5)
second = bell(698.46, 0.75, 0.85, 4.2)

total = int(SR * 0.95)
buf = [0.0] * total
offset = int(SR * 0.30)
for i, v in enumerate(first):
    if i < total:
        buf[i] += v
for i, v in enumerate(second):
    j = i + offset
    if j < total:
        buf[j] += v

peak = max(abs(v) for v in buf) or 1.0
norm = 0.72 / peak
frames = bytearray()
for i, v in enumerate(buf):
    # плавное затухание в конце
    fade = 1.0
    tail = int(SR * 0.08)
    if i > total - tail:
        fade = (total - i) / tail
    s = max(-1.0, min(1.0, v * norm * fade))
    frames += struct.pack("<h", int(s * 32767))

with wave.open(OUT, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(bytes(frames))

print("ok", OUT, os.path.getsize(OUT), "байт,", round(total / SR, 2), "сек")
