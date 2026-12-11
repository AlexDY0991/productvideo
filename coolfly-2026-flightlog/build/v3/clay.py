"""Clay stop pins and tap buttons: blank clay props painted by Jimeng (build/jimeng/props_v3.py), text set in code.

  pin(num, label)  -> an orange clay location pin (number on its cream disc) with a cream clay name plaque beside it
  button(text)     -> a graphite clay capsule with an orange push button; the text is printed on the capsule

Both return (RGBA image, anchor): for a pin the anchor is the pin's tip (where it points on the ground), for a button
the centre of the orange push button (the pulse ring is drawn there). The props are 3-sliced, so any text fits.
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

PIN_H, PLAQUE_H, BUTTON_H = 120, 66, 100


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


# ---------------------------------------------------------------- stop pins

def pins(items: list[tuple[str, str]]) -> list[tuple[Image.Image, tuple[int, int]]]:
    """items: (number, label). Each -> (image, pin tip in image coordinates)."""
    pin, s, (ox, oy) = _prop("P3_pin_v2.png", PIN_H)
    disc = ((929 - ox) * s, (836 - oy) * s)                       # cream disc centre, measured on the raw prop
    plaque, _, _ = _prop("P3_plaque_v1.png", PLAQUE_H)
    num_css = f"font:700 27px/1 {F_DISP};color:{INK};letter-spacing:0"
    lab_css = (f"font:600 31px/1 {F_TXT};color:{INK};letter-spacing:2px;"
               "text-shadow:0 1px 0 rgba(255,255,255,.75)")
    rendered = _texts([(num_css, n) for n, _ in items] + [(lab_css, l) for _, l in items])
    nums, labs = rendered[:len(items)], rendered[len(items):]
    out = []
    for num_im, lab_im in zip(nums, labs):
        px = 0
        pl_x = round(pin.width * 0.52)                            # the plaque starts behind the pin's head
        text_x = pin.width + 16
        pl_w = text_x - pl_x + lab_im.width + 30
        pl = _hslice(plaque, 34, 34, pl_w)
        cy = round(disc[1])
        W = pl_x + pl.width + 2
        canvas = Image.new("RGBA", (W, PIN_H + 8))
        pl_y = cy - PLAQUE_H // 2
        canvas.alpha_composite(pl, (pl_x, pl_y))
        canvas.alpha_composite(lab_im, (text_x, pl_y + (PLAQUE_H - lab_im.height) // 2 - 1))
        # contact shadow where the pin meets the ground
        tip = (px + round(pin.width * 0.5), PIN_H - 2)
        cs = Image.new("RGBA", (40, 14))
        from PIL import ImageDraw
        ImageDraw.Draw(cs).ellipse((4, 3, 36, 11), fill=(40, 26, 14, 120))
        cs = cs.filter(ImageFilter.GaussianBlur(3))
        canvas.alpha_composite(cs, (tip[0] - 20 + 4, tip[1] - 7))
        canvas.alpha_composite(pin, (px, 0))
        canvas.alpha_composite(num_im, (round(px + disc[0] - num_im.width / 2), round(disc[1] - num_im.height / 2)))
        img, pad = _shadow(canvas, 7, 9, 6, 0.32)
        bb = img.getbbox()
        img = img.crop(bb)
        out.append((img, (tip[0] + pad - bb[0], tip[1] + pad - bb[1])))
    return out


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


if __name__ == "__main__":
    import layout as L  # noqa: E402
    sheet = Image.new("RGBA", (1080, 1400), (120, 150, 120, 255))
    y = 20
    for (im, tip), x in zip(pins([(i, l) for i, l, *_ in L.TAGS]), [20, 540] * 8):
        sheet.alpha_composite(im, (x, y))
        if x == 540:
            y += im.height + 10
    y += 150
    for im, dot in buttons(["轻触 · 起飞", "轻触 · 继续飞行", "轻触 · 飞向更高"]):
        sheet.alpha_composite(im, (40, y))
        y += im.height + 10
    sheet.convert("RGB").save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/clay_sheet.jpg", quality=90)
