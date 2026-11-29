#!/usr/bin/env python3
"""news-wiki 健康檢查（lint）：每次 ingest 後執行，輸出問題清單。

檢查項目：
  1. [[wikilink]] 是否都有對應頁面（斷鏈）
  2. 來源連結 ../../raw/... 指向的檔案是否存在
  3. 議題頁「現況摘要」是否超過 150 字
  4. frontmatter 的 source_count 是否等於頁面實際引用的不重複來源數
  5. 「結構性影響」以外的區塊是否出現「（推論）」（推論只能放在第 4 節）
  6. raw/ 中每個檔案是否都已被 log.md 記錄（避免漏 ingest）
用法：python3 tools/lint.py   （在 news-wiki/ 根目錄執行）
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
problems = []

pages = {p.stem: p for p in WIKI.rglob("*.md") if p.parent != WIKI}
all_md = list(WIKI.rglob("*.md"))

for p in all_md:
    text = p.read_text(encoding="utf-8")
    rel = p.relative_to(ROOT)

    # 1. 斷鏈
    for name in set(re.findall(r"\[\[([^\]]+)\]\]", text)):
        if name not in pages:
            problems.append(f"斷鏈｜{rel}｜[[{name}]] 找不到對應頁面")

    # 2. 來源檔是否存在
    sources = set(re.findall(r"\]\((\.\./\.\./raw[^)]+)\)", text))
    for s in sources:
        if not (p.parent / s).resolve().exists():
            problems.append(f"來源不存在｜{rel}｜{s}")

    if p.parent == WIKI:
        continue

    # 3. 摘要字數
    m = re.search(r"## 1\. 現況摘要.*?\n> (.+)", text)
    if m and len(m.group(1).strip()) > 150:
        problems.append(f"摘要超過 150 字｜{rel}｜目前 {len(m.group(1).strip())} 字")

    # 4. source_count
    sc = re.search(r"^source_count:\s*(\d+)", text, re.M)
    if sc and int(sc.group(1)) != len(sources):
        problems.append(f"source_count 不符｜{rel}｜寫 {sc.group(1)}，實際引用 {len(sources)}")

    # 5. 推論位置
    for sec in re.split(r"\n## ", text):
        if "（推論）" in sec and not sec.startswith("4. 結構性影響"):
            problems.append(f"推論位置錯誤｜{rel}｜「（推論）」出現在第 4 節以外")

# 6. raw 是否都進了 log
log = (WIKI / "log.md").read_text(encoding="utf-8")
for r in (ROOT / "raw").rglob("*.md"):
    if r.name not in log:
        problems.append(f"未 ingest｜{r.relative_to(ROOT)}｜log.md 中沒有紀錄")

print(f"檢查 {len(all_md)} 個 wiki 檔案、{len(list((ROOT / 'raw').rglob('*.md')))} 篇原文")
if problems:
    print(f"發現 {len(problems)} 個問題：")
    for x in problems:
        print("  - " + x)
    sys.exit(1)
print("全部通過 ✓")
