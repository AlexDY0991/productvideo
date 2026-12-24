# cg2027

两支纯代码制作的 CoolFly CG 影片，Blender Cycles 路径追踪渲染，1920×1080，24 fps，32 秒。没有使用 Lovart、即梦或任何生成式视频／图片服务。

| 影片 | 语言 | 成片 |
|---|---|---|
| CES 2027 宣传片，主角 Dream ST | English | `out/CoolFly_CES2027_DreamST_EN.mp4` |
| 2027 丁未羊年春节片 | 中文 | `out/CoolFly_SpringFestival2027_ZH.mp4` |
| 2027 丁未羊年春节片 | English | `out/CoolFly_SpringFestival2027_EN.mp4` |

## 目录

- `lib/`：公用工具。`build_st.py`、`build_fleet.py` 把官网 CAD 模型整理成 Blender 资产；`kit.py` 是渲染设置、材质、灯光和相机；`grade.py` 调色；`synth.py` 配乐合成器；`overlay.js` 逐帧导出字幕；`comp.py` 合成并编码。
- `ces/`：`shots.py`（影棚镜头 S01–S07）、`desert.py`（沙漠镜头 S08–S13）、`looks.py`、`type.html`、`score.py`。
- `spring/`：`cut.py`（剪纸图形）、`world.py`（纸张材质、烫金边、山和云）、`goat3d.py`（三维毛绒山羊：骨骼、毛发、表情、跳跃和坐姿）、`toy.py`（喷漆描金的 Dream ST、另外两款机型、叠纸山峰）、`shots.py` 与 `scenes_b.py`（全部镜头）、`looks.py`、`type.html`、`score.py`。
- `valentine/`：情人节（2027-02-14，17.5 秒，英文）。`props.py`（布料模拟的桌布、参数曲面玫瑰、蜡烛、银罩、曲木椅、玻璃灯）、`shots.py`（浅水盐沼与 v01–v07）、`type.html`、`score.py`、`looks.py`。
- `daylight/`：3 月 14 日夏令时（16 秒，英文）。`field.py`（花菱草花田、挂钟）、`shots.py`（d01–d06，太阳高度逐帧变化的物理天空）、`type.html`（指针擦出品牌橙落版）、`score.py`、`looks.py`。

## CES 片的叙事规则

全片不出现人物，观众就是飞行员。座位空着时，飞机一定停在地上、旋翼不转；飞行时，镜头要么是座位上的第一人称，要么拍不到座舱（机腹仰拍、机臂挂载、机影、远景剪影）。

| 段落 | 镜头 | 说明 |
|---|---|---|
| 影棚，静止 | S01–S06 | 空座椅，“One seat. / Yours.”，分解图，品名 |
| 入座 | S07a–S07b | 镜头越过头枕坐进驾驶位，“Take your seat.”，旋翼启动，第一人称升空 |
| 飞行 | S08–S12 | 机腹、机臂挂载、机影、远景、第一人称穿越岩柱 |
| 停机坪，静止 | S13–S14 | 空座椅停在 15927 光圈里，“YOUR FLIGHT STARTS HERE.” |

## 春节片的叙事和画风

山羊就是飞行员，规则和 CES 片一致：座位空着时，飞机停在山顶、旋翼不转；山羊跳进座位，旋翼才启动。最后三款机型同框，每架都有一只山羊在开（Urban 是站着扶把手）。

画风是一套桌面定格布景：主角是立体的，背景是剪纸。

- 山羊是带骨骼的三维角色，有真实毛发，会眨眼、转头、甩耳朵，围巾随动作摆。它跳进座舱后，背靠座椅，前蹄握住操纵杆，后蹄踩在脚踏位置。
- 飞行器用真实机型模型，换成亮面漆，整流罩上描金云纹，和山羊像同一套手工布景里的东西。云纹取自 `lib/silhouette.py` 从机型侧面投影得到的轮廓（`spring/side.json`）。
- 山羊落脚的山峰是一层层叠起来的立体纸山；远山、云、窗花、灯笼、烟花是平面剪纸。

## 流程

1. 逐镜头渲染线性 EXR：`python ces/shots.py s08 --w 1440 --spp 6`，春节片同理用 `spring/shots.py n03`。
2. 配乐：`python ces/score.py ces.wav`、`python spring/score.py spring.wav`。
3. 字幕：`ces/type.sh <输出目录> <帧范围>`；春节片用 `lib/overlay.js spring/type.html`，末尾参数 `#zh` 或 `#en`。
4. 合成：`python lib/comp.py ces out.mp4`、`python lib/comp.py spring out.mp4 --lang en`。

脚本里的中间文件路径指向制作时的临时目录，换机器时改 `CG_WORK` 和各脚本开头的路径即可。

## 素材来源

- Dream ST、Dream Pro、Dream Urban：CoolFly 官方 CAD 模型，螺旋桨转动用运动模糊体替代。
- 天空与环境光：Poly Haven（CC0）。
- 音色：FluidR3 GM 音色库（MIT）加自写合成器。
- 字体：Noto Sans、Noto Serif SC（OFL）。
- 春节片旋律：《金蛇狂舞》，聂耳 1934 年改编，旋律已进入公有领域，本片为重新编曲。

## 参数口径

CES 片中的数字：最高速度 100 km/h（62 mph）、续航 16 min（70 kg 飞行员）、空机重量低于 115 kg（254 lb）、无需飞行执照（设计依据为美国 FAA Part 103 超轻型规则）。对外发布前请按最新批准参数再核对一次。
