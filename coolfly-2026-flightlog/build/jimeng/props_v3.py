"""Clay props for the v3 journey: the stop pin, the name plaque and the tap button (blank: code prints the text).

python3 build/jimeng/props_v3.py [key ...]   -> assets/raw/props_v3/<key>_v1.png, _v2.png (transparent PNG)
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scenes_round1 import ANCHOR, node_create  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "raw" / "props_v3"
STYLE = (f"参考 {{{{node:{ANCHOR}}}}} 的材质和光线：哑光黏土与树脂质感的精致微缩模型，柔和的棚拍光从左上方照来，"
         "边缘圆润饱满，表面有很细的手工黏土质感。只参考材质和光线，不要参考图里的场景、海岛、树木和圆形底座。")
NO = ("单个物体居中，完整地放在画面里，四周留白，透明背景，没有地面、没有底座、没有投影以外的任何场景；"
      "不要任何文字、字母、数字、图标、logo 和水印。")
PROPS = {
    "pin": ("1:1", "一个品牌橙色 #FF5A00 的地图定位针微缩模型，饱满圆润：上部是一个圆球形的大头，大头正面中央嵌着一块平整的奶白色圆片"
                   "（圆片空白，没有任何图案），下部渐渐收成一个圆润的尖，竖直立着。正面略微俯视的视角。"),
    "plaque": ("21:9", "一块横向的圆角长条铭牌微缩模型：奶白色哑光黏土，有一定厚度，四周是一圈很细的浅原木色木质边框，"
                       "正面是平整、完全空白的奶白色平面（没有任何图案和文字）。正面略微俯视的视角，铭牌又宽又扁，长宽比约 5:1。"),
    "button": ("21:9", "一个横向的胶囊形按键微缩模型：石墨深灰色哑光黏土，厚实圆润；左端嵌着一颗凸起的圆形品牌橙色 #FF5A00 按钮，"
                       "像一颗软糖一样可以按下去；胶囊其余部分是平整、完全空白的深灰色平面（没有任何图案和文字）。"
                       "正面略微俯视的视角，又宽又扁，长宽比约 4:1。"),
    "flag": ("3:4", "一面插在一小块草皮上的三角形小旗微缩模型：原木色细旗杆，品牌橙色 #FF5A00 的布质三角旗面微微飘动，"
                    "旗面靠近旗杆的位置有一块平整的奶白色圆片（圆片空白，没有任何图案）。正面略微俯视的视角。"),
}


def jobs(keys):
    for k in keys:
        ratio, p = PROPS[k]
        for v in (1, 2):
            yield (f"P3_{k}_v{v}", STYLE + p + NO, [f"node:{ANCHOR}"], ["--ratio", ratio, "--background", "transparent"])


if __name__ == "__main__":
    keys = sys.argv[1:] or list(PROPS)
    OUT.mkdir(parents=True, exist_ok=True)
    log = OUT / "_submit.jsonl"
    with ThreadPoolExecutor(4) as ex, log.open("w") as f:
        for res in ex.map(lambda j: node_create(*j), jobs(keys)):
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
            f.flush()
            r = res["resp"]
            d = r.get("data") or {}
            print(res["key"], res["exit"], r.get("ok"), (d.get("quote") or {}).get("maxCredits"), r.get("error"), flush=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("wait_download.py")), str(log), str(OUT)])
