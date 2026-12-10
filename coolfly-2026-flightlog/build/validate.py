"""WeChat rule check for a built article (GUIDE.md section 8).

python3 build/validate.py dist/xxx.article.wechat.html [image_dir]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_HTML_KB = 250
MAX_IMG_BYTES = 1024 * 1024
MAX_LOOPS = 20
REDLINE_WORDS = ["遥控", "价格", "万元", "美元", "融资", "客户"]


def validate_html(html: str, image_dir: Path | None = None) -> tuple[list[str], dict]:
    problems: list[str] = []
    low = html.lower()
    for bad in ("<script", "<style", "@keyframes"):
        if bad in low:
            problems.append(f"forbidden: {bad}")
    if re.search(r"\sid=", html):
        problems.append("forbidden: id= attribute")
    if re.search(r"\sclass=", html):
        problems.append("forbidden: class= attribute")

    for url in re.findall(r"url\(([^)]*)\)", html) + re.findall(r'\s(?:src|href)="([^"]*)"', html):
        u = url.strip("'\"").replace("&amp;", "&")
        if not re.match(r"^https://[a-z0-9]+\.qpic\.cn/", u):
            problems.append(f"image not on WeChat CDN: {u[:80]}")

    tags = re.findall(r"<(animate|animateTransform)\b([^>]*)>", html)
    for tag, attrs in tags:
        if "click" in attrs and 'restart="never"' not in attrs:
            problems.append(f"click animation without restart=never: <{tag}{attrs[:80]}>")
    loops = sum(1 for _, a in tags if 'repeatCount="indefinite"' in a)
    if loops > MAX_LOOPS:
        problems.append(f"too many loops running: {loops} > {MAX_LOOPS}")

    size_kb = len(html.encode()) / 1024
    if size_kb > MAX_HTML_KB:
        problems.append(f"HTML too large: {size_kb:.1f} KB > {MAX_HTML_KB} KB")

    if image_dir and image_dir.exists():
        for p in image_dir.iterdir():
            if p.is_file() and p.stat().st_size >= MAX_IMG_BYTES:
                problems.append(f"image >= 1MB: {p.name} ({p.stat().st_size / 1024:.0f} KB)")

    # copy red lines (text outside tags only)
    text = re.sub(r"<[^>]+>", "", html)
    for m in re.finditer(r"NA80", text):
        if not re.sub(r"\s+", "", text[max(0, m.start() - 12):m.start()]).endswith("军工级双余度飞控"):
            problems.append(f"red line: bare 'NA80' near: {text[max(0, m.start() - 15):m.end() + 5]}")
    warnings = []
    for w in REDLINE_WORDS:
        for m in re.finditer(w, text):
            warnings.append(f"check wording '{w}': ...{text[max(0, m.start() - 12):m.end() + 12]}...")
    for m in re.finditer(r"交付[^。，]{0,6}\d+\s*台", text):
        warnings.append(f"check wording (delivery count): {m.group(0)}")
    for w in warnings:
        print("  [review]", w)

    stats = {
        "svg": len(re.findall(r"<svg\b", html)),
        "animate": sum(1 for t, _ in tags if t == "animate"),
        "animateTransform": sum(1 for t, _ in tags if t == "animateTransform"),
        "foreignObject": len(re.findall(r"<foreignObject\b", html)),
        "loops": loops,
        "kb": round(size_kb, 1),
    }
    return problems, stats


if __name__ == "__main__":
    path = Path(sys.argv[1])
    img_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    problems, stats = validate_html(path.read_text(encoding="utf-8"), img_dir)
    print(stats)
    if problems:
        print("FAILED:")
        for p in problems:
            print("  ", p)
        raise SystemExit(1)
    print("OK")
