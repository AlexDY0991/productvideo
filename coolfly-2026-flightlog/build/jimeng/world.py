"""Round 3: one continuous miniature world, generated tile by tile down a river.

Tile 0 is generated from the style anchor. Every later tile is a continuation: a guide image
whose top part is the bottom of the chosen previous tile and whose lower part is a rough
colour layout (river + ground colour of the next zone). The overlap is aligned and feathered
when the strip is stitched (build/v3/stitch.py).

python3 build/jimeng/world.py t0                      -> assets/raw/world/T00_v1.png, _v2.png
python3 build/jimeng/world.py next 1 assets/raw/world/T00_v1.png
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scenes_round1 import ANCHOR, CLI, PID, node_create  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "assets" / "raw" / "world"
LOG = ROOT / "notes" / "jimeng_world_submit.jsonl"
OVERLAP = 0.34                       # share of the tile height taken from the previous tile
FADE = float(os.environ.get("FADE", "0.07"))                         # soft zone at the bottom of that share

LOOK = ("哑光黏土与树脂质感的微缩模型世界，柔和的棚拍光，从高空俯视约 45 度的轴测视角。"
        "整个画面从上到下都清晰对焦，没有景深虚化，没有移轴模糊。"
        "画面是一幅竖向连续长卷的一段：地形一直延伸到画面四边之外，没有圆形底座、没有模型边缘、没有天空、没有地平线、没有纯色背景。"
        "一条蜿蜒的河流贯穿画面，从顶部流入、从底部流出。配色明亮通透、克制：奶白、浅灰、自然的绿与水蓝，少量品牌橙 #FF5A00 点缀。"
        "所有建筑、树木、人物都是同一比例的精致微缩模型，人物是很小的人偶。")
NO = ("画面中不要任何文字、字母、数字、logo、招牌文字、水印；不要飞机、直升机、无人机、飞行汽车、热气球或任何飞行器；"
      "不要玻璃拟态、科幻 HUD、赛博朋克、像素风、渐变背景。")

GRASS, SAND, SEA, RIVER, SNOW = "#A9BC8F", "#D9B98A", "#7FAFC4", "#86B4C6", "#E6EAEE"
TILES = {
    0: dict(content="清晨的杭州。画面上方三分之一是宽阔平静的江面，江面远处有一层很淡的晨雾（干净留白，只有这里可以有雾）；"
                    "中下部是江边一座现代简洁的科技公司园区：白色低层建筑、一个小机库（门半开）、整齐的草坪和几棵树；"
                    "江岸边有一个圆形起降坪，只有一圈橙色圆环标识，坪上空着。园区里没有人。一条河从园区旁边继续向画面底部流去。"),
    1: dict(content="河流向下流出杭州，两岸的绿地和树木渐渐变少，河面越来越宽，汇入一片开阔平静的蓝色大海（画面中部），"
                    "海面上只有几座很小的礁石岛和一艘很小的集装箱货船；画面最下部是对岸：一片干燥的金黄色沙漠海岸，"
                    "红色岩石和沙丘，一条峡谷河从海岸向画面底部流去。",
            ground=GRASS, river=RIVER, bands=[(0.12, 0.78, SEA), (0.78, 1.0, SAND)], exit=0.5, width=0.14),
    2: dict(content="美国西部沙漠：金黄色沙丘、红色砂岩、仙人掌和低矮灌木，一条清澈的峡谷河蜿蜒穿过；画面下部出现拉斯维加斯城郊："
                    "一条公路、成排的棕榈树、几座低矮的现代建筑和停车场。午后暖光。",
            ground=SAND, river=RIVER, bands=[(0.6, 1.0, "#CDB28C")], exit=0.36, width=0.12),
    3: dict(content="拉斯维加斯，黄昏，光线是温暖的橙粉色。画面中部是一座大型现代会展中心，屋顶被整齐地切开，能看到室内展厅："
                    "一排排展位、温暖的灯光、很多很小的参观者人偶；展厅中央有一个很大的圆形空展台（台面上空着，周围留出空地）。"
                    "会展中心外有棕榈树、停车场和暖色霓虹灯带，河流从会展中心旁边流过，河边有一小片空的河滩平台。参观者都在室内。",
            ground="#C9A57E", river="#6E9DB5", bands=[(0.15, 0.85, "#D8D2C8")], exit=0.66, width=0.11),
    4: dict(content="光线从上到下由黄昏渐渐过渡到冬天的夜晚。沙漠渐渐退去，河流汇入一片平静的夜色海湾，海面映着暖色的灯光；"
                    "画面下部是对岸：被白雪覆盖的北方田野和几座灰瓦白墙的小村落，屋檐挂着红灯笼，河面结着薄冰。",
            ground="#C9A57E", river="#5F7F9A", bands=[(0.1, 0.55, "#4F6A85"), (0.55, 1.0, "#C9D2DC")], exit=0.4, width=0.12),
    5: dict(content="冬夜的雪地，细雪飘落，夜色是深蓝色，灯光温暖。画面中部是一座露天舞台，舞台上有几道柔和的光柱，舞台两侧有冰雕和红灯笼；"
                    "舞台正前方是一大片平整开阔的雪地（空着）；观众席在画面一侧很远的地方，观众是很小的人偶，和雪地之间有围栏隔开。"
                    "结冰的河流从舞台旁边流过。",
            ground="#B8C3D0", river="#5F7F9A", bands=[(0.2, 0.8, "#AEB8C6")], exit=0.62, width=0.11),
    6: dict(content="光线从上到下由冬夜渐渐变成明亮的清晨，再到初夏的白天。积雪慢慢融化，露出嫩绿的田野和开花的果树（粉白色的花），"
                    "河面的冰融化成清澈的流水；画面下部是初夏的大片绿色农田、红色谷仓和白色篱笆。",
            ground="#C9D2DC", river=RIVER, bands=[(0.35, 0.65, "#B9CFA0"), (0.65, 1.0, GRASS)], exit=0.36, width=0.12),
    7: dict(content="美国中西部夏天的草地机场（航展），晴天：一条笔直的绿色草坪跑道，跑道边整齐地停着几架经典的老式螺旋桨小飞机（只停在地上），"
                    "几顶白色的展览帐篷，其中一顶帐篷前有一个空着的展台；远处有很多很小的参观者人偶和露营帐篷。河流从机场旁边流过，汇入一片湖。",
            ground=GRASS, river=RIVER, bands=[(0.25, 0.6, "#9DB383"), (0.75, 1.0, SEA)], exit=0.6, width=0.14),
    8: dict(content="湖水向下汇入大海，再到对岸：杭州的群山和层层叠叠的龙井茶园（整齐的深绿色茶垄），白墙黛瓦的江南小村，"
                    "河流蜿蜒穿过茶园向画面底部流去。夏日傍晚的暖光。",
            ground="#7FA27A", river=RIVER, bands=[(0.0, 0.35, SEA), (0.35, 1.0, "#6F9A6E")], exit=0.42, width=0.12),
    9: dict(content="杭州西湖边，夏日傍晚的暖光。画面中部一侧是一个户外发布会舞台（舞台大屏幕是空白的浅色，观众席在舞台侧面，观众是很小的人偶）；"
                    "另一侧是一大片平整开阔的湖边草坪试飞区（空着），用低矮的白色围栏围起来，观众都在围栏外；"
                    "湖边有一座古塔、石拱桥和柳树。河流从草坪旁边流过并汇入湖中。",
            ground=GRASS, river=RIVER, bands=[(0.2, 0.75, "#9DB383"), (0.75, 1.0, SEA)], exit=0.6, width=0.14),
    10: dict(content="湖水汇入大海，再到对岸：欧洲。整齐的红顶城市街区边上，一座现代简洁的大型展馆，屋顶被整齐地切开，能看到室内展区："
                     "一排排展位和很小的参观者人偶，其中有一个空着的圆形展台（台面上空着）。河流从展馆旁边流过。晴天。",
             ground="#C9C2B4", river=RIVER, bands=[(0.0, 0.3, SEA), (0.3, 1.0, "#CFC8BA")], exit=0.38, width=0.12),
    11: dict(content="法国乡村，晴朗的夏末：一垄一垄整齐的紫色薰衣草田、一座石头农舍、几棵橄榄树和一大片平整开阔的草地（空着）；"
                     "河流从薰衣草田中间穿过。画面下部渐渐出现一座主题乐园的边缘：彩色的过山车轨道。",
             ground="#B7A6CF", river=RIVER, bands=[(0.0, 0.7, "#A99BC9"), (0.7, 1.0, "#C9C2B4")], exit=0.64, width=0.12),
    12: dict(content="主题乐园和城市广场，晴天：一侧是彩色的过山车轨道和一座小摩天轮，中央是一大片平整开阔的广场空地（空着），"
                     "广场四周有围栏，围栏外远处站着很小的观众人偶，和空地保持明显距离。河流从广场旁边流过。",
             ground="#D2CABB", river=RIVER, bands=[(0.2, 0.8, "#D9D2C4")], exit=0.36, width=0.12),
    13: dict(content="渐渐进入秋天的加拿大：红色和橙色的枫树林、深绿色的松树，一片平静开阔的湖面（湖面上方空着），湖边一个木质码头和一个小机库，"
                     "码头边停着两个木箱。清爽的秋日晨光。河流流入湖中又从湖的另一端流出。",
             ground="#B9783F", river=RIVER, bands=[(0.25, 0.7, SEA)], exit=0.6, width=0.14),
    14: dict(content="河流汇入热带的海洋：马尔代夫，清澈的青绿色泻湖和浅滩，三四座白沙小岛、椰子树和几座水上木屋，岛与岛之间是开阔平静的水面。晴天。",
             ground="#7FD3D0", river="#5DBFD0", bands=[(0.0, 1.0, "#79CFD0")], exit=0.4, width=0.2),
    15: dict(content="泻湖之后回到中国，初冬的晴天：画面上部是一座大型现代会展中心，屋顶被整齐地切开，能看到室内展区和很多很小的参观者人偶，"
                     "其中有一个空着的展台；画面下部是杭州的科技园区，白色低层建筑、草坪试飞场（空着），草坪边围栏外有一些参观者人偶。",
             ground="#B9C0A8", river=RIVER, bands=[(0.0, 0.15, "#79CFD0"), (0.15, 0.55, "#D3CEC4"), (0.55, 1.0, GRASS)],
             exit=0.62, width=0.12),
    16: dict(content="光线从上到下由白天渐渐变成夜晚：杭州园区之后是一片海，然后是夜晚的拉斯维加斯沙漠：一座大型现代会展中心的入口广场，"
                     "入口透出温暖的灯光，暖色的灯带、棕榈树，入口前方是一块平整开阔的空地（空着），河流在广场前汇成一个圆形的水池。",
             ground="#3E4459", river="#4D6A8A", bands=[(0.0, 0.3, "#5D86A5"), (0.3, 1.0, "#454B5F")], exit=0.5, width=0.12),
}


def upload(path: Path) -> str:
    rid = str(uuid.uuid4())  # idempotency key, reused across retries
    for _ in range(5):
        p = subprocess.run([CLI, "resource", "upload", "--project-id", PID, "--file", str(path), "--resource-id", rid,
                            "--non-interactive", "--format", "json"], capture_output=True, text=True)
        try:
            r = json.loads(p.stdout)
        except ValueError:
            continue
        if r.get("ok"):
            return (r.get("data") or {}).get("resourceId") or rid
    raise SystemExit(f"upload failed: {p.stdout[-400:]} {p.stderr[-400:]}")


def river_x(im: Image.Image) -> float:
    """x (0..1) of the river where it leaves the bottom of a tile: the widest run of water-blue pixels."""
    a = np.asarray(im.convert("RGB")).astype(np.int32)[-60:]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    water = ((b > r + 12) & (b >= g - 6)).mean(axis=0) > 0.5
    best, cur, start, bs = 0, 0, 0, 0
    for x, w in enumerate(list(water) + [False]):
        if w:
            if cur == 0:
                start = x
            cur += 1
        else:
            if cur > best:
                best, bs = cur, start
            cur = 0
    return (bs + best / 2) / len(water) if best > 20 else 0.5


def guide(prev: Path, k: int) -> Path:
    im = Image.open(prev).convert("RGB")
    W, H = 1440, 2560                 # guide is always a full 9:16 tile; prev may be a trimmed tile
    ov = round(H * OVERLAP)
    spec = TILES[k]
    g = Image.new("RGB", (W, H), spec["ground"])
    d = ImageDraw.Draw(g)
    for y0, y1, col in spec.get("bands", []):
        d.rectangle([0, ov + (H - ov) * y0, W, ov + (H - ov) * y1], fill=col)
    x0 = river_x(im) * W
    x1 = spec.get("exit", 0.62 if k % 2 else 0.38) * W
    rw = W * spec.get("width", 0.16)
    pts = []
    for i in range(41):
        t = i / 40
        y = ov + (H - ov) * t
        x = x0 + (x1 - x0) * (3 * t * t - 2 * t * t * t) + W * 0.08 * np.sin(t * np.pi * 2)
        pts.append((x, y))
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        d.line([(xa, ya), (xb, yb)], fill=spec["river"], width=int(rw))
    g = g.filter(ImageFilter.GaussianBlur(28))
    # the previous tile's bottom on top; its lower part fades (blurred) into the colour sketch so the model
    # paints across a soft zone instead of meeting a hard edge
    fade = round(H * FADE)
    src = im.crop((0, im.height - ov, W, im.height))
    soft = Image.new("RGB", (W, ov + fade))
    soft.paste(src, (0, 0))
    soft.paste(src.crop((0, ov - 1, W, ov)).resize((W, fade)), (0, ov))
    soft_blur = soft.filter(ImageFilter.GaussianBlur(float(os.environ.get("FADE_BLUR", "7"))))
    mask_sharp = Image.linear_gradient("L").resize((W, ov + fade))
    a = np.asarray(mask_sharp, np.float32) / 255
    keep = round(ov - fade)  # rows kept fully sharp
    y = np.arange(ov + fade)[:, None]
    w_sharp = np.clip(1 - (y - keep) / fade, 0, 1)            # 1 above keep, ->0 at ov
    w_img = np.clip(1 - (y - ov + fade * 0.2) / (fade * 1.2), 0, 1)  # image vs sketch
    base = np.asarray(g.crop((0, 0, W, ov + fade)), np.float32)
    sharp = np.asarray(soft, np.float32)
    blur = np.asarray(soft_blur, np.float32)
    img = sharp * w_sharp[..., None] + blur * (1 - w_sharp[..., None])
    mix = img * w_img[..., None] + base * (1 - w_img[..., None])
    g.paste(Image.fromarray(np.clip(mix, 0, 255).astype(np.uint8)), (0, 0))
    out = RAW / f"guide_T{k:02d}.png"
    g.save(out)
    return out


def fetch(res: list[dict]) -> None:
    tmp = RAW / "_last_submit.jsonl"
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in res))
    subprocess.run([sys.executable, str(Path(__file__).with_name("wait_download.py")), str(tmp), str(RAW)])


def sheet(prev: Path, cands: list[Path], out: Path) -> None:
    """prev tile + each candidate stitched under it, side by side, for picking."""
    sys.path.insert(0, str(ROOT / "build" / "v3"))
    from stitch import stitch  # noqa: E402
    import cv2  # noqa: E402
    cols = []
    for c in cands:
        if not c.exists():
            continue
        st, offs = stitch([prev, c], width=540, log=lambda *_: None)
        cols.append(st[int(offs[1] * 0.5):])
    h = max(c.shape[0] for c in cols)
    pad = [np.vstack([c, np.full((h - c.shape[0], c.shape[1], 3), 255, np.uint8)]) for c in cols]
    gap = np.full((h, 16, 3), 255, np.uint8)
    cv2.imwrite(str(out), np.hstack(sum([[p, gap] for p in pad], [])[:-1]), [cv2.IMWRITE_JPEG_QUALITY, 85])


def submit(jobs: list[tuple]) -> list[dict]:
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda j: node_create(*j), jobs))
    with LOG.open("a") as f:
        for r in res:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            d = r["resp"].get("data") or {}
            print(r["key"], r["exit"], r["resp"].get("ok"), (d.get("submission") or {}).get("submitId"),
                  (d.get("quote") or {}).get("maxCredits"), r["resp"].get("error"), flush=True)
    return res


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "t0sharp":
        rid = upload(RAW / "T00_v2.png")
        p = (f"按照 {{{{res:{rid}}}}} 的构图、内容、位置和配色重新画这张图（建筑、起降坪、河流、道路、树的位置都不变），"
             "但整个画面从上到下都清晰对焦，去掉下半部分的景深虚化和移轴模糊；画面最上方的江面晨雾保留。"
             + LOOK + NO)
        res = submit([(f"T00s_v{v}", p, [f"res:{rid}"], ["--ratio", "9:16"]) for v in (1, 2)])
        fetch(res)
    elif cmd == "t0":
        p = (f"参考 {{{{node:{ANCHOR}}}}} 的材质、光线和精致程度（不要参考它的圆形底座和纯色背景）。" + LOOK
             + "这一段的内容：" + TILES[0]["content"] + NO)
        submit([(f"T00_v{v}", p, [f"node:{ANCHOR}"], ["--ratio", "9:16"]) for v in (1, 2)])
    elif cmd == "repair":
        repair(Path(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == "next":
        k, prev = int(sys.argv[2]), Path(sys.argv[3])
        gp = guide(prev, k)
        rid = upload(gp)
        p = (f"{{{{res:{rid}}}}} 是一幅竖向连续长卷的草图：最上面约四分之一是已经画好的上一段画面（清晰），"
             "往下逐渐变模糊，再往下是模糊的色块构图草图。请画出完整的这一段：最上面清晰的部分保持一模一样；"
             "模糊过渡的部分要画成和上面无缝衔接、连续自然的地形（河流、道路、草地、岸线都连续，不能出现水平的接缝或断层）；"
             "再往下按照色块的位置安排水面、河流和地面，把色块画成精致的微缩模型地形。"
             "视角与参考图上部完全相同：约 45 度俯视的轴测视角，整幅画面从上到下比例一致，没有近大远小的透视纵深，没有雾，没有天空。"
             + LOOK + "新出现的内容：" + TILES[k]["content"] + NO)
        tag = sys.argv[4] if len(sys.argv) > 4 else ""
        res = submit([(f"T{k:02d}{tag}_v{v}", p, [f"res:{rid}"], ["--ratio", "9:16"]) for v in (1, 2)])
        fetch(res)
        sheet(prev, [RAW / f"T{k:02d}{tag}_v{v}.png" for v in (1, 2)], RAW / f"sheet_T{k:02d}{tag}.jpg")


REPAIR = ("{ref} 中间有一条水平的拼接缝，缝的上下两部分没有对齐。请把它修成一张完整连续的画面："
          "最上面和最下面的内容、位置、视角、比例、光线和画风都保持不变，只重画中间接缝附近的区域，"
          "让河流、道路、草地、岸线和地形自然连续地衔接，看不出任何接缝。" + LOOK + NO)


def repair(strip: Path, seam_y: int, key: str) -> None:
    """Re-paint a square window centred on a seam of the stitched (native width) strip."""
    im = Image.open(strip).convert("RGB")
    W = im.width
    y0 = max(0, min(im.height - W, seam_y - W // 2))
    win = im.crop((0, y0, W, y0 + W))
    wp = RAW / f"{key}_window.png"
    win.save(wp)
    (RAW / f"{key}_window.json").write_text(json.dumps({"strip": str(strip), "y0": y0, "size": W}))
    rid = upload(wp)
    submit([(f"{key}_v{v}", REPAIR.format(ref=f"{{{{res:{rid}}}}}"), [f"res:{rid}"], ["--ratio", "1:1"]) for v in (1, 2)])


if __name__ == "__main__":
    main()
