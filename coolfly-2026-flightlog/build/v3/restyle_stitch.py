"""Join the repainted windows (build/jimeng/restyle.py) back into one strip: assets/work/v3_strip_2d.png.

Windows keep the source geometry, so they go straight back to their y. At each overlap:
  * colour: each side gets half of the LAB mean difference, faded out towards the window's middle;
  * cut: least-difference horizontal seam (image quilting, stitch.seam) with a short feather.

python3 build/v3/restyle_stitch.py [--look 2d] [--tag R2Db] [--pick i=FILE ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build" / "v3"))
from stitch import seam  # noqa: E402

RAW = ROOT / "assets" / "raw" / "world"


def load(i: int, tag: str, picks: dict) -> np.ndarray:
    p = picks.get(i) or RAW / f"{tag}_w{i:02d}.png"
    im = cv2.imread(str(p), cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f"missing window {i}: {p}")
    return cv2.resize(im, (1080, WIN_H), interpolation=cv2.INTER_AREA).astype(np.float32)


def lab(im: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)


def from_lab(im: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)


def main() -> None:
    global WIN_H
    ap = argparse.ArgumentParser()
    ap.add_argument("--look", default="2d")
    ap.add_argument("--tag", default="R2Db", help="file prefix of the repainted windows (restyle.py version)")
    # w15 (CES 2027 at dusk) came back in daylight with prompt b; c keeps the dusk
    ap.add_argument("--pick", nargs="*", default=[f"15={RAW / 'R2Dc_w15.png'}"],
                    help="i=FILE: use another file for window i")
    ap.add_argument("--feather", type=int, default=14)
    args = ap.parse_args()
    meta = json.loads((RAW / f"r{args.look}_windows.json").read_text())
    WIN_H, ys, H = meta["win_h"], meta["ys"], meta["h"]
    picks = {int(k): Path(v) for k, v in (s.split("=", 1) for s in args.pick)}
    wins = [lab(load(i, args.tag, picks)) for i in range(len(ys))]

    # colour: meet halfway at every overlap, the correction fading to zero at each window's middle
    corr = [np.zeros((WIN_H, 1, 3), np.float32) for _ in ys]
    ramp_y = np.arange(WIN_H, dtype=np.float32)
    for i in range(len(ys) - 1):
        ov = ys[i] + WIN_H - ys[i + 1]
        a = wins[i][WIN_H - ov:].reshape(-1, 3).mean(0)
        b = wins[i + 1][:ov].reshape(-1, 3).mean(0)
        d = (b - a) / 2
        mid = WIN_H / 2
        up = np.clip((ramp_y - mid) / (WIN_H - ov / 2 - mid), 0, 1)[:, None, None]     # window i, bottom half
        dn = np.clip((mid - ramp_y) / (mid - ov / 2), 0, 1)[:, None, None]              # window i+1, top half
        corr[i] += up * d
        corr[i + 1] -= dn * d
        print(f"join {i:02d}/{i + 1:02d}: overlap {ov}px, LAB diff {np.round(b - a, 1).tolist()}")
    wins = [from_lab(w + c) for w, c in zip(wins, corr)]

    out = np.zeros((H, 1080, 3), np.float32)
    out[ys[0]:ys[0] + WIN_H] = wins[0]
    for i in range(1, len(ys)):
        y0 = ys[i]
        ov = ys[i - 1] + WIN_H - y0
        a = out[y0:y0 + ov]
        b = wins[i][:ov]
        cut = seam(a, b)
        yy = np.arange(ov)[:, None]
        f = args.feather
        w = np.clip((yy - cut[None, :] + f / 2) / f, 0, 1)[..., None]   # 0 above the seam (keep a), 1 below
        out[y0:y0 + ov] = a * (1 - w) + b * w
        out[y0 + ov:y0 + WIN_H] = wins[i][ov:]
        print(f"seam {i - 1:02d}/{i:02d}: y {y0 + int(cut.min())}..{y0 + int(cut.max())}")
    dst = ROOT / "assets" / "work" / f"v3_strip_{args.look}.png"
    cv2.imwrite(str(dst), np.clip(out, 0, 255).astype(np.uint8))
    small = cv2.resize(out, (270, H // 4), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(ROOT / "assets" / "work" / f"v3_strip_{args.look}_small.jpg"), small)
    print("->", dst)


WIN_H = 1620

if __name__ == "__main__":
    main()
