# CoolFly Logo 动效 · Ident + Ending

以 VI 手册（`酷飞品牌VI手册.pdf`）里的矢量 Logo 为唯一素材，全部用代码逐帧渲染（Canvas 2D，180° 运动模糊），音乐和音效也用代码合成，和画面共用同一条时间线（`src/timeline.js`）。

## 成片（`out/`）

| 文件 | 内容 | 规格 |
|---|---|---|
| `CoolFly_Ident_A_symbol_16x9.mp4` | **A 版（带图形标）** 完整片：Logo 动画 9 s + Ending 4 s | 1920×1080 · 30 fps · 13 s · H.264 + AAC |
| `CoolFly_Ending_A_16x9.mp4` | A 版 Ending，可直接接在任何视频结尾 | 1920×1080 · 4 s |
| `CoolFly_Ending_A_9x16.mp4` | A 版 Ending 竖版（抖音 / 视频号 / 小红书） | 1080×1920 · 4 s |
| `CoolFly_Ending_A_16x9_alpha.mov` | A 版 Ending 带透明通道：直接叠在你的最后一个镜头上，画面渐暗进入 Ending | ProRes 4444 · 4 s |
| `CoolFly_Ident_B_wordmark_16x9.mp4` | **B 版（纯字标，无图形）** 完整片 | 同 A |
| `CoolFly_Ending_B_16x9.mp4` / `_9x16.mp4` / `_16x9_alpha.mov` | B 版 Ending 三个规格 | 同 A |
| `CoolFly_Ending_sound.wav` | Ending 的声音（声音 Logo），单独可用 | 48 kHz · 24 bit |

A / B 两版时间线、节奏、声音完全一致：图形标商标注册下来之前，可以先用 B 版。注册后换成 A 版，观众感知是连续的。

## Logo 动画分镜（9 s，120 BPM，一小节 2 s）

| 时间 | 画面 | 声音 |
|---|---|---|
| 0–2 s | 橙色光点点亮、心跳两下；**旋翼力场**（VI 辅助图形 B）圆环展开、旋转加速，光点蓄力下蹲 | 旋翼启动声、上升音 |
| 2–4.4 s | 起飞！光点画出**矢量航迹**（VI 辅助图形 A），翻一个筋斗；背景**气流线束**（VI 辅助图形 C）被它扰动 | 节拍进入，呼啸声跟随光点 |
| 4.4–6 s | 两道气流线从左侧冲进来，凝结成图形标的白色翼条（B 版：凝结成 C 的上横）；光点从右侧回来，一笔画出橙色横条，在边角停顿，俯冲画出 V 字（B 版：画出 C） | 金属卡扣声、军鼓滚奏上扬 |
| 6 s | **V 字尖端撞击**：冲击波、闪光、镜头震动 | 主撞击 |
| 6–8 s | 光点反弹跳向右侧，落地展开成橙色的 **F**；落地的下洗气流把 C-o-o-l / l-y 吹开、立起 | 弹跳滑音、展开咔哒声、一串音阶闪音 |
| 8–9 s | 扫光，完整 Logo 定格，镜头缓慢推近；9 s 起镜头后拉，直接进入 Ending | 定格重音 |

## Ending（4 s，可复用）：Horizon 地平线

借鉴高级品牌片尾的克制做法（Porsche、Apple 的极简，Polestar、Lotus 的一道细光 + 疏朗小字），不用粒子和炫光：

- 一道细细的地平线是唯一的图形元素（「高度」），中心是 VI 手册里的橙色短条强调标记；地平线后面有很淡的黄昏天光慢慢亮起
- **单独使用时**：上一个镜头渐暗，橙色短条点亮，地平线从中心向两侧拉开；Logo 从地平线下方升起，像飞行器越过地平线，穿过时地平线微微变亮；1.0 s 落定，与 4 音符**声音 Logo**（A–D–E–A）的最后一个音同步
- **在完整片里**：Logo 不离开画面。镜头从 Logo 动画最后的定格缓缓后拉，背景溶解成黄昏天色，地平线在 Logo 下方展开，是一个连续的镜头
- 1.12 s：标语「高度，由你定义」逐字浮现，随后「YOUR WILL. YOUR ALTITUDE.」（标语来自 BP 封面与封底）
- 停留期间一道柔光沿地平线缓缓滑过；3.55–4.0 s 淡出到黑

**用法**

- 直接拼接：把 `CoolFly_Ending_*.mp4` 接在视频最后。
- 叠加转场（推荐）：把 `*_alpha.mov` 放在最后一个镜头上方的轨道，开头约 0.4 s 是你的画面渐暗进入地平线，不需要再加转场。
- 声音已经混好（约 −14 LUFS，峰值 −1.2 dBTP）。原片有背景音乐时，在 Ending 开始处把原片音乐淡出 0.3–0.5 s 即可。

## 视觉规范（对照 VI p.08 标志禁用规范）

- 静止状态的 Logo 是纯平的 VI 色：酷飞橙 `#FF5A00`、雾白 `#F4F5F7`（深色底反白，VI p.06「Reversed White」），不加阴影、发光、描边，不拉伸、不旋转，字标与图形完整组合，标语在 1X 安全空间之外
- 动画过程中的发光只出现在光点、拖尾、撞击闪光和"刚画出来还发烫"的橙色上，0.3 s 内冷却回平涂；Ending 里所有的光（天光、地平线）都在 Logo 后面的环境里，没有任何东西画在 Logo 上面
- Logo 路径直接取自 VI 手册 p.03 的矢量数据，未做任何改形
- 字体：英文标语 Michroma（与 VI 标题字形接近），中文 Noto Sans SC（VI 指定）

## 源文件与重新渲染

```
src/film.html        画面（打开即可预览某一帧：film.html?t=6.0）
  参数 seg=full|ident|ending   mark=1|0（带/不带图形标）   fmt=16x9|9x16   under=black|white（Ending 底板，用于抠透明）
src/film.js          全部动画（window.__seek(t) 是 t 的纯函数，逐帧确定）
src/logo.js          Logo 矢量数据（VI p.03）
src/timeline.js      画面与声音共用的时间线
audio/synth.py       音乐与音效合成：python3 audio/synth.py <输出目录> [--nomark]
tools/encode.sh      帧序列 + WAV → MP4
tools/alpha_matte.py 黑底 / 白底两次渲染 → 带透明通道的帧
```

改标语：`src/film.js` 里的 `drawTagline()`；改 Ending 时长或节奏：`src/timeline.js` 的 `ending`。
