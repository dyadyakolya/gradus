import re

src = open(r"C:\ai\holywar\store\description-ru.md", encoding="utf-8").read()
blocks = re.findall(r"```\n(.*?)```", src, re.S)
for i, b in enumerate(blocks, 1):
    t = b.rstrip("\n")
    print(f"блок {i}: {len(t)} символов")
