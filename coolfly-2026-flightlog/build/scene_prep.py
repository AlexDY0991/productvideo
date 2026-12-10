"""Scene image helpers.

flatten_bg(): make the backdrop of a generated scene exactly the page colour
  (#F2EEE6) so it joins the article with no visible seam, while keeping soft
  shadows. Fits a smooth (quadratic) model of the backdrop from pixels near the
  border, then divides it out and multiplies by the target colour.

composite_aircraft(): GUIDE 6.4 option A - official render on top of the scene,
  with a soft contact shadow below it and a light grade to sit in the clay look.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter

PAPER = np.array([242, 238, 230], dtype=np.float32)


def flatten_bg(im: Image.Image, size: int = 1080, border: float = 0.08, thresh: float = 9,
               feather: float = 46) -> Image.Image:
    """Backdrop -> exactly PAPER, object and its soft shadow kept.

    1. fit a smooth (quadratic) model of the backdrop light from the border band and divide it out;
    2. find the object (+ shadow) as the big connected region that differs from PAPER;
    3. blend back to exact PAPER with a feathered distance falloff around that region.
    """
    from scipy import ndimage as ndi

    im = im.convert("RGB").resize((size, size), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    h, w, _ = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    b = int(size * border)
    edge = (xx < b) | (xx >= w - b) | (yy < b) | (yy >= h - b)
    mx, mn = a.max(axis=2), a.min(axis=2)
    bgmask = edge & (mn > 150) & ((mx - mn) < 40)
    X = np.stack([np.ones_like(xx), xx / w, yy / h, (xx / w) ** 2, (yy / h) ** 2, (xx / w) * (yy / h)], -1)
    Xs = X[bgmask]
    field = np.empty_like(a)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(Xs, a[..., c][bgmask], rcond=None)
        field[..., c] = X @ coef
    flat = a / np.clip(field, 1, None) * PAPER

    dev = np.abs(ndi.gaussian_filter(flat, (3, 3, 0)) - PAPER).max(axis=2)
    obj = dev > thresh
    lab, n = ndi.label(obj)
    if n:
        # keep only regions that reach the middle of the frame (the diorama and its
        # shadow); stray light fall-off in the corners goes back to plain paper
        c0, c1 = int(size * 0.3), int(size * 0.7)
        central = np.unique(lab[c0:c1, c0:c1])
        keep = np.isin(lab, central[central > 0])
        obj = ndi.binary_fill_holes(keep)
    dist = ndi.distance_transform_edt(~obj)
    t = np.clip(1 - dist / feather, 0, 1)
    wgt = (t * t * (3 - 2 * t))[..., None]
    out = PAPER + (flat - PAPER) * wgt
    return Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8))


def grade_sprite(sprite: Image.Image, warmth: float = 0.06, contrast: float = 0.9, sat: float = 0.92) -> Image.Image:
    rgb = np.asarray(sprite.convert("RGBA")).astype(np.float32)
    c, al = rgb[..., :3], rgb[..., 3:]
    mean = c.mean(axis=(0, 1), keepdims=True)
    c = (c - mean) * contrast + mean
    grey = c.mean(axis=2, keepdims=True)
    c = grey + (c - grey) * sat
    c = c * (1 - warmth) + PAPER * warmth
    return Image.fromarray(np.concatenate([np.clip(c, 0, 255), al], -1).astype(np.uint8), "RGBA")


def contact_shadow(size: tuple[int, int], w: int, h: int, opacity: float = 0.35, blur: int = 18) -> Image.Image:
    sh = Image.new("L", (w + 4 * blur, h + 4 * blur), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(sh).ellipse([2 * blur, 2 * blur, 2 * blur + w, 2 * blur + h], fill=int(255 * opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", sh.size, (20, 40, 50, 0))
    out.putalpha(sh)
    return out


def composite_aircraft(scene: Image.Image, sprite: Image.Image, cx: int, cy: int, width: int,
                       hover: int = 70) -> tuple[Image.Image, Image.Image]:
    """Returns (scene with shadow only, graded sprite resized). The sprite stays a separate layer."""
    sp = grade_sprite(sprite)
    sp = sp.resize((width, round(sp.height * width / sp.width)), Image.LANCZOS)
    base = scene.convert("RGBA")
    sh = contact_shadow(base.size, int(width * 0.7), int(width * 0.16))
    base.alpha_composite(sh, (cx - sh.width // 2, cy + hover - sh.height // 2))
    return base.convert("RGB"), sp


def cutout_scene(im: Image.Image, size: int = 1080) -> tuple[Image.Image, Image.Image]:
    """Diorama as an RGBA object + its cast shadow as an 'L' alpha map (darkness on paper).

    1. GrabCut seeded from the colour distance to the paper;
    2. peel the cast shadow: smooth (untextured) pixels darker than the paper that connect
       to the outside - the base itself is textured (rock, strata, sand, snow);
    3. the base is convex, so notches in its lower half are filled (clear resin edges).
    """
    import cv2
    from scipy import ndimage as ndi

    flat = np.asarray(flatten_bg(im, size)).astype(np.float32)
    sm = ndi.gaussian_filter(flat, (1.5, 1.5, 0))
    dev = np.abs(sm - PAPER).max(axis=2)
    lum = flat.mean(axis=2)
    chroma = (sm.max(axis=2) - sm.min(axis=2)) - (PAPER.max() - PAPER.min())
    hp = lum - ndi.gaussian_filter(lum, 2.5)
    tex = np.sqrt(ndi.gaussian_filter(hp ** 2, 5))
    mask = np.full(dev.shape, cv2.GC_BGD, np.uint8)
    mask[dev > 4] = cv2.GC_PR_BGD
    mask[(dev > 22) & (tex > 2.2)] = cv2.GC_PR_FGD
    sure = ((dev > 70) | (np.abs(chroma) > 28)) & (tex > 2.6)
    sure = ndi.binary_erosion(sure, iterations=2)
    mask[sure] = cv2.GC_FGD
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    img = np.clip(flat, 0, 255).astype(np.uint8)[..., ::-1].copy()
    cv2.grabCut(img, mask, None, bgd, fgd, 5, cv2.GC_INIT_WITH_MASK)
    obj = (mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)
    obj = ndi.binary_fill_holes(obj)

    def largest(m):
        lab, n = ndi.label(m)
        if not n:
            return m
        sizes = ndi.sum(m, lab, range(1, n + 1))
        return np.isin(lab, 1 + np.flatnonzero(sizes >= sizes.max() * 0.02))

    smooth_dark = (tex < 2.2) & (lum < PAPER.mean() - 4) & ~sure
    lab, n = ndi.label(smooth_dark | ~obj)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    outside = np.isin(lab, border[border > 0])
    obj &= ~(outside & smooth_dark)
    obj = largest(ndi.binary_opening(obj, iterations=2))
    ys, xs = np.nonzero(obj)
    if len(ys):
        hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
        hm = np.zeros(obj.shape, np.uint8)
        cv2.fillConvexPoly(hm, hull, 1)
        lower = np.zeros_like(obj)
        lower[int(np.median(ys)):] = True
        obj |= hm.astype(bool) & lower & ~(outside & smooth_dark)
    obj = ndi.binary_fill_holes(obj)
    alpha = ndi.gaussian_filter(obj.astype(np.float32), 0.7)
    rgba = np.dstack([flat, alpha[..., None] * 255]).clip(0, 255).astype(np.uint8)
    k = (flat / PAPER).mean(axis=2)
    dark = np.clip(1 - k, 0, 1) * (1 - alpha)
    dark = ndi.gaussian_filter(dark, 1.2)
    shadow = Image.fromarray((np.clip(dark, 0, 1) * 255).astype(np.uint8), "L")
    return Image.fromarray(rgba, "RGBA"), shadow
