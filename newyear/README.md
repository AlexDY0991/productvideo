# 《翻篇》/ Turn the Page — CoolFly 2026 → 2027 跨年短片

28 s · 1920×1080 · 24 fps · 纯代码制作（three.js 建模与渲染 + Python 合成配乐），未使用任何 AI 生图 / 生视频工具。

- `coolfly-newyear-2027-zh.mp4` 中文版
- `coolfly-newyear-2027-en.mp4` 英文版

| 时间 | 画面 |
|---|---|
| 0–4 s | 雪山顶上的巨型翻页钟停在 2026，飞手站在 Urban 上等待 |
| 4–6 s | 四个动作踩四拍：护目镜落下、握把、涵道、离地 |
| 6–11 s | 峡谷倒计时 10 → 1，一拍一个数字；最后一页掉下，Urban 从空框里穿过 |
| 11–13 s | 冲向 2026，贴着「6」拉升 |
| 13–14 s | 音乐抽空，只剩两声秒针；整个画面像翻牌一样翻过去 |
| 14–18 s | 2027 日出 |
| 18–23 s | Dream ST、Dream Pro 加入编队，迎着太阳飞 |
| 23–28 s | 翻牌片尾：新年快乐 / HAPPY NEW YEAR，2026 → 2027 |

配乐为代码合成，零点后的旋律是《友谊地久天长》（Auld Lang Syne，苏格兰传统民谣，公版）。飞行器为示意模型，外观以实物为准。

## 重新渲染

依赖复用圣诞片：先在 `../christmas` 执行 `npm ci`，Python 需要 numpy、scipy。

```bash
node render.mjs build/plates --mode plate --n 8            # 无字画面（约 20 分钟，4 核 CPU）
node render.mjs build/en --plates build/plates --mode text --lang en
node render.mjs build/zh --plates build/plates --mode text --lang zh
python3 score.py build/score.wav
../christmas/encode.sh build/en build/score.wav coolfly-newyear-2027-en.mp4 22
```

改文案只需改 `src/film.js` 的 `overlay()`，再跑加字和编码两步。
