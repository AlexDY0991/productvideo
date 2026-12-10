#!/usr/bin/env bash
# Style anchor candidates (GUIDE 6.1): L08 Maldives, 4 approaches x 2.
set -u
export PATH="$HOME/.local/bin:$PATH"
PID='eca06a15-039e-4398-b0f5-d4b9c08ed972'
OUT=/home/user/productvideo/coolfly-2026-flightlog/notes/jimeng_style_anchor_submit.jsonl
: > "$OUT"

SCENE='场景内容：马尔代夫两座小岛，碧蓝透明浅海，白色沙滩，椰子树，水上木屋，两岛之间是一片开阔平静的海面，晴天。'
NO='画面中不要任何文字、字母、数字、logo、招牌、水印；不要飞机、直升机、无人机或任何飞行器；不要人物；不要玻璃拟态、科幻 HUD 界面、霓虹赛博朋克、像素风、渐变背景。'
BASE='3D 等距视角微缩模型场景，一座漂浮在纯色背景上的圆形底座小岛，模型居中，四周留白充足，哑光黏土与树脂质感，柔和棚拍光，轻微景深，色调克制：奶白与石墨深灰为主，少量品牌橙 #FF5A00 点缀，干净精致，有设计感，画面中央预留一块开阔空地，'

A="${BASE}纯色背景 #F2EEE6。${SCENE}${NO}"
B="3D 等距视角精致桌面微缩模型，俯视约 35 度，一块厚实的圆形底座漂浮在纯色背景上，底座侧面露出整齐的分层剖面（白沙层、岩层、透明海水层），模型居中，四周留白充足，哑光黏土质感，海水是晶莹树脂，柔和棚拍光，轻微景深，色调克制：奶白与石墨深灰为主，少量品牌橙 #FF5A00 点缀，画面中央预留一块开阔海面，纯色背景 #F2EEE6。${SCENE}${NO}"
C="${BASE}海水是通透的树脂，能看见浅海底的沙纹和小礁石，正午明亮柔光，移轴摄影般的微缩感，纯色背景 #F2EEE6。${SCENE}${NO}"
D="${BASE}透明背景，底座下方有柔和的接触阴影。${SCENE}${NO}"

submit() { # key prompt [extra flags...]
  local key="$1" prompt="$2"; shift 2
  local r
  r=$(dreamina-canvas node create image --project-id "$PID" --mode t2i --model seedream_5.5 --ratio 1:1 \
      --resolution 2K --count 1 --prompt "$prompt" --title "风格锚点 $key" "$@" --run --non-interactive --format json)
  local code=$?
  printf '{"key":"%s","exit":%s,"resp":%s}\n' "$key" "$code" "${r:-null}" >> "$OUT"
}

submit A1 "$A" & submit A2 "$A" &
submit B1 "$B" & submit B2 "$B" &
submit C1 "$C" & submit C2 "$C" &
submit D1 "$D" --background transparent & submit D2 "$D" --background transparent &
wait
