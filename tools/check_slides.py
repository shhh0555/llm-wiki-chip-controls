#!/usr/bin/env python3
"""簡報事實核對：抽出簡報中的數字與日期，確認每一個都能在 raw/ 原文或 wiki/ 中找到。

用法：python3 tools/check_slides.py slides/主管簡報/index.html
"""
import re
import sys
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
html = Path(sys.argv[1]).read_text(encoding="utf-8")

# 去掉 style / script，只留可見文字
body = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", html, flags=re.S)
text = unescape(re.sub(r"<[^>]+>", " ", body))

raw = " ".join(p.read_text(encoding="utf-8") for p in (ROOT / "raw").rglob("*.md"))
wiki = " ".join(p.read_text(encoding="utf-8") for p in (ROOT / "wiki").rglob("*.md"))
corpus = raw + " " + wiki

# 版面用數字（頁碼、章節編號 01–10、第 N 期、標題「15 分鐘」）不需核對
IGNORE = {str(i) for i in range(0, 15)} | {f"{i:02d}" for i in range(1, 11)} | {"2026", "15"}

found, missing = [], []
# 日期 11/19 → 2026-11-19
for m, d in set(re.findall(r"\b(1[0-2])/(\d{1,2})\b", text)):
    key = f"2026-{int(m):02d}-{int(d):02d}"
    (found if key in corpus else missing).append(f"{m}/{d}（{key}）")
# 數字（含小數、百分比、nm）
for n in set(re.findall(r"(?<![\d/.-])(\d+(?:\.\d+)?)(?:\s*%|\s*nm|\s*奈米)?", text)):
    if n in IGNORE:
        continue
    (found if re.search(rf"(?<![\d.]){re.escape(n)}(?![\d])", corpus) else missing).append(n)

print(f"核對 {len(found) + len(missing)} 個數字／日期：{len(found)} 個有出處")
if missing:
    print("找不到出處：", "、".join(sorted(missing)))
    sys.exit(1)
print("全部有出處 ✓")
