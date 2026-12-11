"""Style test: the same parts of the world redrawn in other looks (layout kept), to compare with the clay miniature.

python3 build/jimeng/style_test.py   -> assets/raw/world/STYLE_<region>_<look>.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v3"))
from world import RAW, ROOT, fetch, submit, upload  # noqa: E402
import edits  # noqa: E402

REGIONS = {"launch": 11000, "maldives": 17700}       # top y of a 1080 x 1620 (2:3) window
KEEP = ("请严格保持原图的构图：每一条河流、岸线、道路、建筑、树木、舞台、岛屿的位置、形状和大小都不变，视角和比例不变，"
        "只改变绘画风格。画面中不要任何文字；不要任何飞行器；没有景深虚化，整幅清晰。")
LOOKS = {
    "2d": ("把 {ref} 重新画成 2D 手绘动画电影背景的风格：干净利落的线条，平涂色块加柔和的水彩式明暗，"
           "明快温暖、通透的配色（奶白、草绿、水蓝，少量品牌橙 #FF5A00 点缀），像精心绘制的动画场景美术。"),
    "3d": ("把 {ref} 重新画成 3D 卡通动画电影的风格：造型圆润简化，材质干净（不要黏土和树脂颗粒感），"
           "明亮清新的配色（奶白、草绿、水蓝，少量品牌橙 #FF5A00 点缀），柔和的全局光和干净的投影。"),
}


def main() -> None:
    strip = edits.apply(cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_full.png")))
    jobs = []
    for name, y in REGIONS.items():
        p = RAW / f"style_src_{name}.png"
        cv2.imwrite(str(p), strip[y:y + 1620, 0:1080])
        rid = upload(p)
        for look, prompt in LOOKS.items():
            jobs.append((f"STYLE_{name}_{look}", prompt.format(ref=f"{{{{res:{rid}}}}}") + KEEP, [f"res:{rid}"],
                         ["--ratio", "2:3"]))
    fetch(submit(jobs))


if __name__ == "__main__":
    main()
