# CoolFly 圣诞短片《轮到驯鹿飞》

28 s · 1920×1080 · 24 fps · 纯代码制作，没有使用任何 AI 生图 / 生视频素材。

**成片：`coolfly-christmas-2026.mp4`（中文版）、`coolfly-christmas-2026-en.mp4`（纯英文版）**

## 故事

驯鹿拉了两百年雪橇，今年收到一台 Dream ST。它戴上头盔自己飞上天，用光轨盘出一棵圣诞树，自己停在树顶当那颗星。地面上，圣诞老人只好自己拉雪橇。

| 时间 | 画面 |
|---|---|
| 0–3 s | 雪夜，老人打瞌睡，驯鹿套着雪橇。字幕「拉了两百年雪橇」 |
| 3–6.5 s | 驯鹿叹气 → 礼盒砸进雪地 → 标签「给 驯鹿」，盒子开始抖 |
| 6.5–9 s | 开箱，Dream ST 升起，四条机臂按拍依次展开 |
| 9–11 s | 入座、头盔、护目镜、鼻灯点亮；旋翼起转吹雪 |
| 11–13 s | 起飞，雪浪掀飞老人的帽子 |
| 13–15.5 s | 林间穿行。字幕「今年，轮到驯鹿自己飞」 |
| 15.5–17.5 s | 掠过满月 |
| 17.5–23 s | 绕飞画出光轨圣诞树，到顶亮星 |
| 23–28 s | 圣诞快乐 / MERRY CHRISTMAS / CoolFly；老人拖着雪橇走过 |

## 实现

- `src/craft.js`：Dream ST 程序化模型（桁架、整流罩、可折叠机臂、四轴八桨），比例参照 VI 手册产品图；机头编号「25」是 12 月 25 日的彩蛋
- `src/cast.js`：驯鹿、圣诞老人、雪橇、礼盒、雪人
- `src/world.js`：雪原、松林、极光、月亮、粒子、光树
- `src/film.js`：分镜、机位、表演、字幕（时间的纯函数，任意时刻可复现）
- `src/post.js`：多重采样运动模糊 / 景深、辉光、调色
- `src/logo.js`：取自 VI 手册的矢量 Logo
- `score.py`：配乐与音效合成。旋律为公版作品 Shchedryk（1916）与英国传统民谣 We Wish You a Merry Christmas，180 BPM，1 小节 = 1 秒，切点与画面对齐

## 重新渲染

需要 Node 22、Playwright Chromium、Python（numpy、scipy、pillow）和 ffmpeg。

```bash
npm install
mkdir -p build && python3 score.py build/score_raw.wav
node render.mjs build/final --n 10 --workers 4
./encode.sh build/final build/score_raw.wav coolfly-christmas-2026.mp4 22
```

英文版：渲染时加 `--lang en`，输出到另一个目录后同样用 `encode.sh` 合成。

低清预览：`node render.mjs build/draft --scale 0.5 --n 3`；单帧：`--stills 9.95,26.9`；逐帧质检：`python3 qa.py build/final`。
