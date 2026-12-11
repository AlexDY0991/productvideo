"""The finale band: below the CES 2027 plaza the world sinks under a sunset cloud sea (tap 13 climbs into it).

One 9:16 frame painted by Jimeng, as in respace.py but with a kept end only at the top: the guide is the last rows
of the re-spaced strip (sharp), then a blurred colour sketch (dusk desert and river for a short way, clouds closing
in, then a calm cloud sea). The pick is aligned and colour-matched to the kept rows and joined with a seam; the
strip then runs on to the band's bottom (layout.H_END).

python3 build/v3/finale.py guide          -> assets/work/respace/guide_finale.jpg
python3 build/v3/finale.py submit [n]     -> assets/raw/world/FN_sky_v1.png ... (n candidates, default 2)
python3 build/v3/finale.py sheet          -> assets/work/respace/sheet_finale.jpg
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

A, B = 26120, 26540            # kept rows of the re-spaced strip at the top of the band
KEEP = B - A
DUSK, RIVER = "#4A3F3E", "#2F4A5E"
CLOUD, CLOUD_LIT, CLOUD_SHADE = "#E9CDBE", "#F6DFC8", "#A99AAE"


def guide(strip: np.ndarray) -> np.ndarray:
    g = np.zeros((H, W, 3), np.uint8)
    g[:] = hex_bgr(DUSK)
    # the river runs on for a short way, from where it leaves the kept rows
    for y in range(KEEP - FADE, KEEP + 360):
        t = (y - KEEP + FADE) / (360 + FADE)
        x0, x1 = 430 + 80 * t, 700 + 40 * t
        g[y, int(x0):int(x1)] = hex_bgr(RIVER)
    rnd = np.random.default_rng(7)
    # clouds closing in: more and bigger puffs further down, then a solid sea
    for i in range(160):
        y = int(rnd.uniform(KEEP + 140, H))
        d = (y - KEEP - 140) / (H - KEEP - 140)
        if rnd.random() > 0.25 + d:
            continue
        r = int(40 + 160 * d * rnd.uniform(0.6, 1.2))
        x = int(rnd.uniform(-60, W + 60))
        cv2.ellipse(g, (x, y), (int(r * 1.6), r), 0, 0, 360, hex_bgr(CLOUD), -1)
    sea = KEEP + 640
    g[sea:] = hex_bgr(CLOUD)
    for i in range(70):
        y = int(rnd.uniform(sea - 80, H))
        x = int(rnd.uniform(-80, W + 80))
        r = int(rnd.uniform(50, 110))
        col = CLOUD_LIT if rnd.random() < 0.75 else CLOUD_SHADE
        cv2.ellipse(g, (x, y), (int(r * 1.8), r), 0, 0, 360, hex_bgr(col), -1)
    g = cv2.GaussianBlur(g, (0, 0), 22)
    top = strip[A:B].astype(np.float32)
    blur = cv2.GaussianBlur(strip[A:B], (0, 0), 7).astype(np.float32)
    d = (KEEP - 1 - np.arange(KEEP, dtype=np.float32))
    w_sharp = np.clip((d - FADE * 0.5) / (FADE * 0.5), 0, 1)[:, None, None]
    w_img = np.clip((d + FADE * 0.25) / (FADE * 0.75), 0, 1)[:, None, None]
    img = top * w_sharp + blur * (1 - w_sharp)
    g[:KEEP] = np.clip(img * w_img + g[:KEEP].astype(np.float32) * (1 - w_img), 0, 255).astype(np.uint8)
    return g


PROMPT = ("{ref} 是一幅竖向连续长卷最后一段的草图：最上面一段是已经画好的画面（黄昏的沙漠城市、会展中心门前的圆形水池广场和河流，清晰），"
          "下面是模糊的色块构图草图，中间有一小段模糊过渡。请把这一段画完整：最上面清晰的部分保持一模一样，内容、位置、大小和颜色都不变，"
          "并且和下面新画的部分无缝衔接（不能出现水平的接缝或断层）。"
          "往下：黄昏的沙漠、道路和河流继续延伸一小段，然后被一朵朵柔软蓬松的云渐渐盖住，云越来越多、越来越厚；"
          "画面下半部分是一片平静辽阔的云海，云顶被落日余晖染成温暖的橙色、奶油色和浅粉色，云的背光处是淡淡的灰紫色，"
          "云海表面起伏平缓、干净舒展，留出大片安静的区域。云也是哑光黏土和棉花质感的精致微缩模型，与上方画面的材质统一。"
          "视角与参考图相同：约 45 度俯视的轴测视角，看不到天空和地平线，没有太阳。")
NO = ("画面中不要任何文字、字母、数字、logo、招牌文字、水印；不要飞机、直升机、无人机、飞行汽车、热气球、鸟或任何飞行器；"
      "不要玻璃拟态、科幻 HUD、赛博朋克、像素风。")


def load() -> np.ndarray:
    return cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_respaced.png"))


def submit(n: int) -> None:
    import world
    gp = RAW / "FN_sky_guide.png"
    cv2.imwrite(str(gp), cv2.resize(guide(load()), (1440, 2560), interpolation=cv2.INTER_LANCZOS4))
    rid = world.upload(gp)
    p = PROMPT.format(ref=f"{{{{res:{rid}}}}}") + NO
    world.fetch(world.submit([(f"FN_sky_v{v}", p, [f"res:{rid}"], ["--ratio", "9:16"]) for v in range(1, n + 1)]))


def fit(strip: np.ndarray, band: np.ndarray) -> tuple[np.ndarray, dict]:
    Bn = cv2.resize(band, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    ref = strip[A:B - FADE].astype(np.float32)
    info = {}
    for it in range(2):
        dx, dy = shift_of(ref, Bn[:KEEP - FADE])
        info[f"shift{it}"] = [round(dx, 2), round(dy, 2)]
        if max(abs(dx), abs(dy)) > 8:
            raise SystemExit(f"finale: the painted band moved the kept rows ({info}); pick another candidate")
        if max(abs(dx), abs(dy)) < 0.3:
            break
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        Bn = cv2.warpAffine(Bn, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    # colour: the kept rows' mean LAB offset, fading out over the next 600 rows (the clouds keep their own colour)
    Lb = lab(Bn)
    d = (lab(ref) - Lb[:KEEP - FADE]).reshape(-1, 3).mean(axis=0)
    info["lab"] = [round(float(v), 1) for v in d]
    t = np.clip((np.arange(H, dtype=np.float32) - KEEP) / 600, 0, 1)[:, None, None]
    Bn = cv2.cvtColor(np.clip(Lb + d * (1 - t), 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    return Bn, info


def pick() -> Path:
    picks = json.loads(PICKS.read_text()) if PICKS.exists() else {}
    return RAW / picks.get("finale", "FN_sky_v1.png")


def extend(strip: np.ndarray, band: np.ndarray | None = None, log=print) -> np.ndarray:
    """The re-spaced strip cut at A and continued by the finale band (rows A .. A + H)."""
    band = cv2.imread(str(pick())) if band is None else band
    Bn, info = fit(strip, band)
    s = strip.astype(np.float32)
    z = 150
    t0 = KEEP - FADE - 10 - z
    mix, cut = join(s[A + t0:B - FADE - 10], Bn[t0:KEEP - FADE - 10])
    Bn[:t0] = s[A:A + t0]
    Bn[t0:KEEP - FADE - 10] = mix
    info["seam"] = [t0 + int(cut.min()), t0 + int(cut.max())]
    log(f"finale: {info}")
    return np.clip(np.vstack([s[:A], Bn]), 0, 255).astype(np.uint8)


def main() -> None:
    cmd = sys.argv[1]
    WORK.mkdir(parents=True, exist_ok=True)
    if cmd == "guide":
        cv2.imwrite(str(WORK / "guide_finale.jpg"), guide(load()), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif cmd == "submit":
        submit(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
    elif cmd == "sheet":
        strip = load()
        cols = []
        for p in sorted(RAW.glob("FN_sky_v*.png")):
            out = extend(strip, cv2.imread(str(p)))[A - 600:]
            cols.append(cv2.resize(out, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA))
        gap = np.full((cols[0].shape[0], 12, 3), 255, np.uint8)
        cv2.imwrite(str(WORK / "sheet_finale.jpg"), np.hstack(sum([[c, gap] for c in cols], [])[:-1]),
                    [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(WORK / "sheet_finale.jpg")


if __name__ == "__main__":
    main()
