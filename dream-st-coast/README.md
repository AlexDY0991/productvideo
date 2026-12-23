# Dream ST 无限海岸

以酷飞 Dream ST 为主角的 3D 无限海岸飞行网页游戏。双击 `index.html` 即可运行，不需要联网或服务器。它是单个文件，可以单独拷走或发给别人。
需要支持 WebGL2 的浏览器（新版 Chrome / Edge / Safari），并开启硬件加速。

## 操作

| 按键 | 功能 |
|---|---|
| W / ↑，S / ↓ | 加速，刹车（尾灯转猩红） |
| A D / ← → | 转向 |
| 空格 + 方向 | 漂移，充能并累计得分 |
| Shift 或 E | 氮气，满能才能触发，持续 3 秒 |
| C | 第三人称 → 引擎盖第一人称 → 电影低机位侧拍 |
| N | 落日余晖 ↔ 霓虹雨夜 |
| M / P / F | 声音 / 暂停 / 全屏 |

手机上自动加速，屏幕按钮控制转向、漂移、刹车和氮气。

Windows 连按 5 次 Shift 会弹出“粘滞键”提示，可以改用 E。

## 文件

`index.html` 由 `src/` 生成，不要直接改它。改完 `src/` 后运行 `node build.js` 重新生成。调试时也可以直接打开 `src/index.html`。

| 文件 | 内容 |
|---|---|
| `src/js/core.js` | 噪声、道路曲线（CPU / GPU 同一公式）、桥位、地形高度、共享着色器、几何工具、Logo 矢量 |
| `src/js/craft.js` | Dream ST 模型与涂装、AI 飞行器、尾焰、飞行轨迹 |
| `src/js/world.js` | 天空、海洋、地形区块、拍岸浪、桥、植被、地标、雨、粒子 |
| `src/js/post.js` | HDR、泛光、光轴、动态模糊、镜头雨滴、调色、湿路镜像 |
| `src/js/audio.js` | WebAudio 引擎声浪、音效、合成波音乐 |
| `src/js/main.js` | 物理、玩法、AI、镜头、HUD |

## 常改的参数

- 极速、氮气时长、悬停高度、AI 数量：`src/js/main.js` 顶部 `CFG`
- 弯道和起伏：`src/js/core.js` 的 `RX`、`RY`（每项为 振幅、频率、相位）
- 机体颜色：`src/js/craft.js` 的 `G.liveries`
- 昼夜灯光：`src/js/world.js` 的 `SUNSET`、`NIGHT`
- 路边招牌文案：`src/js/world.js` 的 `initSigns`
- 音乐速度与和弦：`src/js/audio.js` 的 `BPM`、`PROG`

游戏内的速度和氮气是艺术化设定，不代表产品参数。

## 第三方

three.js r159（MIT，`src/js/lib/`），Michroma 字体（SIL OFL 1.1，内嵌于 CSS）。其余画面和声音均由代码生成。
