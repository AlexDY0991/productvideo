"""The 公众号 cover for the v3 flight log: the opening poster laid out wide.

Dawn clouds from the opening of the world strip (assets/work/v3/world_baked.jpg), the three official renders in the
poster's formation (Dream Pro back left, Urban back right, Dream ST in front, each over its soft shadow) and the
poster's title. Writes dist/cover/:
  公众号封面_2.35比1.jpg  1800 x 766, the article cover. Its right 766 x 766 square (Dream ST and the formation) is the
                    1:1 crop WeChat asks for from the same image.
  公众号封面_1比1.jpg     1080 x 1080, the same poster square, for anywhere a separate square is wanted.

python3 build/v3/cover.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "build" / "v2"))
sys.path.insert(0, str(ROOT / "build" / "v3"))
from compose import soft_ellipse, sprite  # noqa: E402
from kit import BODY, INK, ORANGE, render  # noqa: E402
import cards as C  # noqa: E402

OUT = ROOT / "dist" / "cover"
WORK = ROOT / "assets" / "work" / "v3" / "cover"
WORLD = ROOT / "assets" / "work" / "v3" / "world_baked.jpg"     # row 0 = world y layout.TOP (the dawn clouds)
SUBTITLE = "2026，从能飞，到在飞"


def clouds(row0: int, rows: int, w: int, h: int) -> Image.Image:
    """World strip rows row0 .. row0 + rows (1080 wide), scaled to w x h, with a faint warm light from the top right."""
    strip = cv2.imread(str(WORLD))
    part = strip[row0:row0 + rows]
    part = cv2.resize(part, (w, h), interpolation=cv2.INTER_LANCZOS4 if w > 1080 else cv2.INTER_AREA)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    glow = np.exp(-(((xx - w * 0.9) / (w * 0.55)) ** 2 + ((yy + h * 0.1) / (h * 0.8)) ** 2))[..., None]
    warm = np.array([214, 233, 255], np.float32)                       # BGR: a soft peach
    out = part.astype(np.float32) * (1 - 0.22 * glow) + warm * 0.22 * glow
    return Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")


def fleet(base: Image.Image, ships: list[tuple[str, float, float, float, float, str]]) -> None:
    """ships: (render key, centre x, centre y, width, shadow drop, shadow kind), back to front."""
    for key, cx, cy, w, drop, kind in ships:
        sp = sprite(key, int(w))
        sh = (soft_ellipse(w * 0.62, w * 0.17, 0.34, 9 * w / 588 + 3) if kind == "hero"
              else soft_ellipse(w * 0.55, w * 0.16, 0.32, 8 * w / 230 + 3))
        base.alpha_composite(sh, (round(cx + w * 0.04 - sh.width / 2), round(cy + drop - sh.height / 2)))
        base.alpha_composite(sp, (round(cx - sp.width / 2), round(cy - sp.height / 2)))


def title_block(scale: float, align: str = "left") -> str:
    """The poster's title (assets.py title_html), sized by scale."""
    s = lambda px: f"{px * scale:.0f}px"  # noqa: E731
    return (f'<div style="text-align:{align}">'
            f'<div style="font:600 {s(26)}/1 {C.F_CODE};color:{ORANGE};letter-spacing:{s(9)}">COOLFLY · FLIGHT LOG 2026</div>'
            f'<div style="font:700 {s(116)}/1.08 {C.F_DISP};color:{INK};margin-top:{s(30)};letter-spacing:{s(-2)};'
            f'white-space:nowrap">CoolFly 2026</div>'
            f'<div style="font:700 {s(112)}/1.08 {C.F_DISP};color:{INK};letter-spacing:{s(14)};margin-top:{s(4)};'
            f'white-space:nowrap">飞行日志</div>'
            f'<div style="font:400 {s(38)}/1 {C.F_TXT};color:{BODY};margin-top:{s(34)};letter-spacing:{s(6)};'
            f'white-space:nowrap">{SUBTITLE}</div></div>')


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    jobs = [
        dict(html=f'<div style="position:absolute;left:118px;top:178px">{title_block(1.14)}</div>',
             width=1800, height=766, out=str(WORK / "title_wide.png")),
        dict(html=f'<div style="position:absolute;left:0;top:96px;width:1080px">{title_block(0.86, "center")}</div>',
             width=1080, height=1080, out=str(WORK / "title_square.png")),
    ]
    render(jobs)

    wide = clouds(470, 460, 1800, 766)
    fleet(wide, [("dreampro_pilot", 1185, 228, 250, 92, "hero"),
                 ("urban_pilot", 1665, 205, 190, 118, "urban"),
                 ("dreamst_pilot", 1415, 470, 600, 168, "hero")])
    wide.alpha_composite(Image.open(WORK / "title_wide.png").convert("RGBA"))
    wide.convert("RGB").save(OUT / "公众号封面_2.35比1.jpg", quality=92)

    sq = clouds(300, 1080, 1080, 1080)
    fleet(sq, [("dreampro_pilot", 250, 640, 270, 100, "hero"),
               ("urban_pilot", 845, 625, 205, 128, "urban"),
               ("dreamst_pilot", 540, 820, 560, 160, "hero")])
    sq.alpha_composite(Image.open(WORK / "title_square.png").convert("RGBA"))
    sq.convert("RGB").save(OUT / "公众号封面_1比1.jpg", quality=92)

    # how the two crops WeChat asks for sit on the wide cover (for checking only)
    chk = cv2.imread(str(OUT / "公众号封面_2.35比1.jpg"))
    cv2.rectangle(chk, (1800 - 766, 0), (1799, 765), (0, 90, 255), 4)
    cv2.imwrite(str(WORK / "crop_check.jpg"), chk)
    print("wrote", OUT / "公众号封面_2.35比1.jpg", OUT / "公众号封面_1比1.jpg")


if __name__ == "__main__":
    main()
