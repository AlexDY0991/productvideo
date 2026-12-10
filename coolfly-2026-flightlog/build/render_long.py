"""Egg long image: '2026 飞行日志总表' (all legs, stamps, next stop) -> assets/final/egg_long.jpg

python3 build/render_long.py
Uses the chosen scene per leg (content/scenes.json) as a round thumbnail.
"""
from __future__ import annotations

import base64
import html
import io
import json
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
COPY = json.loads((ROOT / "content" / "copy.json").read_text(encoding="utf-8"))
FONT = "'Noto Sans','Noto Sans CJK SC',sans-serif"
FONT_CJK = "'Noto Sans CJK SC','Noto Sans',sans-serif"
INK, ORANGE, GREY, BODY = "#1D1D1F", "#FF5A00", "#8A8478", "#3A3A3C"
e = html.escape
ROW_H = 300
W = 1080


def data_uri(im: Image.Image, fmt="PNG") -> str:
    buf = io.BytesIO()
    im.save(buf, fmt, quality=88) if fmt == "JPEG" else im.save(buf, fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def thumb(leg_id: str) -> str:
    p = ROOT / "assets" / "work" / f"scene_full_{leg_id}.jpg"
    im = Image.open(p).convert("RGB")
    s = im.width
    im = im.crop((int(s * 0.06), int(s * 0.06), int(s * 0.94), int(s * 0.94))).resize((240, 240), Image.LANCZOS)
    return data_uri(im, "JPEG")


def stamp(sid: str) -> str:
    im = Image.open(ROOT / "assets" / "sprites" / f"stamp_{sid}.png").convert("RGBA")
    im.thumbnail((170, 170))
    return data_uri(im)


def logo() -> str:
    p = ROOT / "assets" / "brand" / "logo_dark.png"
    im = Image.open(p).convert("RGBA")
    im.thumbnail((300, 120))
    return data_uri(im)


def main() -> None:
    legs = COPY["legs"]
    rows = []
    for i, leg in enumerate(legs):
        rows.append(f"""
<div style="display:flex;align-items:center;height:{ROW_H}px;border-top:2px dashed #D6CFC2;position:relative">
  <img src="{thumb(leg['id'])}" style="width:200px;height:200px;border-radius:50%;object-fit:cover;margin:0 40px 0 0;flex:none">
  <div style="flex:1">
    <div style="font:500 24px/1 {FONT};letter-spacing:5px;color:{GREY}"><span style="color:{ORANGE}">LEG {i + 1:02d}</span> · {e(leg['date'])}</div>
    <div style="font:400 50px/1.25 {FONT_CJK};color:{INK};margin-top:16px">{e(leg['title'])}</div>
  </div>
  <img src="{stamp(leg['id'])}" style="width:150px;height:150px;object-fit:contain;flex:none;opacity:.95">
</div>""")
    head_h, foot_h = 560, 520
    height = head_h + ROW_H * len(legs) + foot_h
    page = f"""
<div style="position:absolute;inset:0;background:#F2EEE6"></div>
<div style="position:relative;padding:0 80px;font-family:{FONT};color:{INK}">
  <div style="height:{head_h}px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
    <img src="{logo()}" style="height:56px;margin-bottom:46px">
    <div style="font:300 84px/1 {FONT};letter-spacing:12px;margin-left:12px">FLIGHT LOG 2026</div>
    <div style="font:400 40px/1 {FONT_CJK};letter-spacing:14px;margin:30px 0 0 14px;color:{BODY}">2026 飞行日志总表</div>
    <div style="font:500 26px/1 {FONT};letter-spacing:6px;color:{GREY};margin-top:40px">HGH → LAS · {len(legs)} LEGS</div>
  </div>
  {''.join(rows)}
  <div style="height:{foot_h}px;border-top:2px dashed #D6CFC2;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
    <img src="{stamp('S11')}" style="width:190px;height:190px;object-fit:contain">
    <div style="font:400 30px/1 {FONT_CJK};letter-spacing:10px;color:{GREY};margin-top:30px">下一站</div>
    <div style="font:300 60px/1.3 {FONT_CJK};margin-top:14px">拉斯维加斯 · CES 2027</div>
    <div style="font:500 28px/1 {FONT};letter-spacing:10px;color:{ORANGE};margin-top:34px">生而向上 BORN TO RISE</div>
  </div>
</div>"""
    out = ROOT / "assets" / "work" / "egg_long.png"
    job = [{"html": page, "width": W, "height": height, "out": str(out)}]
    tmp = ROOT / "build" / ".render_long.json"
    tmp.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["node", str(ROOT / "build" / "render_html.js"), str(tmp)], check=True, cwd=ROOT)
    tmp.unlink()
    final = ROOT / "assets" / "final" / "egg_long.jpg"
    Image.open(out).convert("RGB").save(final, "JPEG", quality=84, optimize=True, progressive=True)
    print("egg long image", W, "x", height, f"{final.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
