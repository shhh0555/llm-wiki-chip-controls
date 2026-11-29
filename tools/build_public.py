#!/usr/bin/env python3
"""產生公開版（GitHub Pages）到 ../news-wiki-public/。

- raw/ 的新聞全文因版權不公開，改成只含出處的「存根」檔（同檔名，Wiki 連結不會斷）
- CLAUDE.md 另存一份 AGENTS.md（作業要求的檔名）
- 產生 wiki/pages.json 供 wiki.html 瀏覽器使用
用法：python3 tools/build_public.py
"""
import json
import re
import shutil
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
OUT = SRC.parent / "news-wiki-public"

COPY = ["CLAUDE.md", "index.html", "wiki.html", "wiki", "tools", "slides/主管簡報", "作業說明"]

OUT.mkdir(exist_ok=True)
# 清掉舊的產出（保留 .git）
for p in OUT.iterdir():
    if p.name == ".git":
        continue
    shutil.rmtree(p) if p.is_dir() else p.unlink()

for item in COPY:
    s, d = SRC / item, OUT / item
    d.parent.mkdir(parents=True, exist_ok=True)
    # 排除 Obsidian 個人設定與系統檔
    ignore = shutil.ignore_patterns(".obsidian", ".DS_Store", "__pycache__")
    shutil.copytree(s, d, ignore=ignore) if s.is_dir() else shutil.copy2(s, d)

shutil.copy2(SRC / "CLAUDE.md", OUT / "AGENTS.md")

# raw 存根：只保留 frontmatter 與出處
for r in (SRC / "raw").rglob("*.md"):
    text = r.read_text(encoding="utf-8")
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = dict(l.split(": ", 1) for l in fm.group(1).splitlines() if ": " in l) if fm else {}
    stub = (f"{fm.group(0) if fm else ''}\n# {meta.get('title', r.stem)}\n\n"
            f"- 來源：{meta.get('source', '')}\n- 發布日期：{meta.get('published', '')}\n"
            f"- 原文連結：{meta.get('url', '')}\n\n"
            "> 本知識庫在本機保存完整原文供 AI 編譯與核對使用；公開版因版權僅保留出處，請點上方連結閱讀原文。\n")
    d = OUT / r.relative_to(SRC)
    d.parent.mkdir(parents=True, exist_ok=True)
    d.write_text(stub, encoding="utf-8")

# pages.json：頁名 → 路徑
pages = {p.stem: str(p.relative_to(OUT / "wiki")) for p in (OUT / "wiki").rglob("*.md") if p.parent.name != "wiki"}
(OUT / "wiki" / "pages.json").write_text(json.dumps(pages, ensure_ascii=False, indent=1), encoding="utf-8")

(OUT / ".nojekyll").write_text("")
(OUT / "README.md").write_text(
    "# 國際科技情勢 LLM Wiki：15 分鐘看懂美中晶片管制\n\n"
    "LLM Wiki 作業\n\n"
    "- 首頁：`index.html`（GitHub Pages）\n- 教學簡報：`slides/主管簡報/index.html`\n"
    "- Wiki：`wiki/`（瀏覽器版 `wiki.html`）\n- 規範：`AGENTS.md`\n- 作業說明：`作業說明/index.html`\n\n"
    "原始新聞因版權僅保留出處（`raw/`）。\n", encoding="utf-8")

print(f"已產生公開版：{OUT}（{len(pages)} 個 wiki 頁面）")
