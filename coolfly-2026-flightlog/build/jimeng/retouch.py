"""Local repaints of the stitched world strip (red-line fixes), one Jimeng i2i edit per spot.

Each spot: a square crop of assets/work/v3_strip_full.png, upscaled, sent with a "change only this" prompt.
Variant "a" sends the crop as is; variant "b" first roughs the change in (colour blocks) so the model knows
exactly where to paint. The result is blended back by build/v3/edits.py.

python3 build/jimeng/retouch.py hq      -> assets/raw/world/EDIT_hq_a.png, EDIT_hq_b.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world import RAW, ROOT, fetch, submit, upload  # noqa: E402

STRIP = ROOT / "assets" / "work" / "v3_strip_full.png"
TAIL = "整个画面清晰对焦。画面中不要任何文字；不要任何飞行器。"

SPOTS = {
    # HQ campus: the only way from the CIIE river down to the HQ lawn ran over an office block and two bridges
    # with people on them. Open the river between the bridges and clear the bridges.
    "hq": dict(
        box=(467, 19625, 540),  # x, y, size (strip px)
        prompt=("{ref} 是微缩模型世界的一块局部。请只修改两处："
                "① 画面中部、紧挨着河流左岸、夹在上下两座小桥之间的那一栋白色两层办公楼（有长条玻璃窗，屋顶有一个小设备间），"
                "把它整栋去掉，原来被它挡住的河流露出来：上方小桥下面的河水一直向左下方流到下方小桥下面，"
                "连成一条连续、开阔、平静的蓝色河道，河道两岸是和画面里一样的草坡、灌木、几棵小树和石头岸线；"
                "② 上下两座小桥上站着的小人全部去掉，桥面空着。"
                "其他所有建筑、道路、树木、草地、行人、位置、视角、比例、光线和画风都保持完全不变。"),
        prompt_rough=("{ref} 是微缩模型世界的一块局部。画面中部有一块粗糙涂抹的区域（蓝色的河道和两边绿色的草坡），"
                      "请只修改这块区域：把它画成精致的微缩模型河道——上方小桥下面的河水连续地向左下方流到下方小桥下面，"
                      "河道开阔平静，两岸是和画面里一样的草坡、灌木、几棵小树和石头岸线，与周围无缝衔接；"
                      "同时把上下两座小桥上站着的小人全部去掉，桥面空着。"
                      "其他所有建筑、道路、树木、草地、行人、位置、视角、比例、光线和画风都保持完全不变。"),
        # rough-in (strip coords): the office block becomes grass, the hidden river is drawn through it
        block=[(637, 19825), (770, 19815), (842, 19868), (842, 19928), (770, 19970), (712, 19964), (637, 19905)],
        river=[(805, 19815), (770, 19880), (720, 19932), (684, 19968)],
        river_w=80, grass_at=(897, 19745), water_at=(797, 19665),
    ),
}

UP = 1600  # upload size (square)


def crop(spot: dict) -> np.ndarray:
    x, y, s = spot["box"]
    return cv2.imread(str(STRIP))[y:y + s, x:x + s].copy()


def rough(spot: dict, img: np.ndarray) -> np.ndarray:
    x0, y0, _ = spot["box"]
    loc = lambda p: (p[0] - x0, p[1] - y0)  # noqa: E731
    g = img.copy()
    gx, gy = loc(spot["grass_at"])
    wx, wy = loc(spot["water_at"])
    grass = tuple(int(c) for c in np.median(img[gy - 6:gy + 6, gx - 6:gx + 6].reshape(-1, 3), axis=0))
    water = tuple(int(c) for c in np.median(img[wy - 6:wy + 6, wx - 6:wx + 6].reshape(-1, 3), axis=0))
    cv2.fillPoly(g, [np.int32([loc(p) for p in spot["block"]])], grass)
    cv2.polylines(g, [np.int32([loc(p) for p in spot["river"]])], False, water, spot["river_w"], cv2.LINE_AA)
    m = np.zeros(img.shape[:2], np.float32)
    cv2.fillPoly(m, [np.int32([loc(p) for p in spot["block"]])], 1.0)
    cv2.polylines(m, [np.int32([loc(p) for p in spot["river"]])], False, 1.0, spot["river_w"])
    m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
    soft = cv2.GaussianBlur(g, (0, 0), 5)
    return (soft * m + img * (1 - m)).astype(np.uint8)


def main() -> None:
    key = sys.argv[1]
    spot = SPOTS[key]
    src = crop(spot)
    jobs = []
    for var, img, ptxt in (("a", src, spot["prompt"]), ("b", rough(spot, src), spot["prompt_rough"])):
        p = RAW / f"edit_{key}_src_{var}.png"
        cv2.imwrite(str(p), cv2.resize(img, (UP, UP), interpolation=cv2.INTER_CUBIC))
        rid = upload(p)
        jobs.append((f"EDIT_{key}_{var}", ptxt.format(ref=f"{{{{res:{rid}}}}}") + TAIL, [f"res:{rid}"],
                     ["--ratio", "1:1"]))
    if "--dry" in sys.argv:
        print([j[0] for j in jobs])
        return
    fetch(submit(jobs))


if __name__ == "__main__":
    main()
