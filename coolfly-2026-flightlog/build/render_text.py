"""copy.json -> text / stamp / hint PNG layers (GUIDE 5, 8).

python3 build/render_text.py            # renders everything into assets/text and assets/sprites
Fonts (VI): Chinese 'Noto Sans CJK SC' Light/Regular/Medium, Latin 'Noto Sans'.
"""
from __future__ import annotations

import html
import json
import random
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
COPY = json.loads((ROOT / "content" / "copy.json").read_text(encoding="utf-8"))
TEXT = ROOT / "assets" / "text"
SPR = ROOT / "assets" / "sprites"

INK = "#1D1D1F"
ORANGE = "#FF5A00"
GREY = "#8A8478"
BODY = "#3A3A3C"
FONT = "'Noto Sans','Noto Sans CJK SC',sans-serif"
FONT_CJK = "'Noto Sans CJK SC','Noto Sans',sans-serif"
MARGIN = 96

e = html.escape


def dash_rule(color="#C9C2B4"):
    return (f'<span style="flex:1;height:2px;margin:0 22px;'
            f'background:repeating-linear-gradient(90deg,{color} 0 10px,transparent 10px 18px)"></span>')


def leg_text(i: int, leg: dict) -> dict:
    code = leg["stamp"]["code"]
    h = f"""
<div style="padding:30px {MARGIN}px 0;font-family:{FONT};color:{INK}">
  <div style="display:flex;align-items:center;font:500 26px/1 {FONT};letter-spacing:5px;color:{GREY}">
    <span style="color:{ORANGE}">LEG {i:02d}</span>{dash_rule()}<span>{e(code)} · {e(leg['date'])}</span>
  </div>
  <div style="font:300 84px/1.2 {FONT_CJK};margin-top:36px;letter-spacing:2px;color:{INK}">{e(leg['title'])}</div>
  <div style="font:400 34px/1.72 {FONT_CJK};margin-top:22px;color:{BODY};letter-spacing:0.5px;text-wrap:pretty">{e(leg['body'])}</div>
</div>"""
    return {"html": h, "width": 1080, "height": 420, "out": str(TEXT / f"text_{leg['id']}.png")}


def cover_texts() -> list[dict]:
    s = COPY["S00"]
    head = f"""
<div style="text-align:center;font-family:{FONT};color:{INK};padding-top:120px">
  <div style="font:300 96px/1 {FONT};letter-spacing:14px;margin-left:14px">{e(s['kicker'])}</div>
  <div style="font:400 44px/1 {FONT_CJK};letter-spacing:12px;margin:38px 0 0 12px;color:{BODY}">{e(s['name'])}</div>
</div>"""
    title = f"""
<div style="text-align:center;font:300 76px/1.25 {FONT_CJK};letter-spacing:4px;color:{INK};padding-top:20px">{e(s['title_after_click'])}</div>"""
    arrow = f"""
<div style="text-align:center;font:400 32px/1 {FONT_CJK};letter-spacing:6px;color:{BODY};padding-top:10px">{e(s['scroll_hint'])}
  <svg width="56" height="40" viewBox="0 0 56 40" style="display:block;margin:22px auto 0"><path d="M6 8 L28 30 L50 8" fill="none" stroke="{ORANGE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>
</div>"""
    return [
        {"html": head, "width": 1080, "height": 340, "out": str(TEXT / "text_S00_head.png")},
        {"html": title, "width": 1080, "height": 140, "out": str(TEXT / "text_S00_title.png")},
        {"html": arrow, "width": 600, "height": 130, "out": str(TEXT / "text_S00_arrow.png")},
    ]


def hint(label: str, out: str, w: int) -> dict:
    h = f"""
<div style="position:absolute;inset:6px;border-radius:999px;background:rgba(255,255,255,.94);
  box-shadow:0 4px 14px rgba(29,29,31,.14);display:flex;align-items:center;padding-left:26px;font:500 34px/1 {FONT_CJK};
  letter-spacing:4px;color:{INK}">
  <span style="width:40px;height:40px;border-radius:50%;background:{ORANGE};margin-right:18px;box-shadow:0 0 0 8px rgba(255,90,0,.18)"></span>{e(label)}
</div>"""
    return {"html": h, "width": w, "height": 96, "out": out}


def preface() -> dict:
    lines = "".join(
        f'<p style="margin:0 0 36px;font:{"400" if i < 2 else "500"} 40px/1.7 {FONT_CJK};color:{INK if i == 2 else BODY};'
        f'letter-spacing:1px">{e(t)}</p>' for i, t in enumerate(COPY["S01"]["lines"]))
    h = f"""
<div style="position:absolute;inset:0;background:#F2EEE6"></div>
<div style="position:relative;padding:150px {MARGIN + 24}px 0;font-family:{FONT}">
  <div style="display:flex;align-items:center;font:500 26px/1 {FONT};letter-spacing:6px;color:{GREY};margin-bottom:70px">
    <span style="color:{ORANGE}">PREFACE</span>{dash_rule()}<span>HGH → LAS</span></div>
  {lines}
</div>"""
    return {"html": h, "width": 1080, "height": 1000, "out": str(TEXT / "text_S01.png")}


def ending() -> dict:
    l = COPY["S11"]["lines"]
    h = f"""
<div style="text-align:center;font-family:{FONT};color:{INK};padding-top:10px">
  <div style="font:400 36px/1.6 {FONT_CJK};color:{BODY};letter-spacing:2px">{e(l[0])}</div>
  <div style="font:400 30px/1 {FONT_CJK};letter-spacing:10px;color:{GREY};margin-top:46px">{e(l[1].split('：')[0])}</div>
  <div style="font:300 66px/1.3 {FONT_CJK};letter-spacing:3px;margin-top:18px">{e(l[1].split('：')[-1])}</div>
  <div style="font:500 30px/1 {FONT};letter-spacing:4px;color:{GREY};margin-top:30px">{e(l[2])}</div>
  <div style="font:500 30px/1 {FONT};letter-spacing:10px;color:{ORANGE};margin-top:56px">{e(l[3])}</div>
</div>"""
    return {"html": h, "width": 1080, "height": 440, "out": str(TEXT / "text_S11.png")}


# ---------------------------------------------------------------- stamps

def stamp_html(code: str, date: str, place: str, color: str) -> tuple[str, int, int]:
    long = len(code) > 4
    w, h = (460, 310) if long else (330, 330)
    code_size = (44 if len(code) > 6 else 54) if long else 88
    shape = "border-radius:50%"
    return (f"""
<div style="position:absolute;inset:14px;{shape};border:9px solid {color}"></div>
<div style="position:absolute;inset:32px;{shape};border:3px solid {color}"></div>
<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:{color}">
  <div style="font:500 18px/1 {FONT};letter-spacing:5px;margin-bottom:12px">★ FLIGHT LOG ★</div>
  <div style="font:700 {code_size}px/1 {FONT_CJK};letter-spacing:4px">{e(code)}</div>
  <div style="font:500 30px/1 {FONT};letter-spacing:3px;margin-top:14px">{e(date)}</div>
  <div style="font:500 26px/1 {FONT_CJK};letter-spacing:6px;margin-top:10px">{e(place)}</div>
</div>""", w, h)


def ink_texture(path: Path, seed: int, angle: float) -> None:
    """Rubber-stamp look: speckle holes in the ink + slight rotation."""
    im = Image.open(path).convert("RGBA")
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(np.float32)
    noise = rng.random(a.shape[:2]).astype(np.float32)
    noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))) / 255.0
    holes = np.clip((noise - 0.47) * 6, 0, 1)            # ~ blotchy gaps
    coarse = rng.random((a.shape[0] // 24 + 1, a.shape[1] // 24 + 1))
    coarse = np.asarray(Image.fromarray((coarse * 255).astype(np.uint8)).resize(a.shape[1::-1], Image.BICUBIC)) / 255.0
    a[..., 3] *= (1 - holes * 0.85) * (0.78 + 0.22 * coarse)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    pad = 30
    canvas = Image.new("RGBA", (out.width + 2 * pad, out.height + 2 * pad), (0, 0, 0, 0))
    canvas.paste(out, (pad, pad))
    canvas = canvas.rotate(angle, resample=Image.BICUBIC)
    canvas.crop(canvas.getbbox()).save(path)


def stamps() -> list[tuple[dict, int, float]]:
    jobs = []
    rnd = random.Random(2026)
    items = [(leg["id"], leg["stamp"]) for leg in COPY["legs"]] + [("S11", COPY["S11"]["stamp"])]
    for i, (sid, st) in enumerate(items):
        color = ORANGE if i % 2 == 0 else INK
        h, w, hh = stamp_html(st["code"], st["date"], st["place"], color)
        jobs.append(({"html": h, "width": w, "height": hh, "out": str(SPR / f"stamp_{sid}.png")},
                     i + 7, rnd.uniform(-9, 9)))
    return jobs


def render(jobs: list[dict]) -> None:
    tmp = ROOT / "build" / ".render_jobs.json"
    tmp.write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["node", str(ROOT / "build" / "render_html.js"), str(tmp)], check=True, cwd=ROOT)
    tmp.unlink()


def main() -> None:
    TEXT.mkdir(parents=True, exist_ok=True)
    SPR.mkdir(parents=True, exist_ok=True)
    jobs = [leg_text(i + 1, leg) for i, leg in enumerate(COPY["legs"])]
    jobs += cover_texts() + [preface(), ending()]
    jobs += [hint(COPY["S00"]["tap"], str(SPR / "hint_takeoff.png"), 330),
             hint("点击盖章", str(SPR / "hint_stamp.png"), 330),
             hint("点击展开", str(SPR / "hint_expand.png"), 330)]
    st = stamps()
    jobs += [j for j, _, _ in st]
    render(jobs)
    for j, seed, angle in st:
        ink_texture(Path(j["out"]), seed, angle)


if __name__ == "__main__":
    main()
