"""Clay tap button and hint plaque: blank clay props painted by Jimeng (build/jimeng/props_v3.py), text set in code.

  buttons(texts) -> graphite clay capsules with an orange push button; the text is printed on the capsule.
                    Each comes with its anchor, the centre of the orange push button (the pulse ring is drawn there).
  plaque(text)   -> a cream clay plaque with dark text: a label, nothing to press.

The props are 3-sliced, so any text fits. (The clay map pins of rounds 3-5 were dropped in round 6.)
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build" / "v2"))
from kit import render  # noqa: E402

RAW = ROOT / "assets" / "raw" / "props_v3"
INK, ORANGE = "#1D1D1F", "#FF5A00"
F_TXT = "'Inter','Noto Sans CJK SC',sans-serif"
F_DISP = "'Inter Display','Noto Sans CJK SC',sans-serif"

PLAQUE_H, BUTTON_H = 84, 100


def _prop(name: str, height: int) -> tuple[Image.Image, float, tuple[int, int]]:
    """Prop cut to its body (faint haze dropped), scaled to `height`. Returns image, scale, crop origin."""
    im = Image.open(RAW / name).convert("RGBA")
    a = np.array(im)[..., 3]
    a = np.where(a < 40, 0, a).astype(np.uint8)
    im.putalpha(Image.fromarray(a))
    x0, y0, x1, y1 = im.getbbox()
    im = im.crop((x0, y0, x1, y1))
    s = height / im.height
    return im.resize((round(im.width * s), height), Image.LANCZOS), s, (x0, y0)


def _hslice(im: Image.Image, left: int, right: int, width: int) -> Image.Image:
    """Stretch the middle of im horizontally so that it is `width` wide; the end caps keep their shape."""
    w, h = im.size
    width = max(width, left + right + 2)
    out = Image.new("RGBA", (width, h))
    out.paste(im.crop((0, 0, left, h)), (0, 0))
    out.paste(im.crop((left, 0, w - right, h)).resize((width - left - right, h), Image.LANCZOS), (left, 0))
    out.paste(im.crop((w - right, 0, w, h)), (width - right, 0))
    return out


def _texts(items: list[tuple[str, str]]) -> list[Image.Image]:
    """Render each (css, text) as a tight transparent PNG."""
    tmp = Path(tempfile.mkdtemp())
    jobs = []
    for i, (css, text) in enumerate(items):
        html = (f'<div style="position:absolute;left:20px;top:20px;white-space:nowrap;{css}">'
                f'{text}</div>')
        jobs.append(dict(html=html, width=1400, height=220, out=str(tmp / f"t{i}.png")))
    render(jobs)
    out = []
    for j in jobs:
        im = Image.open(j["out"]).convert("RGBA")
        out.append(im.crop(im.getbbox()))
    return out


def _shadow(im: Image.Image, dx: int, dy: int, blur: float, alpha: float) -> Image.Image:
    a = im.split()[3].point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", im.size, (52, 36, 22, 0))
    sh.putalpha(a)
    pad = int(blur * 3) + max(abs(dx), abs(dy))
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad))
    big.alpha_composite(sh, (pad + dx, pad + dy))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    big.alpha_composite(im, (pad, pad))
    return big, pad


# ---------------------------------------------------------------- tap buttons

def buttons(texts: list[str]) -> list[tuple[Image.Image, tuple[int, int]]]:
    btn, s, (ox, oy) = _prop("P3_button_v1.png", BUTTON_H)
    dot = ((663 - ox) * s, (646 - oy) * s)
    left = round((1117 - ox + 70) * s)                           # cap: up to just right of the orange button
    css = (f"font:500 33px/1 {F_TXT};color:#fff;letter-spacing:4px;"
           "text-shadow:0 -1px 0 rgba(0,0,0,.45),0 1px 1px rgba(255,255,255,.12)")
    out = []
    for t_im in _texts([(css, t) for t in texts]):
        w = left + 6 + t_im.width + 54
        b = _hslice(btn, left, 56, w)
        b.alpha_composite(t_im, (left + 6, (BUTTON_H - t_im.height) // 2 - 1))
        img, pad = _shadow(b, 0, 10, 9, 0.38)
        bb = img.getbbox()
        img = img.crop(bb)
        out.append((img, (round(dot[0]) + pad - bb[0], round(dot[1]) + pad - bb[1])))
    return out


def plaque(text: str) -> Image.Image:
    """Cream clay plaque, text centred, with an orange arrow pointing down the page."""
    pl, _, _ = _prop("P3_plaque_v1.png", PLAQUE_H)
    cap = round(34 * PLAQUE_H / 66)
    css = (f"font:600 33px/1 {F_TXT};color:{INK};letter-spacing:3px;"
           "text-shadow:0 1px 0 rgba(255,255,255,.75)")
    t_im, = _texts([(css, f'{text}<span style="color:{ORANGE};margin-left:16px;font-weight:700">↓</span>')])
    b = _hslice(pl, cap, cap, t_im.width + 2 * (cap + 14))
    b.alpha_composite(t_im, ((b.width - t_im.width) // 2, (PLAQUE_H - t_im.height) // 2 - 1))
    img, _ = _shadow(b, 5, 9, 6, 0.32)
    return img.crop(img.getbbox())


if __name__ == "__main__":
    sheet = Image.new("RGBA", (1080, 400), (120, 150, 120, 255))
    y = 20
    for im, dot in buttons(["轻触 · 起飞"]):
        sheet.alpha_composite(im, (40, y))
        y += im.height + 20
    sheet.alpha_composite(plaque("往下滑 · 跟着它飞"), (40, y))
    sheet.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/clay_sheet.jpg", quality=90)
