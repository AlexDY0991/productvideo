# 酷飞 CoolFly · Pre-A 路演演示

内容来源：`main` 分支的《酷飞BP 公开路演版》，加上 `coolfly-press-release` 规范里已批准的口径（NA80 细节、CE/FCC 认证、保险表述）。素材来自本仓库各分支：品牌片、元际片、飞控动画、3D 结构模型、产品图和 BP 里的照片。

## 两个版本

| 版本 | 文件 | 用途 |
|---|---|---|
| HTML 放映版 | `index.html` | 效果完整：电影化转场、视频背景、可拖动的实时 3D Dream Pro、NA80 故障切换演示、动态图表。双击即可离线打开（Chrome / Edge 最佳）。 |
| PPTX 编辑版 | `pptx/CoolFly-PreA.pptx` | 日常使用和修改：同一套 25 页，文字、形状、表格和图表都是原生可编辑的（订单构成和产品结构规划是 PowerPoint 图表，改数据即可）。 |

## 放映操作（HTML）

| 按键 | 作用 |
|---|---|
| → ↓ 空格 PageDown | 下一页 |
| ← ↑ PageUp | 上一页 |
| G 或 右下角 ▦ | 总览全部页面，点任意一页跳转 |
| F | 全屏 |
| Home / End | 第一页 / 最后一页 |

鼠标滚轮、触屏左右滑动也能翻页；右侧刻度条可以直接点到某一页。第 9 页的 3D 模型可以拖动旋转，下方按钮切换视角。第 12 页的“模拟 IMU 故障”演示双余度切换（进入页面 3 秒后会自动演示一次）。链接带 `#slide-9` 可以直接打开第 9 页。

## PPTX 版说明

- **转场**：产品矩阵 → Dream Pro 用“平滑”（Morph），NA80 与融资页用“飞越”，产品页与 GJB 页用“闪光”，章节页淡出到黑；其余为推入、擦除、圆形。平滑、飞越、闪光需要 PowerPoint 2016 / Microsoft 365，旧版本会自动退回淡入。
- **动画**：每页元素进入时自动依次出现，不需要点击；第 12 页 NA80 会自动演示“IMU-A2 异常 → FCU-A 下线 → FCU-B 接管”。想改成点击触发，在“动画窗格”里把开始方式改为“单击时”。
- **视频**：封面、五个章节页、NA80 页的背景视频，以及第 9 页的 Dream Pro 360° 旋转（由 3D 模型渲染），都会静音自动循环播放。
- **字体**：中文微软雅黑，英文大字 Arial Black。Windows 的 Office 都自带；Mac 上如果没装微软雅黑，PowerPoint 会用苹方代替，排版基本不变。
- 讲者备注里写了每页的讲述要点。

重新生成：
```
NODE_PATH=<装有 pptxgenjs 的 node_modules> node pptx/build_pptx.js
python3 pptx/add_motion.py pptx/CoolFly-PreA.raw.pptx pptx/motion.json pptx/CoolFly-PreA.pptx
```
`build_pptx.js` 输出未加动效的 raw 文件和 `motion.json`；`add_motion.py` 写入转场、自动动画和视频循环。3D 旋转视频用 `node tools/render_turntable.js <帧目录>` 渲染后用 ffmpeg 合成。

## 结构

```
index.html            放映页（字体子集已内嵌）
artifact.html         同一页面去掉文档外壳，供 claude.ai 发布用（tools/build_artifact.py 生成）
js/deck.js            翻页、转场、HUD、总览和各页动画
js/dream3d.js         3D 场景源码（Dream Pro 涂装与 Pro 模块）
js/dream3d.bundle.js  打包后的 3D（tools/build_3d.mjs 生成）
js/draco-decoder.js   Draco 解码器（同上）
assets/model/         dream-lite.glb 与其内嵌版 dream-lite.glb.js
assets/img|video/     压缩后的图片与 3–6 秒视频循环
tools/                build_fonts.py、build_3d.mjs、build_artifact.py、shoot.js（截图检查）、transitions.js、render_turntable.js
pptx/                 build_pptx.js、add_motion.py、media/（PPTX 专用的 JPG/PNG、遮罩、3D 旋转视频）
```

改了文案后：`python3 tools/build_fonts.py && python3 tools/build_artifact.py`（新增的字才会进字体子集）。
改了 `js/dream3d.js` 后：`node tools/build_3d.mjs`（需要 esbuild）。

## 待确认

- **气囊数量**：BP 写“底部双安全气囊”，2026 产品渲染图和已确认的 film03 座舱道具是机腹 3 个。演示文字用 BP 说法，3D 模型按渲染图，热点标签只写“底部安全气囊”。
- **避障传感器**：BP 写“激光雷达 + 视觉避障”，对外新闻稿规范写 Dream Pro“毫米波避障”。演示用 BP 说法。
- **Urban 续航与速度**：BP 写 11 min / 36 km/h，新闻稿规范要求 Urban 续航、载重不对外。演示按 BP（路演版）保留。
- **“行业首个涵盖飞行器、机上人员与第三者的一揽子保险方案”**：来自新闻稿规范的已批准说法，BP 里没有。不想用可以删掉第 15 页那一行。
- **3D 模型的 Pro 模块**（降落伞舱、气囊、滑橇、传感器）是按产品渲染图手工补的，尺寸为示意，页面上已注明。
