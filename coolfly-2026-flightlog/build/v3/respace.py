"""Re-space the world strip so that every leg is about one phone screen (~2100 strip px).

The stops were laid out unevenly: the first leg ran 1.8 screens over the sea and the desert, while from 数贸会 to
HQ several legs were under half a screen. Each op below replaces the old rows [a, b) of the edited strip (after
build/v3/edits.py) with n new rows:

  * n = 0, a < b : a plain cut in open water, joined with a least-difference seam (stitch.seam).
  * n > 0        : a band painted by Jimeng. The guide is one 9:16 frame: the old rows above a (sharp), a blurred
                   colour sketch of n rows (ground, water, the river from where it leaves the rows above to where
                   it enters the rows below), the old rows from b on (sharp). The model paints the middle and keeps
                   both ends; the result is aligned to the old rows at both ends (so exactly n rows go in), its
                   colour is matched at both ends and it is joined with a least-difference seam inside each end.

Coordinates in build/v3/layout.py and build/v3/journey.py are in the re-spaced strip (Y() maps old -> new; it was
used once to convert them, and waypoints through the new bands were then read off the new strip).

python3 build/v3/respace.py guides [key...]     -> assets/raw/world/RS_<key>_guide.png
python3 build/v3/respace.py submit key [key...] -> two candidates each: assets/raw/world/RS_<key>_v1.png, _v2.png
python3 build/v3/respace.py sheet key           -> assets/work/respace/sheet_<key>.jpg (both candidates in place)
python3 build/v3/respace.py build               -> assets/work/v3_strip_respaced.png (+ a check sheet per op)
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
from stitch import seam  # noqa: E402

RAW = ROOT / "assets" / "raw" / "world"
WORK = ROOT / "assets" / "work" / "respace"
PICKS = RAW / "respace_picks.json"           # key -> chosen candidate file name
W, H = 1080, 1920                           # band frame in strip pixels (uploaded at 1440 x 2560)
FADE = 70                                   # blurred rows at the inner edge of each kept end

GRASS, SAND, SEA, RIVER, LAGOON = "#A9BC8F", "#D9B98A", "#6F9FB8", "#7FAFC4", "#79CFD0"

# a, b: old rows; n: new rows; top/bot: river (x0, x1) where it leaves row a / enters row b
OPS = [
    dict(key="sea", a=1965, b=2195, n=0),                                              # L01: open sea, ship
    dict(key="desert", a=2500, b=3940, n=220, top=(440, 540), bot=(299, 382), ground=SAND,
         # the pick painted the right-hand dune pale: warm it back to the golden sand around it (band coords)
         warm=dict(rect=(330, 600, 1080, 1250), shift=(-12, 8, 19)),
         content="美国西部的沙漠峡谷：金黄色沙丘和红色砂岩，几株仙人掌和低矮灌木；峡谷河从上方流下，转一个弯后流向下方，"
                 "画面下方渐渐接近城郊（棕榈树、公路）。午后暖光。"),                         # L01: canyon to suburbs
    # 2026-12-15: the old farm cut (old 8650-9100 -> 120 rows) is gone; two new stops are painted in its place.
    dict(key="unicorn", a=8420, b=8420, n=1450, top=(548, 655), bot=(548, 655), ground=GRASS,
         content="四月的杭州，春天：河流继续流淌，两岸是嫩绿的草坪、垂柳和盛开的粉色樱花、桃花，河边有石块；左侧那条公路继续向下。"
                 "河的右岸有一个圆形的小广场（浅色石板地面），广场中央的圆形白色基座上立着一座白色的独角兽雕塑"
                 "（独角兽前蹄扬起、昂首向上，鬃毛和尾巴是浅橙色，独角是金色），基座周围是一圈刚发芽的嫩绿幼苗和小花坛，"
                 "广场边有两三张长椅和几盏路灯。画面里没有任何文字，没有人。"),                     # 种子独角兽 (26.04)
    dict(key="insure", a=8890, b=9150, n=1450, top=(250, 345), bot=(345, 490), ground=GRASS,
         content="六月初夏的杭州滨江：河流继续流淌，两岸是浓绿的树、草坪和步道；左侧那条公路继续向下。"
                 "河的右岸有一个干净的圆形停机坪（浅灰色地面，外圈一道白色标线，中间空着），停机坪上方立着一座很大的橙色伞形亭子，"
                 "伞面完整地罩住整个停机坪；停机坪后面是两栋简洁的现代办公楼（一栋白色、一栋浅灰色，楼上没有任何标志和文字），"
                 "两栋楼之间的草坪上有一张小圆桌和两把椅子。画面里没有任何文字，没有人，没有飞行器。"),   # 一揽子保险 (26.06)
    dict(key="dte", a=14275, b=14275, n=1400, top=(286, 668), bot=(286, 668), ground=GRASS,
         bands=[(0.16, 0.70, SEA)], more=[((760, 1018), (760, 1018))],
         content="河流离开上方的欧洲城市码头，汇入一片开阔平静的蓝色海湾（中间这一段，海面开阔，只有一艘很小的货船和两三座很小的礁石），"
                 "然后到达对岸的杭州：绿色的河岸、草坪、几棵柳树和小树林，一条河和右边一条小水渠继续向下，和下方的画面相连。"),  # L06
    dict(key="park", a=15085, b=15085, n=1150, top=(560, 673), bot=(560, 673), ground=GRASS,
         content="中国南方初秋的河岸绿地：河流继续流淌，左岸是草坪、小路和几棵大树；右岸是主题乐园的边缘：草坪、步道、低矮的围栏，"
                 "画面右侧上下都有彩色的过山车轨道，轨道连续自然。河面和河岸上没有人。"),             # L07
    dict(key="forest", a=17800, b=17800, n=550, top=(517, 623), bot=(517, 623), ground="#9C7A4A",
         content="加拿大秋天的森林：红色、橙色的枫树和深绿色的松树，岩石河岸，河流继续流淌。没有人。"),   # L09
    dict(key="shanghai", a=19350, b=19350, n=1450, top=(667, 823), bot=(667, 823), ground=GRASS,
         content="初冬晴天的上海滨江绿地：开阔的草坪、弯曲的步道、成排的落叶树和常绿树，河流蜿蜒流过，河边有芦苇和石块；"
                 "边上有一两栋白色低层建筑。河面、草坪上没有人。"),                                   # L10
    # 2026-12-15: the "campus" (old 19845-20045 -> 1450 rows) and "lake" (+800 rows at old 20765) bands are gone with
    # the 总部 · 杭州 stop, so that 进博会 -> CES 2027 stays about one screen.
]
BY_KEY = {o["key"]: o for o in OPS}


# ---------------------------------------------------------------- coordinates

def Y(y: float) -> float:
    """Old (edited strip) row -> row in the re-spaced strip."""
    off = 0.0
    for o in sorted(OPS, key=lambda o: o["a"]):
        a, b, n = o["a"], o["b"], o["n"]
        if y < a:
            break
        if y < b:
            return a + off + (y - a) * n / (b - a)
        off += n - (b - a)
    return y + off


# ---------------------------------------------------------------- guides

def ends(o: dict) -> tuple[int, int]:
    ct = (H - o["n"]) // 2
    return ct, H - o["n"] - ct


def hex_bgr(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)


def guide(strip: np.ndarray, o: dict) -> np.ndarray:
    a, b, n = o["a"], o["b"], o["n"]
    ct, cb = ends(o)
    g = np.zeros((H, W, 3), np.uint8)
    g[:] = hex_bgr(o["ground"])
    for f0, f1, col in o.get("bands", []):
        g[ct + int(n * f0): ct + int(n * f1)] = hex_bgr(col)
    # rivers: from where each leaves the rows above to where it enters the rows below, a smooth S between
    river = hex_bgr(o.get("water", RIVER))
    y0, y1 = ct - FADE, H - cb + FADE
    for (t0, t1), (b0, b1) in [(o["top"], o["bot"])] + o.get("more", []):
        for y in range(y0, y1):
            t = (y - y0) / max(1, y1 - y0)
            s = 3 * t * t - 2 * t ** 3
            wig = 40 * np.sin(t * np.pi * 2) * (n > 400) * (t0 > 0)
            xa = t0 + (b0 - t0) * s + wig
            xb = t1 + (b1 - t1) * s + wig
            g[y, int(max(0, xa)):int(min(W, xb))] = river
    g = cv2.GaussianBlur(g, (0, 0), 22)
    top = strip[a - ct:a]
    bot = strip[b:b + cb]
    # kept ends: sharp, then blurred over FADE rows next to the sketch, mixed into it
    for part, y0, inner_first in ((top, 0, False), (bot, H - cb, True)):
        hgt = part.shape[0]
        blur = cv2.GaussianBlur(part, (0, 0), 7).astype(np.float32)
        sharp = part.astype(np.float32)
        r = np.arange(hgt, dtype=np.float32)
        d = r if inner_first else (hgt - 1 - r)          # distance from the sketch
        w_sharp = np.clip((d - FADE * 0.5) / (FADE * 0.5), 0, 1)[:, None, None]
        w_img = np.clip((d + FADE * 0.25) / (FADE * 0.75), 0, 1)[:, None, None]
        img = sharp * w_sharp + blur * (1 - w_sharp)
        base = g[y0:y0 + hgt].astype(np.float32)
        g[y0:y0 + hgt] = np.clip(img * w_img + base * (1 - w_img), 0, 255).astype(np.uint8)
    return g


def load_strip() -> np.ndarray:
    import edits
    return edits.apply(cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_full.png")))


PROMPT = ("{ref} 是一幅竖向连续长卷中的一段草图：最上面一段和最下面一段是已经画好的画面（清晰），中间是模糊的色块构图草图，"
          "清晰部分和草图之间各有一小段模糊过渡。请把这一段画完整：最上面和最下面清晰的部分保持一模一样，内容、位置、大小和颜色都不变；"
          "中间按照色块的位置安排水面、河流和地面，画成精致的微缩模型地形，并且和上下两部分无缝衔接、连续自然"
          "（河流、道路、草地、岸线都连续，不能出现水平的接缝或断层）。"
          "视角与参考图完全相同：约 45 度俯视的轴测视角，整幅画面从上到下比例一致，没有近大远小的透视纵深，没有雾，没有天空。")


def submit(keys: list[str]) -> None:
    import world
    strip = load_strip()
    jobs = []
    for k in keys:
        o = BY_KEY[k]
        gp = RAW / f"RS_{k}_guide.png"
        cv2.imwrite(str(gp), cv2.resize(guide(strip, o), (1440, 2560), interpolation=cv2.INTER_LANCZOS4))
        rid = world.upload(gp)
        p = PROMPT.format(ref=f"{{{{res:{rid}}}}}") + world.LOOK + "中间新画的内容：" + o["content"] + world.NO
        jobs += [(f"RS_{k}_v{v}", p, [f"res:{rid}"], ["--ratio", "9:16"]) for v in (1, 2)]
    res = world.submit(jobs)
    world.fetch(res)


# ---------------------------------------------------------------- splicing

def lab(im: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)


def shift_of(ref: np.ndarray, cur: np.ndarray) -> tuple[float, float]:
    """(dx, dy) such that cur(x, y) ~ ref(x - dx, y - dy)."""
    a = cv2.cvtColor(ref.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    b = cv2.cvtColor(cur.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    win = cv2.createHanningWindow((a.shape[1], a.shape[0]), cv2.CV_32F)
    (dx, dy), _ = cv2.phaseCorrelate(a, b, win)
    return dx, dy


def warm(B: np.ndarray, rect: tuple, shift: tuple) -> np.ndarray:
    """Shift pale, low-chroma sand inside rect towards golden sand by `shift` (dL, da, db), with a soft mask."""
    x0, y0, x1, y1 = rect
    L = lab(B)
    sub = L[y0:y1, x0:x1]
    chroma_b = sub[..., 2] - 128
    m = np.clip((27 - chroma_b) / 10, 0, 1) * np.clip((sub[..., 0] - 140) / 20, 0, 1)
    edge = np.zeros_like(m)
    edge[20:-20, 20:None if x1 >= W else -20] = 1          # no fade where rect meets the strip's edge
    m = cv2.GaussianBlur(m * cv2.GaussianBlur(edge, (0, 0), 12), (0, 0), 6)[..., None]
    sub += np.array(shift, np.float32) * m
    L[y0:y1, x0:x1] = sub
    return cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)


def fit_band(strip: np.ndarray, o: dict, band: np.ndarray) -> tuple[np.ndarray, dict]:
    """Resize, align (both ends) and colour-match a painted band to the old rows it replaces."""
    a, b = o["a"], o["b"]
    ct, cb = ends(o)
    B = cv2.resize(band, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
    if "warm" in o:
        B = warm(B, **o["warm"])
    top_ref, bot_ref = strip[a - ct:a - FADE].astype(np.float32), strip[b + FADE:b + cb].astype(np.float32)
    info = {}
    for it in range(2):
        st = shift_of(top_ref, B[:ct - FADE])
        sb = shift_of(bot_ref, B[H - cb + FADE:])
        info[f"shift{it}"] = [round(v, 2) for v in (*st, *sb)]
        if max(abs(v) for v in (*st, *sb)) > 8:
            raise SystemExit(f"respace {o['key']}: the painted band moved a kept end ({info}); pick another candidate")
        if max(abs(v) for v in (*st, *sb)) < 0.3:
            break
        # per-row shift, linear between the two ends' centres; sample B at (x + dx(y), y + dy(y))
        yc_t, yc_b = (ct - FADE) / 2, H - (cb - FADE) / 2
        yy = np.arange(H, dtype=np.float32)
        t = np.clip((yy - yc_t) / (yc_b - yc_t), 0, 1)
        dx = st[0] + (sb[0] - st[0]) * t
        dy = st[1] + (sb[1] - st[1]) * t
        mx = np.tile(np.arange(W, dtype=np.float32), (H, 1)) + dx[:, None]
        my = np.repeat(yy[:, None], W, axis=1) + dy[:, None]
        B = cv2.remap(B, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # colour: mean LAB offset at each end, linear in between
    Lb = lab(B)
    d_top = (lab(top_ref) - Lb[:ct - FADE]).reshape(-1, 3).mean(axis=0)
    d_bot = (lab(bot_ref) - Lb[H - cb + FADE:]).reshape(-1, 3).mean(axis=0)
    info["lab_top"], info["lab_bot"] = [round(float(v), 1) for v in d_top], [round(float(v), 1) for v in d_bot]
    yy = np.arange(H, dtype=np.float32)
    t = np.clip((yy - ct) / max(1, H - cb - ct), 0, 1)[:, None, None]
    Lb = Lb + d_top * (1 - t) + d_bot * t
    B = cv2.cvtColor(np.clip(Lb, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    return B, info


def join(above: np.ndarray, below: np.ndarray, feather: int = 14) -> tuple[np.ndarray, np.ndarray]:
    """Blend two images of the same rows along a least-difference seam. Returns blend and seam rows."""
    cut = seam(above.astype(np.float32), below.astype(np.float32))
    h = above.shape[0]
    yy = np.arange(h, dtype=np.float32)[:, None]
    w = np.clip((yy - cut[None, :] + feather / 2) / feather, 0, 1)[..., None]
    return above * (1 - w) + below * w, cut


def splice(strip: np.ndarray, o: dict, band: np.ndarray | None) -> tuple[np.ndarray, dict]:
    """The new rows that take the place of strip[a - ct : b + cb] (for a cut: strip[a - 40 : b + 40])."""
    a, b = o["a"], o["b"]
    s = strip.astype(np.float32)
    if o["n"] == 0:
        h = 40
        mid, cut = join(s[a - h:a + h], s[b - h:b + h])
        return mid, dict(seam=[int(cut.min()), int(cut.max())])
    ct, cb = ends(o)
    B, info = fit_band(strip, o, band)
    # seams inside the sharp part of each kept end, close to the new rows
    z = 150
    t0 = ct - FADE - 10 - z
    top_mix, c1 = join(s[a - ct + t0:a - FADE - 10], B[t0:ct - FADE - 10])
    b0 = H - cb + FADE + 10
    bot_mix, c2 = join(B[b0:b0 + z], s[b + FADE + 10:b + FADE + 10 + z])
    B[t0:ct - FADE - 10] = top_mix
    B[b0:b0 + z] = bot_mix
    B[:t0] = s[a - ct:a - ct + t0]
    B[b0 + z:] = s[b + FADE + 10 + z:b + cb]
    info["seams"] = [t0 + int(c1.min()), t0 + int(c1.max()), b0 + int(c2.min()), b0 + int(c2.max())]
    return B, info


def pick(key: str) -> Path:
    picks = json.loads(PICKS.read_text()) if PICKS.exists() else {}
    return RAW / picks.get(key, f"RS_{key}_v1.png")


def apply(strip: np.ndarray, log=print) -> np.ndarray:
    """Re-space an edited strip (BGR uint8). Ops are applied from the bottom up so old rows stay valid."""
    out = strip.astype(np.float32)
    for o in sorted(OPS, key=lambda o: -o["a"]):
        a, b = o["a"], o["b"]
        if o["n"] == 0:
            mid, info = splice(strip, o, None)
            out = np.vstack([out[:a - 40], mid, out[b + 40:]])
        else:
            band = cv2.imread(str(pick(o["key"])))
            mid, info = splice(strip, o, band)
            ct, cb = ends(o)
            out = np.vstack([out[:a - ct], mid, out[b + cb:]])
        log(f"respace {o['key']}: {info}")
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- review sheets

def in_place(strip: np.ndarray, o: dict, band: np.ndarray, margin: int = 500) -> np.ndarray:
    """The spliced band with `margin` old rows above and below, seams marked at the edge."""
    mid, info = splice(strip, o, band)
    ct, cb = ends(o)
    a, b = o["a"], o["b"]
    col = np.vstack([strip[a - ct - margin:a - ct], mid, strip[b + cb:b + cb + margin]]).astype(np.uint8).copy()
    for yy in (margin + ct, margin + ct + o["n"]):
        cv2.line(col, (0, yy), (24, yy), (0, 0, 255), 3)
        cv2.line(col, (W - 24, yy), (W, yy), (0, 0, 255), 3)
    return col


def sheet(key: str) -> Path:
    strip = load_strip()
    o = BY_KEY[key]
    cols = []
    for v in (1, 2):
        p = RAW / f"RS_{key}_v{v}.png"
        if p.exists():
            cols.append(cv2.resize(in_place(strip, o, cv2.imread(str(p))), None, fx=0.5, fy=0.5,
                                   interpolation=cv2.INTER_AREA))
    gap = np.full((cols[0].shape[0], 16, 3), 255, np.uint8)
    WORK.mkdir(parents=True, exist_ok=True)
    out = WORK / f"sheet_{key}.jpg"
    cv2.imwrite(str(out), np.hstack(sum([[c, gap] for c in cols], [])[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return out


def main() -> None:
    cmd, keys = sys.argv[1], sys.argv[2:]
    if cmd == "guides":
        strip = load_strip()
        WORK.mkdir(parents=True, exist_ok=True)
        for k in keys or [o["key"] for o in OPS if o["n"]]:
            cv2.imwrite(str(WORK / f"guide_{k}.jpg"), guide(strip, BY_KEY[k]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    elif cmd == "submit":
        submit(keys)
    elif cmd == "sheet":
        for k in keys:
            print(sheet(k))
    elif cmd == "build":
        out = apply(load_strip())
        cv2.imwrite(str(ROOT / "assets" / "work" / "v3_strip_respaced.png"), out)
        print("respaced strip", out.shape)


if __name__ == "__main__":
    main()
