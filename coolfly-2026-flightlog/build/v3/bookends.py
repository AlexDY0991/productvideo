"""Bookends of the world, after the reference pack's opening and closing pages.

Opening: above the cover, two Jimeng bands of dawn cloud sea (PR1 grows out of the cover's morning mist, PR2 out
of PR1's top). The title poster and the preface sit on them; scrolling down, the clouds open onto the world.
Closing: one more band below the finale band, where the clouds open onto a calm, light stretch for the ending lines
(FS: a dusk sky over a far horizon and still water, after the reference's ending; FC: still water seen from above;
FT1, the first try, was a sea of puffs and made the lines hard to read).

Each band is one 9:16 frame painted from a guide, as in finale.py: a kept end (KEEP sharp rows of what it joins)
and a blurred colour sketch for the rest. The pick is aligned and colour-matched to the kept rows and joined with a
seam inside them. World coordinates do not move: the opening lives at negative y (layout.TOP .. 0).

python3 build/v3/bookends.py submit PR1 FT1    -> assets/raw/world/BE_PR1_v1.png ... (2 candidates each)
python3 build/v3/bookends.py sheet PR1          -> assets/work/respace/sheet_PR1.jpg
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build" / "v3"))
sys.path.insert(0, str(ROOT / "build" / "jimeng"))
from respace import FADE, H, PICKS, RAW, WORK, W, hex_bgr, join, lab, shift_of  # noqa: E402
import layout as L  # noqa: E402

KEEP = 420
NEW = H - KEEP                   # rows each band adds
DAWN = dict(base="#DDE3E9", cloud="#EEF0F1", lit="#FDF8F0", shade="#CCD4DD")
DUSK = dict(base="#E3C3B5", cloud="#EACDBD", lit="#F8E3CC", shade="#C4B0B9")

STYLE = ("云也是哑光黏土和棉花质感的精致微缩模型，与参考图里已画好部分的材质统一。"
         "视角与参考图相同：约 45 度俯视的轴测视角，看不到天空和地平线，没有太阳。")
KEEP_BOTTOM = ("{ref} 是一幅竖向连续长卷最开头一段的草图：最下面一段是已经画好的画面（清晰），上面是模糊的色块构图草图，"
               "中间有一小段模糊过渡。请把这一段画完整：最下面清晰的部分保持一模一样，内容、位置、大小和颜色都不变，"
               "并且和上面新画的部分无缝衔接（不能出现水平的接缝或断层）。")
KEEP_TOP = ("{ref} 是一幅竖向连续长卷最后一段的草图：最上面一段是已经画好的画面（清晰），下面是模糊的色块构图草图，"
            "中间有一小段模糊过渡。请把这一段画完整：最上面清晰的部分保持一模一样，内容、位置、大小和颜色都不变，"
            "并且和下面新画的部分无缝衔接（不能出现水平的接缝或断层）。")
NO = ("画面中不要任何文字、字母、数字、logo、招牌文字、水印；不要飞机、直升机、无人机、飞行汽车、热气球、鸟或任何飞行器；"
      "不要建筑、道路和人；不要玻璃拟态、科幻 HUD、赛博朋克、像素风。")

BANDS = {
    "PR1": dict(kept="bottom", pal=DAWN, sea=0.55, prompt=KEEP_BOTTOM + (
        "往上：海面上的晨雾慢慢升起，变成一朵朵柔软蓬松的云，越往上云越多、越厚；画面上半部分是一片平静辽阔的云海。"
        "清晨的柔和天光，云是白色、珍珠灰和淡淡的浅蓝，向光处带一点浅金和浅粉的晨曦。"
        "云海表面起伏平缓、干净舒展，留出大片安静的区域。")),
    "PR2": dict(kept="bottom", pal=DAWN, sea=1.0, prompt=KEEP_BOTTOM + (
        "往上整幅都是一片平静辽阔的清晨云海，与最下面已画好的云海连成一片。云是白色、珍珠灰和淡淡的浅蓝，"
        "向光处带一点浅金和浅粉的晨曦。画面上面三分之二尤其平静、干净：云顶平缓，留出大片安静的浅色区域"
        "（这里之后要放标题和文字），只在左右两侧有几朵稍高的云。")),
    # the ending, second try: the ending lines need a calm, plain stretch (FT1's puffs made them hard to read)
    "FS": dict(kept="top", sketch="sky", style="plain", prompt=KEEP_TOP + (
        "往下：上面的云海在画面上部很快散开、变薄，像从云层里穿出来；下面豁然开朗，是黄昏时分辽阔、平静的天空和远方的地平线。"
        "天空占画面中间的大部分，非常干净、平静，没有云或只有极淡的一两缕薄云，颜色很浅：上方是奶油白和浅杏色，"
        "越接近地平线越暖，是柔和的浅橙和浅粉。太阳很低，接近地平线，是一团柔和的浅金色光晕，不刺眼。"
        "地平线在画面靠下的位置，远处是几道很低、很淡的灰紫色黏土山峦剪影；地平线以下是一片平静如镜的水面，"
        "倒映着浅色的天光和一道柔和的落日倒影，几乎没有波纹。整体是高调、明亮、柔和的浅色画面，"
        "（天空和水面之后要放结尾的文字，所以必须平静、干净、颜色浅）。")),
    "FC": dict(kept="top", sketch="sea", style="plain", prompt=KEEP_TOP + (
        "往下：上面的云海在画面上部很快散开、变薄，露出下面一片辽阔、平静如镜的海面，与上面的云层自然衔接。"
        "视角与上面已画好的部分相同，是约 45 度的俯视，看不到天空和地平线。海面几乎没有波纹，像一整块柔和的丝绸，"
        "颜色很浅：奶油白、浅杏色和淡淡的浅粉，被傍晚的天光照亮，中间有一道更亮的柔和倒影。"
        "只在画面最下面的左右两角各有一小座很低的黏土小岛或几块礁石，其余大片海面完全空着"
        "（这里之后要放结尾的文字，所以必须平静、干净、颜色浅）。整体是高调、明亮、柔和的浅色画面。")),
    "FT1": dict(kept="top", pal=DUSK, sea=1.0, prompt=KEEP_TOP + (
        "往下继续是一片平静辽阔的云海，与上面已画好的云海连成一片。云顶被落日余晖染成温暖的橙色、奶油色和浅粉色，"
        "云的背光处是淡淡的灰紫色。越往下越平静、干净，留出大片安静的区域（这里之后要放结尾的文字），"
        "只在左右两侧有几朵稍高的云。")),
}


CLOSING = "FS"                   # the ending band in use (see respace_picks.json)
SKY = dict(top="#F7EDE2", low="#F6D2B2", sun="#FFF1D6", hill="#CDB2B2", water="#F2DCCB", glint="#FBEAD3")
SEA = dict(water="#F2DFD2", glint="#FAEBDD", rock="#B9A79F")
PLAIN = "整幅画是哑光黏土和棉花质感的精致微缩模型风格，材质、光线和色调与参考图里已画好的部分统一。"


def pick_path(key: str) -> Path:
    picks = json.loads(PICKS.read_text()) if PICKS.exists() else {}
    return RAW / picks.get(key, f"BE_{key}_v1.png")


def sketch(pal: dict, sea: float, seed: int) -> np.ndarray:
    """Blurred colour sketch of a cloud sea, densest at row 0 (the far end from the kept rows)."""
    g = np.zeros((H, W, 3), np.uint8)
    g[:] = hex_bgr(pal["base"])
    rnd = np.random.default_rng(seed)
    solid = int(NEW * sea)                       # rows from the far end that are solid cloud sea
    g[:solid] = hex_bgr(pal["cloud"])
    for _ in range(170):
        y = int(rnd.uniform(0, NEW))
        d = 1 - y / NEW                          # 1 at the far end, 0 at the kept rows
        if rnd.random() > 0.3 + d:
            continue
        r = int(40 + 130 * rnd.uniform(0.6, 1.2) * (0.5 + d))
        x = int(rnd.uniform(-80, W + 80))
        col = pal["lit"] if rnd.random() < 0.85 else pal["shade"]
        cv2.ellipse(g, (x, y), (int(r * 1.8), r), 0, 0, 360, hex_bgr(col), -1)
    return cv2.GaussianBlur(g, (0, 0), 22)


def place_kept(g: np.ndarray, kept: np.ndarray, at_bottom: bool) -> np.ndarray:
    """Kept rows into the sketch: sharp, then blurred over FADE rows next to the sketch, mixed into it."""
    blur = cv2.GaussianBlur(kept, (0, 0), 7).astype(np.float32)
    r = np.arange(KEEP, dtype=np.float32)
    d = r if at_bottom else (KEEP - 1 - r)       # distance from the sketch
    w_sharp = np.clip((d - FADE * 0.5) / (FADE * 0.5), 0, 1)[:, None, None]
    w_img = np.clip((d + FADE * 0.25) / (FADE * 0.75), 0, 1)[:, None, None]
    img = kept.astype(np.float32) * w_sharp + blur * (1 - w_sharp)
    y0 = H - KEEP if at_bottom else 0
    base = g[y0:y0 + KEEP].astype(np.float32)
    g[y0:y0 + KEEP] = np.clip(img * w_img + base * (1 - w_img), 0, 255).astype(np.uint8)
    return g


def sketch_open(kind: str) -> np.ndarray:
    """Colour sketch for the ending: a short band of thinning clouds under the kept rows, then a plain calm area
    (a dusk sky over a far horizon and still water, or still water seen from above)."""
    g = np.zeros((H, W, 3), np.uint8)
    rows = np.arange(H, dtype=np.float32)
    if kind == "sky":
        top, low = np.array(hex_bgr(SKY["top"]), np.float32), np.array(hex_bgr(SKY["low"]), np.float32)
        hz = 1560
        u = np.clip((rows - 600) / (hz - 600), 0, 1)[:, None]
        g[:] = (top * (1 - u) + low * u).astype(np.uint8)[:, None, :]
        g[hz:] = hex_bgr(SKY["water"])
        cv2.ellipse(g, (540, hz - 10), (150, 120), 0, 0, 360, hex_bgr(SKY["sun"]), -1)
        for x0, x1, hgt in ((-60, 420, 70), (300, 620, 40), (640, 1140, 85)):
            pts = np.array([[x0, hz], [(x0 + x1) // 2, hz - hgt], [x1, hz]], np.int32)
            cv2.fillPoly(g, [pts], hex_bgr(SKY["hill"]))
        cv2.rectangle(g, (470, hz + 20), (610, H), hex_bgr(SKY["glint"]), -1)
    else:
        g[:] = hex_bgr(SEA["water"])
        cv2.rectangle(g, (360, 640), (720, H), hex_bgr(SEA["glint"]), -1)
        for cx in (40, 1040):
            cv2.ellipse(g, (cx, H - 70), (130, 60), 0, 0, 360, hex_bgr(SEA["rock"]), -1)
    rnd = np.random.default_rng(len(kind))
    for _ in range(46):                          # the clouds thinning out under the kept rows
        y = int(rnd.uniform(KEEP - 40, 640))
        r = int(rnd.uniform(50, 120) * (1.2 - (y - KEEP) / 400))
        if r < 20:
            continue
        x = int(rnd.uniform(-80, W + 80))
        cv2.ellipse(g, (x, y), (int(r * 1.8), r), 0, 0, 360, hex_bgr(DUSK["lit"] if rnd.random() < .8 else DUSK["shade"]), -1)
    return cv2.GaussianBlur(g, (0, 0), 18)


def guide(key: str, kept: np.ndarray) -> np.ndarray:
    b = BANDS[key]
    if "sketch" in b:
        g = sketch_open(b["sketch"])
    else:
        g = sketch(b["pal"], b["sea"], seed=len(key) * 7 + ord(key[-1]))
        if b["kept"] == "top":
            g = g[::-1].copy()                   # sketch densest at the bottom
    return place_kept(g, kept, at_bottom=b["kept"] == "bottom")


def fit(kept: np.ndarray, band: np.ndarray, at_bottom: bool, key: str) -> tuple[np.ndarray, dict]:
    Bn = cv2.resize(band, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    if at_bottom:                                # compare the sharp part of the kept rows only
        ref, sl = kept[FADE:].astype(np.float32), slice(H - KEEP + FADE, H)
    else:
        ref, sl = kept[:KEEP - FADE].astype(np.float32), slice(0, KEEP - FADE)
    info = {}
    for it in range(2):
        dx, dy = shift_of(ref, Bn[sl])
        info[f"shift{it}"] = [round(dx, 2), round(dy, 2)]
        if max(abs(dx), abs(dy)) > 8:
            raise SystemExit(f"{key}: the painted band moved the kept rows ({info}); pick another candidate")
        if max(abs(dx), abs(dy)) < 0.3:
            break
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        Bn = cv2.warpAffine(Bn, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    Lb = lab(Bn)
    d = (lab(ref) - Lb[sl]).reshape(-1, 3).mean(axis=0)
    info["lab"] = [round(float(v), 1) for v in d]
    rows = np.arange(H, dtype=np.float32)
    dist = (H - KEEP - rows) if at_bottom else (rows - KEEP)     # rows into the new part
    t = np.clip(dist / 600, 0, 1)[:, None, None]
    Bn = cv2.cvtColor(np.clip(Lb + d * (1 - t), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    return Bn, info


def grow(img: np.ndarray, key: str, band: np.ndarray | None = None, log=print) -> np.ndarray:
    """img continued by band `key` on its kept side (above for kept=bottom, below for kept=top)."""
    at_bottom = BANDS[key]["kept"] == "bottom"
    kept = img[:KEEP] if at_bottom else img[-KEEP:]
    band = cv2.imread(str(pick_path(key))) if band is None else band
    Bn, info = fit(kept, band, at_bottom, key)
    s = img.astype(np.float32)
    z = 150
    if at_bottom:
        # seam inside the kept rows, just below where they meet the new ones
        r0 = H - KEEP + FADE + 10
        mix, cut = join(Bn[r0:r0 + z], s[FADE + 10:FADE + 10 + z])
        info["seam"] = [r0 + int(cut.min()), r0 + int(cut.max())]
        log(f"{key}: {info}")
        return np.clip(np.vstack([Bn[:r0], mix, s[FADE + 10 + z:]]), 0, 255).astype(np.uint8)
    t0 = KEEP - FADE - 10 - z
    n = img.shape[0]
    mix, cut = join(s[n - KEEP + t0:n - FADE - 10], Bn[t0:KEEP - FADE - 10])
    info["seam"] = [t0 + int(cut.min()), t0 + int(cut.max())]
    log(f"{key}: {info}")
    return np.clip(np.vstack([s[:n - KEEP + t0], mix, Bn[KEEP - FADE - 10:]]), 0, 255).astype(np.uint8)


PAPER_BGR = hex_bgr("#F3F0EA")      # plain paper for the preface, between the dawn clouds and the morning mist
SKY_STRETCH = (740, 1130, 700)       # FS band rows of plain dusk sky, stretched by 700 rows for the ending lines


def paper(h: int, w: int, seed: int = 7) -> np.ndarray:
    """Plain warm paper: a flat colour, a faint low-frequency mottle and a fine grain (keeps JPEG from banding)."""
    rnd = np.random.default_rng(seed)
    low = cv2.resize(cv2.GaussianBlur(rnd.normal(0, 1, (h // 16 + 2, w // 16 + 2)).astype(np.float32), (0, 0), 3),
                     (w, h), interpolation=cv2.INTER_CUBIC)
    low *= 1.6 / (low.std() + 1e-6)
    grain = rnd.normal(0, 1.4, (h, w)).astype(np.float32)
    return np.array(PAPER_BGR, np.float32)[None, None, :] + (low + grain)[..., None]


def lay_paper(img: np.ndarray, y0: int, y1: int, fade: int) -> np.ndarray:
    """Rows y0..y1 (world y; img row = y - layout.TOP) fade into plain paper over `fade` rows at both ends."""
    r0, r1 = y0 - L.TOP, y1 - L.TOP
    part = img[r0:r1].astype(np.float32)
    d = np.arange(r1 - r0, dtype=np.float32)
    a = np.clip(np.minimum(d, r1 - r0 - 1 - d) / fade, 0, 1)
    a = (a * a * (3 - 2 * a))[:, None, None]
    out = img.copy()
    out[r0:r1] = np.clip(part * (1 - a) + paper(r1 - r0, img.shape[1]) * a, 0, 255).astype(np.uint8)
    return out


def stretch_sky(img: np.ndarray, band0: int) -> np.ndarray:
    """Make room for the ending lines: the plain sky rows of the FS band (band row 0 = img row band0) re-drawn
    taller, as their smooth gradient plus fresh grain (stretching the grain itself would streak)."""
    a, z, extra = SKY_STRETCH
    src = img[band0 + a:band0 + z].astype(np.float32)
    smooth = cv2.GaussianBlur(src, (0, 0), sigmaX=40, sigmaY=12)
    tall = cv2.resize(smooth, (img.shape[1], z - a + extra), interpolation=cv2.INTER_LINEAR)
    grain = np.random.default_rng(3).normal(0, 1.2, tall.shape[:2]).astype(np.float32)[..., None]
    tall = np.clip(tall + grain, 0, 255).astype(np.uint8)
    return np.vstack([img[:band0 + a], tall, img[band0 + z:]])


def opening(strip: np.ndarray, log=print) -> np.ndarray:
    out = grow(grow(strip, "PR1", log=log), "PR2", log=log)
    return lay_paper(out, *L.PAPER_Y, L.PAPER_FADE)


def closing(strip: np.ndarray, log=print) -> np.ndarray:
    out = grow(strip, CLOSING, log=log)
    return stretch_sky(out, strip.shape[0] - KEEP) if CLOSING == "FS" else out


def base() -> np.ndarray:
    """The world as assets.py bakes it before the bookends: edited, re-spaced, with the finale band."""
    import edits
    import finale
    import respace
    return finale.extend(respace.apply(edits.apply(cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_full.png")))),
                         log=lambda *_: None)


def kept_for(key: str, world: np.ndarray) -> np.ndarray:
    if key == "PR1":
        return world[:KEEP]
    if key == "PR2":
        return grow(world[:H], "PR1", log=lambda *_: None)[:KEEP]
    return world[-KEEP:]


def submit(keys: list[str]) -> None:
    import world as J
    w = base()
    jobs = []
    for key in keys:
        gp = RAW / f"BE_{key}_guide.png"
        cv2.imwrite(str(gp), cv2.resize(guide(key, kept_for(key, w)), (1440, 2560), interpolation=cv2.INTER_LANCZOS4))
        rid = J.upload(gp)
        style = PLAIN if BANDS[key].get("style") == "plain" else STYLE
        p = BANDS[key]["prompt"].format(ref=f"{{{{res:{rid}}}}}") + style + NO
        jobs += [(f"BE_{key}_v{v}", p, [f"res:{rid}"], ["--ratio", "9:16"]) for v in (1, 2)]
    J.fetch(J.submit(jobs))


def sheet(key: str) -> Path:
    w = base()
    cols = []
    for p in sorted(RAW.glob(f"BE_{key}_v*.png")):
        if BANDS[key]["kept"] == "bottom":
            src = w[:H] if key == "PR1" else grow(w[:H], "PR1", log=lambda *_: None)
            out = grow(src, key, cv2.imread(str(p)))[:NEW + 600]
        else:
            out = grow(w, key, cv2.imread(str(p)))[-(NEW + 600):]
        cols.append(cv2.resize(out, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA))
    gap = np.full((cols[0].shape[0], 12, 3), 255, np.uint8)
    out = WORK / f"sheet_{key}.jpg"
    cv2.imwrite(str(out), np.hstack(sum([[c, gap] for c in cols], [])[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return out


def main() -> None:
    cmd = sys.argv[1]
    WORK.mkdir(parents=True, exist_ok=True)
    if cmd == "guide":
        w = base()
        for key in sys.argv[2:]:
            cv2.imwrite(str(WORK / f"guide_{key}.jpg"), guide(key, kept_for(key, w)), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif cmd == "submit":
        submit(sys.argv[2:])
    elif cmd == "sheet":
        for key in sys.argv[2:]:
            print(sheet(key))


if __name__ == "__main__":
    main()
