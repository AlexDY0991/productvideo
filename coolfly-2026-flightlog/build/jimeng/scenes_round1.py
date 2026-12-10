"""Round 1: 10 scenes styled after the anchor (node_e0kf07xfgt = B1), 2 versions each,
plus pilot / robot sprites. Submits only; wait_download.py fetches results.

python3 build/jimeng/scenes_round1.py notes/jimeng_round1_submit.jsonl
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

PID = "eca06a15-039e-4398-b0f5-d4b9c08ed972"
CLI = os.path.expanduser("~/.local/bin/dreamina-canvas")
ANCHOR = "node_e0kf07xfgt"
DREAMST_B = "node_vh582gxq2c"
DREAMPRO_B = "node_mkfkbkg4hj"
URBAN_RES = "572d5906-62a7-458e-beb5-69f2e156adc7"

STYLE = (
    f"参考 {{{{node:{ANCHOR}}}}} 的整体风格生成一个新的场景：同样厚实的圆形底座、底座侧面整齐的分层剖面、"
    "同样的俯视约 35 度等距视角、同样的模型大小和居中位置、四周同样充足的留白、哑光黏土与树脂材质、"
    "柔和棚拍光、轻微景深、克制的配色（奶白与石墨深灰为主，少量品牌橙 #FF5A00 点缀）、纯色背景 #F2EEE6。"
    "只参考风格，不要沿用参考图里的海岛、椰子树和水上木屋。"
)
NO_BASE = "画面中不要任何文字、字母、数字、logo、招牌、横幅、屏幕画面、水印；不要玻璃拟态、科幻 HUD 界面、赛博朋克、像素风、渐变背景。"
NO_AIR = "不要飞机、直升机、无人机、热气球或任何飞行器。"
NO_PEOPLE = "不要人物。"

SCENES = {
    "S00": "新场景内容：杭州一座科技公司园区的屋顶一角，现代低层建筑，屋顶前方正中是一个很大的圆形起降坪（只有一圈圆环标识，没有字母和数字），"
           "起降坪旁边一个小机库，机库门半开，几棵绿树，清晨柔和的暖光和薄雾。底座分层剖面是混凝土层、泥土层和岩层。起降坪上空着，什么都不放。"
           + NO_AIR + NO_PEOPLE,
    "L01": "新场景内容：沙漠边缘的一座现代会展中心模型，屋顶被整齐地切开，能看到室内展厅，展厅中央有一个很大的空圆形展台（台面上什么都没有），"
           "会展中心外面是沙丘、棕榈树和红色岩石，夜晚，室内是温暖的灯光，少量橙色灯带点缀。底座分层剖面是沙层和红色砂岩层。"
           + NO_AIR + NO_PEOPLE,
    "L02": "新场景内容：冬夜雪地里的露天舞台，舞台上有几道柔和的光柱，飘着细雪，舞台两侧有冰雕灯笼，舞台正前方是一大片平整开阔的雪地（空着），"
           "远处后排有一小片观众席，观众是很小的人偶，和雪地之间有围栏隔开。底座分层剖面是雪层、冻土层和岩层。"
           + NO_AIR,
    "L03": "新场景内容：美国中西部的草地机场，一条绿色草坪跑道，跑道边停着两架经典的老式螺旋桨小飞机，一顶白色的展览帐篷，帐篷前面有一个空着的展台，"
           "夏日晴天，草地开阔。底座分层剖面是草皮层、泥土层和岩层。不要直升机、无人机或任何其他飞行器，小飞机只停在地上。"
           + NO_PEOPLE,
    "L04": "新场景内容：圆形底座的左半边是一个发布会舞台（舞台大屏幕是空白的浅色，观众席在舞台侧面，观众是很小的人偶），"
           "右半边是一大片平整开阔的户外草坪试飞区（空着），远处是平静的湖面和一座古塔的剪影，傍晚暖光。底座分层剖面是草皮层、泥土层和岩层。"
           + NO_AIR,
    "L05": "新场景内容：圆形底座分成两半，中间有一道细细的分界。左半边是一座现代简洁的展馆，展馆里有一个空着的展台；"
           "右半边是法国乡村，紫色薰衣草田、一座石头农舍和一片平整开阔的草地（空着）。晴天。底座分层剖面是草皮层、泥土层和岩层。"
           + NO_AIR + NO_PEOPLE,
    "L06": "新场景内容：主题乐园一角和城市街区广场的组合：边上有彩色的过山车轨道和一个小摩天轮，中央是一大片平整开阔的广场空地（空着），"
           "广场四周有围栏，围栏外远处站着少量很小的观众人偶，和空地保持明显距离。晴天。底座分层剖面是铺装层、泥土层和岩层。"
           + NO_AIR,
    "L07": "新场景内容：加拿大湖畔森林，一片平静开阔的湖面占据底座中央（湖面上方空着），湖边一个木质码头，几棵红色枫树和常绿松树，"
           "一个小机库门半开，秋天，清爽的晨光。底座分层剖面是泥土层、岩层和透明湖水层。"
           + NO_AIR + NO_PEOPLE,
    "L09": "新场景内容：圆形底座的左半边是一个大型会展中心的室内展区，有一个空着的展台；右半边是科技园区的平整草坪试飞场（空着），"
           "远景是城市天际线剪影。晴天。底座分层剖面是草皮层、泥土层和岩层。"
           + NO_AIR + NO_PEOPLE,
    "S11": "新场景内容：夜晚的大型会展中心入口广场，现代建筑，入口透出温暖的灯光，远处有群山剪影和少量暖色灯光，入口前方是一块平整开阔的空地（空着）。"
           "底座分层剖面是铺装层、沙层和红色砂岩层。"
           + NO_AIR + NO_PEOPLE,
}

KEEP = "飞行器本身的结构、比例、角度、配色和材质必须完全保持不变，不增减任何部件。透明背景，不要底座、不要场景，不要任何文字和数字。"
SPRITES = {
    "P_dreamst_pilot": (
        DREAMST_B, "node",
        f"在 {{{{node:{DREAMST_B}}}}} 的座舱座椅上加一位坐着的飞行员微缩人偶：戴全盔、护目镜放下，穿深灰色带橙色细节的气囊飞行服，系好安全带，双手放在身前。"
        + KEEP + "飞行员的材质和飞行器一样是哑光黏土质感。"),
    "P_dreampro_pilot": (
        DREAMPRO_B, "node",
        f"在 {{{{node:{DREAMPRO_B}}}}} 的座舱座椅上加一位坐着的飞行员微缩人偶：戴全盔、护目镜放下，穿深灰色带橙色细节的气囊飞行服，系好安全带，双手放在身前。"
        + KEEP + "飞行员的材质和飞行器一样是哑光黏土质感。"),
    "P_urban_pilot": (
        URBAN_RES, "res",
        f"在 {{{{res:{URBAN_RES}}}}} 这台站姿个人飞行器上加一位站立驾驶的飞行员：双脚站在立柱中部的踏板上，双手握着顶部扶手，戴全盔、护目镜放下，"
        "穿深灰色带橙色细节的气囊飞行服。" + KEEP + "保持原图的写实渲染风格，前方风扇舱顶面仍是整块黑色，CoolFly 标保留。"),
    "P_urban_robot": (
        URBAN_RES, "res",
        f"在 {{{{res:{URBAN_RES}}}}} 这台站姿个人飞行器上站一个通用的人形机器人：白色与浅灰色外壳，没有任何品牌标志和文字，双脚站在立柱中部的踏板上，双手握着顶部扶手。"
        + KEEP + "保持原图的写实渲染风格，前方风扇舱顶面仍是整块黑色，CoolFly 标保留。"),
}


def node_create(key, prompt, refs, extra):
    cmd = [CLI, "node", "create", "image", "--project-id", PID, "--mode", "i2i", "--model", "seedream_5.5",
           "--resolution", "2K", "--count", "1", "--prompt", prompt, "--title", key, "--run",
           "--non-interactive", "--format", "json"] + extra
    for r in refs:
        cmd += ["--ref", r]
    p = subprocess.run(cmd, capture_output=True, text=True)
    try:
        resp = json.loads(p.stdout)
    except Exception:
        resp = {"ok": False, "raw": p.stdout[-400:], "stderr": p.stderr[-400:]}
    return {"key": key, "exit": p.returncode, "resp": resp}


def jobs():
    for sid, content in SCENES.items():
        for v in (1, 2):
            yield (f"{sid}_v{v}", STYLE + content + NO_BASE, [f"node:{ANCHOR}"], ["--ratio", "1:1"])
    for key, (ref, kind, prompt) in SPRITES.items():
        for v in (1, 2):
            yield (f"{key}_v{v}", prompt, [f"{kind}:{ref}"], ["--ratio", "16:9", "--background", "transparent"])


if __name__ == "__main__":
    out = sys.argv[1]
    with ThreadPoolExecutor(6) as ex, open(out, "w") as f:
        for res in ex.map(lambda j: node_create(*j), jobs()):
            f.write(json.dumps(res, ensure_ascii=False) + "\n")
            f.flush()
            r = res["resp"]
            d = r.get("data") or {}
            print(res["key"], res["exit"], r.get("ok"), (d.get("submission") or {}).get("submitId"),
                  (d.get("quote") or {}).get("maxCredits"), r.get("error"), flush=True)
