"""S00 cover: a graphite passport-style flight log on the desk.

Tap 1: the cover folds open on its spine -> data page of the holder (Dream ST).
Tap 2: the aircraft lifts out of its ID photo and hovers over the page; departure stamp; title.

python3 build/v2/cover.py  -> assets/v2/s00_*.png|jpg + layout in assets/v2/layout_s00.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit as K  # noqa: E402
from kit import E  # noqa: E402

ROOT = K.ROOT
OUT = ROOT / "assets" / "v2"
W, H = 1080, 1960
PX, PY, PW, PH = 90, 140, 900, 1280          # passport rect on the desk
WIN = (140, 330, 400, 500)                   # photo window on the data page (x, y, w, h)
HOVER_W = 600
HOVER_C = (540, 760)                         # hover centre after take-off

LOGO = K.data_uri(ROOT / "assets" / "brand" / "logo_dark.png")


def desk(extra: str = "", fill: bool = True) -> str:
    shadow = (f'<div style="position:absolute;left:{PX + 10}px;top:{PY + 34}px;width:{PW - 10}px;height:{PH - 20}px;'
              f'border-radius:40px;box-shadow:0 40px 80px rgba(60,45,30,.28),0 8px 18px rgba(60,45,30,.18)"></div>')
    pages = (f'<div style="position:absolute;left:{PX + 14}px;top:{PY + 10}px;width:{PW}px;height:{PH}px;border-radius:30px;'
             f'background:#EDE7DC;box-shadow:inset -2px -2px 0 #DCD4C6"></div>'
             f'<div style="position:absolute;left:{PX + 7}px;top:{PY + 5}px;width:{PW}px;height:{PH}px;border-radius:30px;'
             f'background:#F4EFE6;box-shadow:inset -1px -1px 0 #E0D8CB"></div>')
    bg = f'<div style="position:absolute;inset:0;background:{K.PAPER}"></div>' if fill else ""
    return f"{bg}{shadow}{pages}{extra}"


def foil(inner_css: str) -> str:
    return (f"background:linear-gradient(118deg,#FF8A45 0%,#FF5A00 28%,#D94A00 48%,#FF7A2E 66%,#FF5A00 84%,#E85200 100%);"
            f"{inner_css}")


def cover_face() -> str:
    """The closed cover, drawn inside the passport rect (absolute coords of the page)."""
    cx, cy = PX + PW / 2, PY + 700
    emboss = "".join([
        K.spiro(cx, cy, 300, 105, 150, "#111113", 1.4, 0.8).replace('points="', 'transform="translate(1.5 1.8)" points="'),
        K.spiro(cx, cy, 300, 105, 150, "#45454C", 1.3, 1),
        K.rosette(cx, cy, 340, 9, 36, 6, 9, "#3E3E45", 1.1, 1),
        K.rosette(cx, cy, 418, 6, 48, 3, 8, "#3A3A41", 1.0, 1),
    ])
    grain = (f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="30" filter="url(#grain)" opacity="1"/>')
    ring = f"""
      <circle cx="{cx}" cy="{cy}" r="168" fill="none" stroke="url(#foil)" stroke-width="3"/>
      <circle cx="{cx}" cy="{cy}" r="150" fill="none" stroke="url(#foil)" stroke-width="1.5"/>
      <path id="ringpath" d="M {cx - 159} {cy} a 159 159 0 1 1 318 0 a 159 159 0 1 1 -318 0" fill="none"/>
      <text font-family="Noto Sans" font-weight="500" font-size="15" letter-spacing="4.2" fill="url(#foil)">
        <textPath href="#ringpath">COOLFLY · FLIGHT LOG · 2026 · BORN TO RISE · 生而向上 · HGH · LAS · COOLFLY · FLIGHT LOG ·</textPath></text>
      <g stroke="url(#foil)" fill="none" stroke-linecap="round">
        <line x1="{cx - 62}" y1="{cy - 62}" x2="{cx + 62}" y2="{cy + 62}" stroke-width="7"/>
        <line x1="{cx + 62}" y1="{cy - 62}" x2="{cx - 62}" y2="{cy + 62}" stroke-width="7"/>
        <circle cx="{cx - 66}" cy="{cy - 66}" r="40" stroke-width="4"/><circle cx="{cx + 66}" cy="{cy - 66}" r="40" stroke-width="4"/>
        <circle cx="{cx - 66}" cy="{cy + 66}" r="40" stroke-width="4"/><circle cx="{cx + 66}" cy="{cy + 66}" r="40" stroke-width="4"/>
        <circle cx="{cx - 66}" cy="{cy - 66}" r="27" stroke-width="1.6"/><circle cx="{cx + 66}" cy="{cy - 66}" r="27" stroke-width="1.6"/>
        <circle cx="{cx - 66}" cy="{cy + 66}" r="27" stroke-width="1.6"/><circle cx="{cx + 66}" cy="{cy + 66}" r="27" stroke-width="1.6"/>
      </g>
      <rect x="{cx - 26}" y="{cy - 34}" width="52" height="68" rx="16" fill="url(#foil)"/>
      <path d="M {cx} {cy - 20} l 12 14 h -7 v 18 h -10 v -18 h -7 z" fill="{K.COVER}"/>
    """
    defs = K.ink_defs() + """
      <linearGradient id="foil" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#FF8A45"/><stop offset=".3" stop-color="#FF5A00"/>
        <stop offset=".52" stop-color="#D94A00"/><stop offset=".7" stop-color="#FF7A2E"/><stop offset="1" stop-color="#E85200"/>
      </linearGradient>
      <radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>
        <stop offset="1" stop-color="#000" stop-opacity=".38"/></radialGradient>"""
    body = (f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="30" fill="{K.COVER}"/>'
            f'{emboss}{grain}{ring}'
            f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="30" fill="url(#vig)"/>'
            f'<rect x="{PX + 1.5}" y="{PY + 1.5}" width="{PW - 3}" height="{PH - 3}" rx="29" fill="none" '
            f'stroke="#4A4A50" stroke-width="1.5" opacity=".55"/>'
            f'<rect x="{PX + 26}" y="{PY + 26}" width="{PW - 52}" height="{PH - 52}" rx="18" fill="none" '
            f'stroke="#38383D" stroke-width="1.2" stroke-dasharray="2 6"/>')
    art = K.svg(W, H, body, defs)
    logo_w = 330
    logo = (f'<div style="position:absolute;left:{(W - logo_w) / 2}px;top:{PY + 150}px;width:{logo_w}px;height:{logo_w * 517 / 2463:.0f}px;'
            + foil(f"-webkit-mask:url({LOGO}) center/contain no-repeat;mask:url({LOGO}) center/contain no-repeat;") + '"></div>')
    title = (f'<div style="position:absolute;left:0;width:{W}px;top:{PY + 935}px;text-align:center">'
             f'<div style="display:inline-block;font:500 92px/1 {K.F_CJK};letter-spacing:30px;margin-left:30px;'
             + foil("-webkit-background-clip:text;background-clip:text;color:transparent;") + '">飞行日志</div>'
             f'<div style="font:300 40px/1 {K.F_SANS};letter-spacing:22px;margin:34px 0 0 22px;'
             + foil("-webkit-background-clip:text;background-clip:text;color:transparent;") + '">FLIGHT LOG</div>'
             f'<div style="font:300 34px/1 {K.F_MONO};letter-spacing:16px;margin:26px 0 0 16px;color:#8E8E93">2026</div></div>')
    edge = (f'<div style="position:absolute;left:{PX + 60}px;top:{PY + PH - 92}px;width:{PW - 120}px;text-align:center;'
            f'font:500 19px/1 {K.F_MONO};letter-spacing:7px;color:#76767C;white-space:nowrap">HGH · LAS · OSH · BER · PAR · MLE · SHA</div>')
    return art + logo + title + edge


def data_page(with_aircraft: bool, departed: bool = False, fill: bool = True) -> str:
    tint, tint2 = K.TINTS["S00"]
    x0, y0 = PX, PY
    sec = "".join([
        f'<g transform="translate({x0} {y0})">{K.line_field(PW, PH, tint2, gap=9, amp=7, period=210, opacity=.55)}</g>',
        K.rosette(x0 + 660, y0 + 600, 120, 10, 24, 14, 8, tint, 0.9, 0.55),
        K.spiro(x0 + 660, y0 + 600, 210, 77, 95, tint, 0.8, 0.55),
        K.wave_band(x0 + 40, x0 + PW - 40, y0 + 120, 26, 7, 9, tint, 0.9, 0.8),
        K.wave_band(x0 + 40, x0 + PW - 40, y0 + PH - 300, 20, 6, 12, tint2, 0.9, 0.9),
    ])
    clip = f'<clipPath id="pg"><rect x="{x0}" y="{y0}" width="{PW}" height="{PH}" rx="30"/></clipPath>'
    page = (f'<rect x="{x0}" y="{y0}" width="{PW}" height="{PH}" rx="30" fill="{K.PAGE}"/>'
            f'<g clip-path="url(#pg)">{sec}'
            # spine: the page bends into the binding on the left
            f'<rect x="{x0}" y="{y0}" width="70" height="{PH}" fill="url(#spine)"/></g>')
    defs = clip + """<linearGradient id="spine" x1="0" x2="1"><stop offset="0" stop-color="#5A4632" stop-opacity=".20"/>
        <stop offset=".45" stop-color="#5A4632" stop-opacity=".06"/><stop offset="1" stop-color="#5A4632" stop-opacity="0"/></linearGradient>
        <linearGradient id="studio" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9E7E2"/><stop offset="1" stop-color="#D9D6CF"/></linearGradient>"""
    wx, wy, ww, wh = WIN
    wx, wy = x0 + wx - PX, y0 + wy - PY
    window = (f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="16" fill="url(#studio)"/>'
              + K.rosette(wx + ww - 20, wy + wh - 30, 40, 5, 18, 6, 5, "#FF5A00", 0.9, 0.55))
    overlay_lines = (f'<g clip-path="url(#win)">{K.line_field(W, H, "#B9B2A6", gap=11, amp=5, period=160, width=.5, opacity=.35)}</g>')
    defs += f'<clipPath id="win"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="16"/></clipPath>'
    art = K.svg(W, H, page + window, defs)

    ac = ""
    if with_aircraft:
        ac = (f'<div style="position:absolute;left:{wx}px;top:{wy}px;width:{ww}px;height:{wh}px;border-radius:16px;overflow:hidden">'
              f'<img src="{K.data_uri(OUT / "air_dreamst_pilot.png")}" style="position:absolute;left:-14px;top:170px;width:{ww + 28}px"></div>')
    elif departed:
        ac = (f'<div style="position:absolute;left:{wx}px;top:{wy + wh / 2 - 40}px;width:{ww}px;text-align:center;'
              f'font:500 22px/1.7 {K.F_SANS};letter-spacing:6px;color:#A39C90">已起飞<br>DEPARTED</div>')
    ghost = ""
    if with_aircraft or departed:
        ghost = (f'<img src="{K.data_uri(OUT / "air_dreamst_pilot.png")}" style="position:absolute;left:{x0 + 650}px;'
                 f'top:{y0 + 930}px;width:190px;opacity:.16;filter:grayscale(1) sepia(1) hue-rotate(-20deg) saturate(3)">')
    over = K.svg(W, H, overlay_lines, f'<clipPath id="win"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="16"/></clipPath>')

    fx = x0 + 500
    fields = "".join([
        K.field("类型", "Type", "个人飞行器", fx, y0 + 200, w=420),
        K.field("姓名", "Name", "DREAM ST", fx, y0 + 300, w=420, mono=True),
        K.field("籍贯", "Place of origin", "杭州 HANGZHOU", fx, y0 + 400, w=420),
        K.field("签发日期", "Date of issue", "01 JAN 2026", fx, y0 + 500, w=420, mono=True),
        K.field("有效期至", "Date of expiry", "生而向上", fx, y0 + 600, w=420),
    ])
    head = (f'<div style="position:absolute;left:{x0 + 50}px;top:{y0 + 56}px;font:500 24px/1 {K.F_CJK};letter-spacing:8px;color:{K.INK}">'
            f'飞行日志 <span style="font:300 22px/1 {K.F_SANS};letter-spacing:6px;color:{K.GREY}">FLIGHT LOG</span></div>'
            f'<div style="position:absolute;right:{W - x0 - PW + 50}px;top:{y0 + 58}px;font:400 22px/1 {K.F_MONO};letter-spacing:4px;color:{K.GREY}">'
            f'No. <span style="color:{K.ORANGE}">CF·2026</span></div>')
    sign = (f'<div style="position:absolute;left:{x0 + 50}px;top:{y0 + 870}px;font:500 20px/1 {K.F_SANS};letter-spacing:2.5px;color:{K.GREY}">'
            f'持有人签名 / SIGNATURE OF HOLDER</div>'
            f'<div style="position:absolute;left:{x0 + 64}px;top:{y0 + 912}px;width:300px;height:63px;transform:rotate(-4deg);opacity:.85;'
            f'background:{K.INK};-webkit-mask:url({LOGO}) left/contain no-repeat"></div>'
            f'<div style="position:absolute;left:{x0 + 50}px;top:{y0 + 1000}px;width:400px;height:1.5px;background:#CFC7B8"></div>')
    mrz_y = y0 + PH - 230
    mrzband = (f'<div style="position:absolute;left:{x0}px;top:{mrz_y - 34}px;width:{PW}px;height:200px;'
               f'background:rgba(255,255,255,.42)"></div>')
    mz = K.mrz([K.mrz_line("P", "CFY", "DREAM ST", "", "FLIGHT LOG 2026", n=34),
                K.mrz_line("HGH2026", "LAS", "09LEGS", "", "BORN TO RISE", n=34)],
               x0 + 50, mrz_y, size=30, spacing=3.6)
    micro = (K.microtext(x0 + 50, y0 + 102, PW - 100, size=11)
             + K.microtext(x0 + 50, y0 + PH - 50, PW - 100, size=11))
    return desk(fill=fill) + art + ac + over + ghost + head + fields + sign + mrzband + mz + micro


D = 250                                      # the book drops this far while the aircraft lifts off
HOVER_TOP = 50


def arrow_html() -> tuple[str, int, int]:
    w, h = 520, 150
    html = (f'<div style="position:absolute;left:0;top:0;width:{w}px;text-align:center;font:500 25px/1 {K.F_CJK};'
            f'letter-spacing:6px;color:{K.GREY}">向下翻页 · 2026 的每一站</div>'
            f'<svg width="{w}" height="90" style="position:absolute;left:0;top:52px">'
            f'<polyline points="{w / 2 - 26},20 {w / 2},44 {w / 2 + 26},20" fill="none" stroke="{K.ORANGE}" stroke-width="5" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="{w / 2 - 26},46 {w / 2},70 {w / 2 + 26},46" fill="none" stroke="{K.ORANGE}" stroke-width="5" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity=".45"/></svg>')
    return html, w, h


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    work = ROOT / "assets" / "work" / "v2"
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT / "build"))
    from scene_prep import grade_sprite
    from legs import hint_pill
    sp = Image.open(ROOT / "assets/raw/round1/P_dreamst_pilot_v1.png").convert("RGBA")
    sp = sp.crop(sp.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    sp = grade_sprite(sp, warmth=0.03, contrast=0.97, sat=0.96)
    sp = sp.resize((HOVER_W, round(sp.height * HOVER_W / sp.width)), Image.LANCZOS)
    sp.save(OUT / "air_dreamst_pilot.png")

    h1, w1, hh1 = hint_pill("轻触 · 翻开飞行日志")
    h2, w2, hh2 = hint_pill("轻触 · 起飞")
    ar, wa, ha = arrow_html()
    jobs = [
        {"html": desk(cover_face()), "width": W, "height": H, "out": str(work / "s00_closed.png")},
        {"html": cover_face(), "width": W, "height": H, "out": str(work / "s00_cover.png")},
        {"html": data_page(True), "width": W, "height": H, "out": str(work / "s00_open.png")},
        {"html": f'<div style="position:absolute;inset:0;background:{K.PAPER}"></div>', "width": W, "height": H,
         "out": str(work / "s00_desk.png")},
        {"html": data_page(False, departed=True, fill=False), "width": W, "height": H, "out": str(work / "s00_book.png")},
        {"html": h1, "width": w1, "height": hh1, "out": str(OUT / "s00_hint1.png")},
        {"html": h2, "width": w2, "height": hh2, "out": str(OUT / "s00_hint2.png")},
        {"html": ar, "width": wa, "height": ha, "out": str(OUT / "s00_arrow.png")},
    ]
    K.render(jobs)

    def jpg(name: str, q: int = 86) -> None:
        Image.open(work / f"{name}.png").convert("RGB").save(OUT / f"{name}.jpg", quality=q, optimize=True, progressive=True)

    jpg("s00_closed")
    jpg("s00_open")
    # the desk is flat paper: a tiny image stretched to the screen is enough
    Image.new("RGB", (54, 98), tuple(int(K.PAPER[i:i + 2], 16) for i in (1, 3, 5))).save(OUT / "s00_desk.jpg", quality=95)
    cov = Image.open(work / "s00_cover.png")
    cov.crop((PX, PY, PX + PW, PY + PH)).save(OUT / "s00_cover.png", optimize=True)
    book = Image.open(work / "s00_book.png")
    bb = book.getchannel("A").getbbox()
    book.crop(bb).save(OUT / "s00_book.png", optimize=True)
    K.quant(OUT / "s00_cover.png")
    K.quant(OUT / "s00_book.png")

    st = Image.open(OUT / "stamp_S00.png")
    st = st.resize((round(st.width * .8), round(st.height * .8)), Image.LANCZOS)
    st.save(OUT / "s00_stamp.png")
    wx, wy, ww, wh = WIN
    air_h = sp.height
    s0 = (ww + 28) / HOVER_W
    layout = dict(
        h=H, D=D,
        closed=dict(img="s00_closed.jpg", x=0, y=0, w=W, h=H),
        open=dict(img="s00_open.jpg", x=0, y=0, w=W, h=H),
        desk=dict(img="s00_desk.jpg", x=0, y=0, w=W, h=H),
        cover=dict(img="s00_cover.png", x=PX, y=PY, w=PW, h=PH, hinge=PX),
        book=dict(img="s00_book.png", x=bb[0], y=bb[1] + D, w=bb[2] - bb[0], h=bb[3] - bb[1]),
        air=dict(img="air_dreamst_pilot.png", x=round(W / 2 - HOVER_W / 2), y=HOVER_TOP, w=HOVER_W, h=air_h,
                 s0=s0, x0=wx - 14, y0=wy + 170),
        stamp=dict(img="s00_stamp.png", x=round(wx + ww - 40 - st.width / 2), y=round(wy + wh - 30 - st.height / 2 + D),
                   w=st.width, h=st.height),
        hint1=dict(img="s00_hint1.png", x=round(W / 2 - w1 / 2), y=PY + PH + 70, w=w1, h=hh1),
        hint2=dict(img="s00_hint2.png", x=round(W / 2 - w2 / 2), y=PY + PH + 70, w=w2, h=hh2),
        arrow=dict(img="s00_arrow.png", x=round(W / 2 - wa / 2), y=PY + PH + D + 70, w=wa, h=ha),
    )
    (OUT / "layout_s00.json").write_text(json.dumps(layout, indent=1))
    for f in ("s00_closed.png", "s00_open.png", "s00_departed.png"):
        (OUT / f).unlink(missing_ok=True)
    print("ok")


if __name__ == "__main__":
    main()
