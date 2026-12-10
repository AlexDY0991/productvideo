"""Phase 0 placeholder images.

Every image has a distinct size so the uploaded copies can be matched back to
their file names without relying on upload order.
Output: assets/phase0/*.png|jpg
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "phase0"
OUT.mkdir(parents=True, exist_ok=True)

FONT = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"
PAPER = (242, 238, 230)
INK = (29, 29, 31)
ORANGE = (255, 90, 0)
GREY = (138, 132, 120)
SEA = (120, 196, 214)
SAND = (236, 222, 190)


def font(size):
    return ImageFont.truetype(FONT, size)


def label(d, xy, text, size, fill=INK, anchor="la"):
    d.text(xy, text, font=font(size), fill=fill, anchor=anchor)


def save_jpg(im, name):
    im.convert("RGB").save(OUT / name, "JPEG", quality=82, optimize=True, progressive=True)


def save_png(im, name):
    im.save(OUT / name, "PNG", optimize=True)


def tag(d, w, text):
    """Small corner tag so every placeholder says what it is."""
    label(d, (24, 20), text, 26, GREY)


# 1. cover background 1080x1920: dawn gradient, rooftop pad, no aircraft
def cover_bg():
    w, h = 1080, 1920
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    for y in range(0, 1100):
        t = y / 1100
        c = tuple(int(a + (b - a) * t) for a, b in zip((40, 56, 92), PAPER))
        d.line([(0, y), (w, y)], fill=c)
    # skyline silhouette
    x = 0
    import random
    random.seed(3)
    while x < w:
        bw = random.randint(40, 110)
        bh = random.randint(60, 220)
        d.rectangle([x, 1100 - bh, x + bw, 1100], fill=(190, 186, 178))
        x += bw + random.randint(4, 20)
    d.rectangle([0, 1100, w, h], fill=PAPER)
    # pad (ellipse) + hangar
    d.ellipse([240, 1330, 840, 1530], fill=(214, 208, 196), outline=INK, width=4)
    d.ellipse([440, 1395, 640, 1465], outline=ORANGE, width=6)
    d.rectangle([780, 1180, 1040, 1420], fill=(206, 200, 188), outline=INK, width=4)
    d.rectangle([820, 1300, 1000, 1420], fill=(120, 116, 108))
    label(d, (540, 120), "FLIGHT LOG 2026", 72, (242, 238, 230), "ma")
    label(d, (540, 210), "封面背景 · 占位图", 36, (242, 238, 230), "ma")
    label(d, (540, 1860), "P0-01 cover_bg 1080×1920", 26, GREY, "ma")
    save_jpg(im, "p0_cover_bg.jpg")


# 2. aircraft sprite: the real Dream ST render, scaled
def aircraft():
    src = Image.open(ROOT / "assets" / "sprites" / "src_dreamst_34.png").convert("RGBA")
    w = 560
    h = round(src.height * w / src.width)
    im = src.resize((w, h), Image.LANCZOS)
    save_png(im, "p0_aircraft.png")
    return im.size


def pill(w, h, text, size, fg=INK, bg=(255, 255, 255, 230), dot=True):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 2, w - 3, h - 3], radius=h // 2 - 2, fill=bg, outline=fg + (255,) if len(fg) == 3 else fg, width=3)
    x0 = 28
    if dot:
        r = h // 4
        cy = h // 2
        d.ellipse([x0, cy - r, x0 + 2 * r, cy + r], fill=ORANGE)
        x0 += 2 * r + 18
    label(d, (x0, h // 2), text, size, fg, "lm")
    return im


# 3. "tap to take off" hint 400x120
def tap_takeoff():
    save_png(pill(400, 120, "点击起飞", 48), "p0_tap_takeoff.png")


# 4. title 900x260
def title():
    im = Image.new("RGBA", (900, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    label(d, (450, 70), "2026，从能飞，到在飞", 66, INK, "mm")
    label(d, (450, 170), "（标题占位 · 点击后 1.5 秒出现）", 34, GREY, "mm")
    save_png(im, "p0_title.png")


# 5. scroll-down arrow 300x160
def arrow():
    im = Image.new("RGBA", (300, 160), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    label(d, (150, 34), "向下滑动", 38, INK, "mm")
    d.polygon([(110, 80), (190, 80), (150, 140)], fill=ORANGE)
    save_png(im, "p0_arrow.png")


# 6. leg background 1080x1500: scene block + baked title/body + route line
ROUTE = [(120, 150), (420, 90), (760, 170), (980, 120)]


def leg_bg():
    w, h = 1080, 1500
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    # floating island
    d.ellipse([90, 300, 990, 1000], fill=SEA, outline=INK, width=4)
    d.ellipse([170, 520, 470, 700], fill=SAND)
    d.ellipse([620, 600, 900, 760], fill=SAND)
    d.rectangle([700, 560, 760, 640], fill=(160, 120, 90))
    # dashed route (the plane dot loops along these points)
    for (x1, y1), (x2, y2) in zip(ROUTE, ROUTE[1:]):
        n = 14
        for i in range(n):
            if i % 2:
                continue
            a = (x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n)
            b = (x1 + (x2 - x1) * (i + 1) / n, y1 + (y2 - y1) * (i + 1) / n)
            d.line([a, b], fill=GREY, width=4)
    label(d, (540, 1040), "LEG 08 · MLE · 2026.10", 34, GREY, "ma")
    label(d, (540, 1110), "跨岛飞行（标题占位）", 64, INK, "ma")
    label(d, (540, 1220), "受邀参加马尔代夫博览会，Dream ST 从一座岛飞到另一座岛。", 32, INK, "ma")
    label(d, (540, 1270), "（正文占位，正式版会单独做成文字图层）", 28, GREY, "ma")
    label(d, (540, 1450), "P0-06 leg_bg 1080×1500", 26, GREY, "ma")
    save_jpg(im, "p0_leg_bg.jpg")


# 7. stamp 360x360
def stamp():
    s = 360
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = ORANGE + (235,)
    d.ellipse([10, 10, s - 10, s - 10], outline=c, width=12)
    d.ellipse([40, 40, s - 40, s - 40], outline=c, width=4)
    label(d, (s // 2, 140), "MLE", 96, c, "mm")
    label(d, (s // 2, 220), "2026.10", 40, c, "mm")
    label(d, (s // 2, 268), "马累", 34, c, "mm")
    im = im.rotate(-12, resample=Image.BICUBIC)
    save_png(im, "p0_stamp.png")


# 8. polaroid 560x470 (tilt baked in)
def photo():
    w, h = 500, 410
    card = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(card)
    d.rectangle([22, 22, w - 22, h - 90], fill=(170, 190, 200))
    label(d, (w // 2, (h - 68) // 2), "实拍照片占位 4:3", 34, INK, "mm")
    label(d, (w // 2, h - 46), "P0-08 photo", 26, GREY, "mm")
    canvas = Image.new("RGBA", (560, 470), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 60))
    canvas.paste(shadow, (36, 38), shadow)
    canvas.paste(card, (28, 26), card)
    canvas = canvas.rotate(4, resample=Image.BICUBIC)
    save_png(canvas, "p0_photo.png")


# 9. "tap to stamp" hint 420x110
def tap_stamp():
    save_png(pill(420, 110, "点击盖章", 44), "p0_tap_stamp.png")


# 10. small plane dot 72x72
def plane_dot():
    im = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, 66, 66], fill=ORANGE)
    d.polygon([(22, 36), (52, 24), (44, 36), (52, 48)], fill=(255, 255, 255))
    save_png(im, "p0_plane_dot.png")


# 11. egg button 1080x360 (opaque)
def egg_btn():
    im = Image.new("RGB", (1080, 360), PAPER)
    d = ImageDraw.Draw(im)
    d.line([(80, 40), (1000, 40)], fill=(214, 208, 196), width=2)
    label(d, (540, 300), "点击展开 · 2026 飞行日志总表", 36, INK, "mm")
    label(d, (1040, 340), "P0-11 egg_btn", 22, GREY, "rm")
    save_jpg(im, "p0_egg_btn.jpg")


# 12. egg icon 220x200 (wobbles)
def egg_icon():
    im = Image.new("RGBA", (220, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 20, 190, 180], radius=14, fill=INK)
    d.rectangle([30, 20, 60, 180], fill=ORANGE)
    label(d, (125, 85), "LOG", 40, PAPER, "mm")
    label(d, (125, 132), "2026", 30, PAPER, "mm")
    save_png(im, "p0_egg_icon.png")


# 13. long image 1080x3600 with numbered bands (to spot seams / misalignment)
def egg_long():
    w, h = 1080, 3600
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    band = 360
    for i in range(h // band):
        y = i * band
        fill = (232, 226, 214) if i % 2 else PAPER
        d.rectangle([0, y, w, y + band], fill=fill)
        label(d, (60, y + band // 2), f"{i + 1:02d}", 120, ORANGE if i == 0 else INK, "lm")
        label(d, (300, y + band // 2), f"长图第 {i + 1} 段 · y={y}", 44, INK, "lm")
        d.line([(0, y), (w, y)], fill=GREY, width=2)
    label(d, (540, 40), "顶部：这一行应紧贴按钮原位置", 34, ORANGE, "mt")
    label(d, (540, h - 40), "底部：看到这行说明长图完整", 34, ORANGE, "mb")
    save_jpg(im, "p0_egg_long.jpg")


# 14/15. <image> tag test: fallback under (foreignObject) + overlay via <image>
def test_strip():
    im = Image.new("RGB", (1080, 240), (230, 230, 230))
    d = ImageDraw.Draw(im)
    label(d, (540, 90), "测试 A：看到这行灰底字 = <image> 标签被过滤", 38, INK, "mm")
    label(d, (540, 160), "P0-14 test_under", 24, GREY, "mm")
    save_jpg(im, "p0_test_under.jpg")
    im2 = Image.new("RGB", (1080, 230), (210, 240, 214))
    d2 = ImageDraw.Draw(im2)
    label(d2, (540, 90), "测试 A：看到这行绿底字 = <image> 标签可用", 38, INK, "mm")
    label(d2, (540, 160), "P0-15 test_image", 24, GREY, "mm")
    save_png(im2, "p0_test_image.png")


if __name__ == "__main__":
    cover_bg()
    print("aircraft", aircraft())
    tap_takeoff()
    title()
    arrow()
    leg_bg()
    stamp()
    photo()
    tap_stamp()
    plane_dot()
    egg_btn()
    egg_icon()
    egg_long()
    test_strip()
    for p in sorted(OUT.iterdir()):
        im = Image.open(p)
        print(f"{p.name:24s} {im.size[0]:>5}x{im.size[1]:<5} {p.stat().st_size/1024:7.1f}KB")
