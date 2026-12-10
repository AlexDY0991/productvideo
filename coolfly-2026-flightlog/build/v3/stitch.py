"""Stitch world tiles into one strip.

Each tile k>0 was generated from a guide whose top OVERLAP share is the bottom of tile k-1.
The model redraws that part, usually with a small shift/scale drift, so we search the best
(scale, dx, dy) that maps tile k's top onto tile k-1's bottom, then cut along the horizontal
seam of least difference (dynamic programming, image-quilting style) and feather it.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

OVERLAP = 0.34


def load(p):
    return cv2.imread(str(p), cv2.IMREAD_COLOR).astype(np.float32)


def align(prev: np.ndarray, cur: np.ndarray):
    """Find where cur's top region sits inside prev's bottom region. Returns (scale, x, y) so that
    cur scaled by `scale` and placed at (x, y) in prev's coordinates matches."""
    H, W = prev.shape[:2]
    ov = round(cur.shape[0] * OVERLAP)
    best = None
    pg = cv2.cvtColor(prev, cv2.COLOR_BGR2GRAY)
    cg = cv2.cvtColor(cur, cv2.COLOR_BGR2GRAY)
    for s in np.arange(0.90, 1.105, 0.01):
        cs = cv2.resize(cg, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        # template: the middle of cur's overlap band (avoid edges)
        ty0, ty1 = int(ov * 0.15 * s), int(ov * 0.80 * s)
        tx0, tx1 = int(W * 0.12 * s), int(W * 0.88 * s)
        tpl = cs[ty0:ty1, tx0:tx1]
        search = pg[H - ov - int(0.12 * H):, :]
        if tpl.shape[0] >= search.shape[0] or tpl.shape[1] >= search.shape[1]:
            continue
        r = cv2.matchTemplate(search, tpl, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if best is None or mv > best[0]:
            x = ml[0] - tx0
            y = (H - ov - int(0.12 * H)) + ml[1] - ty0
            best = (mv, s, x, y)
    return best


def seam(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Least-error horizontal path through the overlap of a (above) and b (below). Returns y per column."""
    e = ((a - b) ** 2).sum(axis=2)
    e = cv2.GaussianBlur(e, (0, 0), 3)
    h, w = e.shape
    acc = e.copy()
    back = np.zeros((h, w), np.int32)
    for x in range(1, w):
        prev = acc[:, x - 1]
        up = np.r_[np.inf, prev[:-1]]
        dn = np.r_[prev[1:], np.inf]
        stack = np.vstack([up, prev, dn])
        i = stack.argmin(axis=0)
        acc[:, x] += stack[i, np.arange(h)]
        back[:, x] = i - 1
    # keep the seam away from the band edges
    acc[: h // 6, -1] = np.inf
    acc[-h // 6:, -1] = np.inf
    y = np.zeros(w, np.int32)
    y[-1] = int(acc[:, -1].argmin())
    for x in range(w - 1, 0, -1):
        y[x - 1] = np.clip(y[x] + back[y[x], x], 0, h - 1)
    return y


def stitch(paths: list[Path], width: int | None = 1080, feather: int = 24, log=print):
    tiles = [load(p) for p in paths]
    W0 = tiles[0].shape[1]
    H0 = tiles[0].shape[0]  # height of the last placed tile
    canvas = tiles[0].copy()
    offsets = [0.0]
    origin_y = 0  # y of current last tile in canvas coords
    for k in range(1, len(tiles)):
        prev = canvas[origin_y:origin_y + H0]
        mv, s, x, y = align(prev, tiles[k])
        log(f"tile {k}: score {mv:.3f} scale {s:.2f} dx {x} dy {y}")
        cur = cv2.resize(tiles[k], None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        # place cur at (x, origin_y + y); pad horizontally by edge replicate if it doesn't cover the width
        top = origin_y + y
        ch, cw = cur.shape[:2]
        placed = np.zeros((ch, W0, 3), np.float32)
        x0, x1 = max(0, x), min(W0, x + cw)
        placed[:, x0:x1] = cur[:, x0 - x:x1 - x]
        if x0 > 0:
            placed[:, :x0] = placed[:, x0:x0 + 1]
        if x1 < W0:
            placed[:, x1:] = placed[:, x1 - 1:x1]
        band0, band1 = top, origin_y + H0  # overlap rows in canvas coords
        a = canvas[band0:band1]
        b = placed[: band1 - band0]
        ys = seam(a, b)
        newH = top + ch
        out = np.zeros((newH, W0, 3), np.float32)
        out[:band1] = canvas[:band1]
        rows = np.arange(band1 - band0)[:, None]
        m = np.clip((rows - ys[None, :]) / feather + 0.5, 0, 1)[..., None]  # 0 above seam, 1 below
        out[band0:band1] = a * (1 - m) + b * m
        out[band1:] = placed[band1 - top:]
        canvas = out
        origin_y = top
        H0 = ch
        offsets.append(top)
    canvas = np.clip(canvas, 0, 255).astype(np.uint8)
    scale = (width or W0) / W0
    canvas = cv2.resize(canvas, (round(W0 * scale), round(canvas.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    return canvas, [o * scale for o in offsets]


if __name__ == "__main__":
    out = Path(sys.argv[1])
    strip, offs = stitch([Path(p) for p in sys.argv[2:]])
    cv2.imwrite(str(out), strip)
    print(strip.shape, [round(o) for o in offs])
