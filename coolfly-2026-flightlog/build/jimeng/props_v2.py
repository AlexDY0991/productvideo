"""Round 2 props for the passport redesign (submit only; wait_download.py fetches).
python3 build/jimeng/props_v2.py notes/jimeng_props_v2_submit.jsonl
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from scenes_round1 import ANCHOR, node_create  # noqa: E402

STYLE = (f"参考 {{{{node:{ANCHOR}}}}} 的材质和光线：哑光黏土与树脂质感、柔和棚拍光、轻微景深、俯视约 35 度等距视角、"
         "克制的配色（原木色、奶白与石墨深灰，少量品牌橙 #FF5A00 点缀）。只参考材质和光线，不要海岛、椰子树、水上木屋和圆形底座。")
NO = "单个物体居中，透明背景，没有地面、没有底座、没有阴影以外的任何场景；不要任何文字、字母、数字、logo、标签和水印。"
PROPS = {
    "crate_closed": "一个封闭的大型木质运输板条箱微缩模型，长方体，木板拼接，四角有金属包角，箱体侧面平整留白，放在一块木托盘上。",
    "crate_open": "一个已经拆开的大型木质运输板条箱微缩模型：顶盖和四面侧板都已经向外平放倒在地上，摊开成十字形，中间只剩一块空的木托盘，托盘上什么都没有。",
}

def jobs():
    for k, p in PROPS.items():
        for v in (1, 2):
            yield (f"{k}_v{v}", STYLE + p + NO, [f"node:{ANCHOR}"], ["--ratio", "1:1", "--background", "transparent"])

if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex, open(sys.argv[1], "w") as f:
        for res in ex.map(lambda j: node_create(*j), jobs()):
            f.write(json.dumps(res, ensure_ascii=False) + "\n"); f.flush()
            r = res["resp"]; d = r.get("data") or {}
            print(res["key"], res["exit"], r.get("ok"), (d.get("quote") or {}).get("maxCredits"), r.get("error"), flush=True)
