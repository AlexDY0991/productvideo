"""Repaint the whole (edited) world strip in a 2D hand-painted animation look, layout kept 1:1.

The strip is cut into 16 overlapping 1080 x 1620 (2:3) windows. Seedream i2i keeps the geometry to a fraction of
a pixel (measured on the style test), so the windows go back in place without alignment; build/v3/restyle_stitch.py
joins them along least-difference seams and evens out colour at the joins.

python3 build/jimeng/restyle.py [--v b] [i ...]   -> assets/raw/world/R2Db_wNN.png (v a: R2D_wNN.png)
                                                    (+ r2d_src_wNN.png, r2d_windows.json with the upload ids)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v3"))
from world import RAW, ROOT, fetch, submit, upload  # noqa: E402
import edits  # noqa: E402
import layout as L  # noqa: E402

WIN_H = 1620
N = 16

# v1 listed seasons, colours and objects to keep; the model took the list as suggestions and added stages, snow and
# white trees. v2 names nothing: style only, every thing as in the source.
PROMPT_V1 = ("把 {ref} 重新画成 2D 手绘动画电影背景的风格：干净利落的线条，平涂色块加柔和的水彩式明暗，"
             "明快温暖、通透的配色，像精心绘制的动画场景美术。"
             "请严格保持原图的构图：每一条河流、岸线、道路、桥、建筑、展台、舞台、屏幕、树木、岛屿的位置、形状和大小都不变，"
             "视角和比例不变，只改变绘画风格。"
             "保持原图每个区域原来的颜色和季节：秋天的红色、橙色树叶保持红橙色，雪地和冰面保持白色和冰蓝色，"
             "沙漠保持沙黄色，夜色和灯光保持原样，绿树保持绿色；不要把树画成白色。"
             "画面中不要任何文字；不要任何飞行器；没有景深虚化，整幅从上到下同样清晰。")
PROMPT = ("把 {ref} 重新画成 2D 手绘动画电影背景的风格：干净利落的线条，平涂色块加柔和的水彩式明暗，"
          "像精心绘制的动画场景美术。"
          "这只是一次画风重绘：画面里的每一样东西都照着原图画，位置、形状、大小、数量和颜色都和原图一致，"
          "不增加、不删除、不替换任何东西，视角和比例不变。"
          "不要加任何文字；没有景深虚化，整幅同样清晰。")
# c: the last window (CES 2027 at dusk) came back in daylight with b
VERSIONS = {"a": PROMPT_V1, "b": PROMPT, "c": PROMPT + "原图下半部分是黄昏，保持一样的黄昏天色和暖色灯光。"}


def windows() -> list[int]:
    step = (L.H_END - WIN_H) / (N - 1)
    return [round(i * step) for i in range(N)]


def main() -> None:
    import argparse
    from concurrent.futures import ThreadPoolExecutor
    ap = argparse.ArgumentParser()
    ap.add_argument("--v", default="b", choices=sorted(VERSIONS))
    ap.add_argument("only", nargs="*", type=int)
    args = ap.parse_args()
    strip = edits.apply(cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_full.png")))
    ys = windows()
    meta_p = RAW / "r2d_windows.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
    rids = meta.get("rids", {})
    todo = [i for i in range(len(ys)) if not args.only or i in args.only]
    for i in todo:
        cv2.imwrite(str(RAW / f"r2d_src_w{i:02d}.png"), strip[ys[i]:ys[i] + WIN_H, 0:1080])
    missing = [i for i in todo if str(i) not in rids]
    with ThreadPoolExecutor(4) as ex:
        for i, rid in zip(missing, ex.map(lambda i: upload(RAW / f"r2d_src_w{i:02d}.png"), missing)):
            rids[str(i)] = rid
    meta_p.write_text(json.dumps(dict(win_h=WIN_H, ys=ys, h=L.H_END, rids=rids)))
    tag = "R2D" if args.v == "a" else f"R2D{args.v}"
    prompt = VERSIONS[args.v]
    jobs = [(f"{tag}_w{i:02d}", prompt.format(ref=f"{{{{res:{rids[str(i)]}}}}}"), [f"res:{rids[str(i)]}"],
             ["--ratio", "2:3"]) for i in todo]
    print("windows", ys, "overlap", WIN_H - (ys[1] - ys[0]), "jobs", len(jobs), "credits ~", 6 * len(jobs), flush=True)
    fetch(submit(jobs))


if __name__ == "__main__":
    main()
