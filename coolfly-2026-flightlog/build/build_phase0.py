"""Phase 0 technical sample: cover take-off, one leg stamp, egg expand, <image> test.

python3 build/build_phase0.py
  -> dist/phase0.preview.html        (local images, phone frame)
  -> dist/phase0.article.wechat.html (mmbiz URLs from url_map.json, if all present)
  -> dist/phase0.insert.js           (paste into the WeChat editor console)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import svgkit as K  # noqa: E402
from wechat_out import write_outputs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

SIZES = {
    "p0_cover_bg.jpg": (1080, 1920),
    "p0_aircraft.png": (560, 290),
    "p0_tap_takeoff.png": (400, 120),
    "p0_title.png": (900, 260),
    "p0_arrow.png": (300, 160),
    "p0_leg_bg.jpg": (1080, 1500),
    "p0_stamp.png": (360, 360),
    "p0_photo.png": (560, 470),
    "p0_tap_stamp.png": (420, 110),
    "p0_plane_dot.png": (72, 72),
    "p0_egg_btn.jpg": (1080, 360),
    "p0_egg_icon.png": (220, 200),
    "p0_egg_long.jpg": (1080, 3600),
    "p0_test_under.jpg": (1080, 240),
    "p0_test_image.png": (1080, 230),
}
ROUTE = [(120, 150), (420, 90), (760, 170), (980, 120)]   # same as phase0_assets.py


def build(u) -> str:
    def img(key, x, y):
        w, h = SIZES[key]
        return K.image(u(key), x, y, w, h)

    # ---------------- S00 cover: tap to take off
    pad_y, hover_y, air_x = 1190, 520, 260
    hover = K.loop_translate([(0, 0), (0, -16), (0, 0)], dur=3.2)
    cover_static = (
        img("p0_cover_bg.jpg", 0, 0)
        + img("p0_aircraft.png", air_x, pad_y)                       # parked
        + K.leaf(img("p0_tap_takeoff.png", 340, 1640), K.loop_opacity([1, 0.35, 1], 1.6))
    )
    cover_chain = K.chain([
        K.Layer("patch", [img("p0_cover_bg.jpg", 0, 0)], [K.appear(0)]),
        K.Layer("aircraft", [K.leaf(img("p0_aircraft.png", air_x, hover_y), hover)],
                [K.slide_in(0, pad_y - hover_y, 0, 1.4, "0.4 0 0.2 1")]),
        K.Layer("title", [img("p0_title.png", 90, 930)],
                [K.appear(1.5, 0.6), K.slide_in(0, 40, 1.5, 0.6)]),
        K.Layer("arrow", [K.leaf(img("p0_arrow.png", 390, 1620),
                                 K.loop_translate([(0, 0), (0, 16), (0, 0)], dur=1.2))],
                [K.appear(2.4, 0.5)]),
    ], K.click_rect(0, 0, 1080, 1920))
    cover = K.screen(1920, cover_static + cover_chain)

    # ---------------- L08 leg: tap to stamp, photo slides out
    pts, kt = K.path_points_even(ROUTE)
    dot = K.leaf(img("p0_plane_dot.png", -36, -36), K.loop_translate(pts, dur=9, key_times=kt, spline=None))
    tap_x, tap_y = 620, 930
    leg_static = (
        img("p0_leg_bg.jpg", 0, 0)
        + dot
        + K.leaf(img("p0_aircraft.png", 300, 330), K.loop_translate([(0, 0), (0, -14), (0, 0)], 3.2, begin=-1))
        + K.leaf(img("p0_tap_stamp.png", tap_x, tap_y), K.loop_opacity([1, 0.35, 1], 1.6))
    )
    leg_chain = K.chain([
        K.Layer("hint patch", [K.image_crop(u("p0_leg_bg.jpg"), 1080, 1500, tap_x - 10, tap_y - 10, 440, 130)],
                [K.appear(0)]),
        K.Layer("stamp", [img("p0_stamp.png", 650, 560)],
                [K.appear(0, 0.12), K.slide_in(0, -90, 0, 0.32, K.EASE_IN)]),
        K.Layer("photo", [img("p0_photo.png", 60, 540)],
                [K.appear(0.6, 0.5), K.slide_in(0, 50, 0.6, 0.5)]),
    ], K.click_rect(0, 0, 1080, 1500))
    leg = K.screen(1500, leg_static + leg_chain)

    # ---------------- egg: tap to expand long image
    icon = K.leaf(img("p0_egg_icon.png", 430, 50), K.loop_rotate([-5, 5, -5], 540, 150, 1.4))
    egg = K.expand(u("p0_egg_btn.jpg"), 360, u("p0_egg_long.jpg"), 3600, overlay=icon)

    # ---------------- test A: is <image> kept?
    w, h = SIZES["p0_test_image.png"]
    test_a = K.screen(240, img("p0_test_under.jpg", 0, 0) + K.image_tag(u("p0_test_image.png"), 0, 0, w, h),
                      xlink=True)

    P = K.paragraph
    return K.article([
        P("【CoolFly 飞行日志 · Phase 0 技术测试稿，请勿发布】", 16, "#14213D", "center", True, "16px 0 8px"),
        P("这一篇只测效果，图都是占位图。请先不点击从头滑到底，再回到顶部依次点击。", 14, "#8A8478", "center"),
        cover,
        P("↑ 检查 1：封面。不点时能看到停在起降坪上的飞行器和「点击起飞」。点一下：飞行器升空并上下浮动，约 1.5 秒后出现标题，约 2.4 秒后出现「向下滑动」箭头。", 14, "#3e3e3e", margin="12px 0 20px"),
        leg,
        P("↑ 检查 2：航段。橙色小圆点沿虚线来回移动，飞行器上下浮动。点一下：「点击盖章」消失，橙色章砸下来，0.6 秒后照片滑出。再点一次不会重复。", 14, "#3e3e3e", margin="12px 0 20px"),
        P("检查 3：点击下方日志本图标，展开长图。", 14, "#3e3e3e", bold=True),
        egg,
        P("↑ 检查 3：长图从 01 到 10 完整显示，01 紧贴按钮原位置，中间没有白缝、错位。展开后长按长图，看能否弹出「保存图片」。", 14, "#3e3e3e", margin="12px 0 20px"),
        test_a,
        P("↑ 检查 4：上面这条是绿底还是灰底？（只是记录，哪种都行）", 14, "#3e3e3e", margin="12px 0 20px"),
        P("检查 5：打开微信深色模式再看一遍，图片颜色有没有被改。", 14, "#3e3e3e"),
        P("测完把每一项的结果（正常 / 不正常 + 截图）发回给 Claude。", 14, "#3e3e3e", margin="0 0 40px"),
    ])


if __name__ == "__main__":
    write_outputs("phase0", build, list(SIZES), local_dir="assets/phase0")
