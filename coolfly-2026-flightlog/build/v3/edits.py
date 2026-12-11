"""Local retouches on the stitched world (applied before baking).

berlin_basin: the only way south from the Berlin harbour ran over a block of houses. Jimeng repainted that
corner as open water (assets/raw/world/EDIT_berlin_v2.png, from the 540x810 crop at (540, 13090));
it is aligned and blended back under a feathered mask, so the flight stays over water.

hq_river: from the CIIE river down to the HQ lawn the way ran over an office block and two bridges with people
on them. Jimeng removed that block (the hidden river now runs openly between the bridges) and cleared both
bridges (assets/raw/world/EDIT_hq_a.png, from the 540x540 crop at (467, 19625); build/jimeng/retouch.py hq).

dte_expo: France was dropped as a stop, so its lavender fields became the Hangzhou expo for 数贸会 (Sept 2026):
a cutaway hall with an empty round stand, and a tea garden (assets/raw/world/EDIT_dte_b.png, from the 1080x1080
crop at (0, 14220); build/jimeng/retouch.py dte).

ces_deck: the aircraft hovers over the wooden deck in front of the CES hall; the one figure standing on the deck
and the figure and dog right beside it are removed (clone along the planks / inpaint on plain paving), so no one
is under the aircraft.
"""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BERLIN = dict(file=ROOT / "assets" / "raw" / "world" / "EDIT_berlin_v2.png", x=540, y=13090, w=540, h=810,
              poly=[(250, 150), (540, 100), (540, 600), (470, 590), (390, 520), (300, 440), (235, 330)])

HQ = dict(file=ROOT / "assets" / "raw" / "world" / "EDIT_hq_a.png", x=467, y=19625, w=540, h=540,
          poly=[(185, 50), (470, 40), (470, 120), (420, 200), (400, 290), (360, 345), (345, 385), (150, 385),
                (140, 300), (150, 190), (175, 110)])

DTE = dict(file=ROOT / "assets" / "raw" / "world" / "EDIT_dte_b.png", x=0, y=14220, w=1080, h=1080,
           tpl=(700, 720, 1040, 1040),
           polys=[[(0, 60), (560, 40), (748, 120), (742, 420), (650, 700), (610, 880), (0, 905)],
                  [(850, 30), (1080, 30), (1080, 390), (850, 390)]])

# (x0, y0, x1, y1, source shift or None for inpaint)
PEOPLE = [(233, 4699, 253, 4723, (31, 25)),     # on the CES deck
          (319, 4719, 335, 4742, None),         # walkway, by the deck
          (278, 4695, 291, 4707, None)]         # dog, by the deck


def clear_people(bgr: np.ndarray) -> np.ndarray:
    out = bgr.copy()
    for x0, y0, x1, y1, shift in PEOPLE:
        if shift is None:
            m = np.zeros(out.shape[:2], np.uint8)
            m[y0:y1, x0:x1] = 255
            pad = 24
            sub = cv2.inpaint(out[y0 - pad:y1 + pad, x0 - pad:x1 + pad], m[y0 - pad:y1 + pad, x0 - pad:x1 + pad],
                              4, cv2.INPAINT_TELEA)
            out[y0 - pad:y1 + pad, x0 - pad:x1 + pad] = sub
        else:
            dx, dy = shift
            h, w = y1 - y0 + 16, x1 - x0 + 16
            m = np.zeros((h, w), np.float32)
            cv2.ellipse(m, (w // 2, h // 2), ((x1 - x0) // 2 + 3, (y1 - y0) // 2 + 3), 0, 0, 360, 1.0, -1)
            m = cv2.GaussianBlur(m, (0, 0), 2.5)[..., None]
            ys, xs = slice(y0 - 8, y0 - 8 + h), slice(x0 - 8, x0 - 8 + w)
            src = out[y0 - 8 + dy:y0 - 8 + dy + h, x0 - 8 + dx:x0 - 8 + dx + w]
            out[ys, xs] = (src * m + out[ys, xs] * (1 - m)).astype(np.uint8)
    return out


def patch(bgr: np.ndarray, spec: dict, feather: float = 18) -> np.ndarray:
    x, y, w, h = spec["x"], spec["y"], spec["w"], spec["h"]
    new = cv2.resize(cv2.imread(str(spec["file"])), (w, h), interpolation=cv2.INTER_AREA)
    old = bgr[y:y + h, x:x + w]
    # small shift correction: match an untouched part (top-left third unless the spot names one)
    tx0, ty0, tx1, ty1 = spec.get("tpl", (20, 40, w // 3, h // 3))
    tpl = new[ty0:ty1, tx0:tx1]
    r = cv2.matchTemplate(old, tpl, cv2.TM_CCOEFF_NORMED)
    _, score, _, (mx, my) = cv2.minMaxLoc(r)
    dx, dy = mx - tx0, my - ty0
    m_shift = np.float32([[1, 0, dx], [0, 1, dy]])
    new = cv2.warpAffine(new, m_shift, (w, h), borderMode=cv2.BORDER_REPLICATE)
    mask = np.zeros((h, w), np.float32)
    for poly in spec.get("polys", [spec.get("poly")]):
        cv2.fillPoly(mask, [np.int32(poly)], 1.0)
    mask = cv2.GaussianBlur(mask, (0, 0), feather)[..., None]
    out = bgr.copy()
    out[y:y + h, x:x + w] = (new * mask + old * (1 - mask)).astype(np.uint8)
    print(f"patch {spec['file'].name}: align score {score:.3f} shift ({dx},{dy})")
    return out


def apply(bgr: np.ndarray) -> np.ndarray:
    return clear_people(patch(patch(patch(bgr, BERLIN), HQ), DTE))
