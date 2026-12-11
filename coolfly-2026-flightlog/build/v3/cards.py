"""Typography for the v3 journey: stop cards, preface, finale, world tags, tip pills, launch screen.

All text is rendered to PNG (Chromium) at the 1080-wide canvas scale. On a phone the canvas shows at about
0.36 x, so body copy is set at 40 px (~15 px on screen), titles at 66 px (~24 px), labels at 28 px (~10 px).
"""
from __future__ import annotations

import html

INK = "#1D1D1F"
ORANGE = "#FF5A00"
GREY = "#8A8478"
TEXT = "#4A463F"
PAPER = "#FCFAF6"
RULE = "rgba(29,29,31,.09)"

F_TXT = "'Inter','Noto Sans CJK SC',sans-serif"
F_DISP = "'Inter Display','Noto Sans CJK SC',sans-serif"
F_CODE = "'IBM Plex Mono','Noto Sans CJK SC',monospace"
SHADOW = "0 30px 60px -22px rgba(38,26,12,.50),0 3px 8px rgba(38,26,12,.12)"
M = 30  # transparent margin around every card, for its shadow

E = html.escape
TYPESET = "line-break:strict;text-wrap:pretty;font-kerning:normal;font-feature-settings:'palt' 0"


def _box(w: int, inner: str, pad: str = "50px 58px 56px") -> str:
    return (f'<div style="position:absolute;left:{M}px;top:{M - 4}px;width:{w}px;box-sizing:border-box;padding:{pad};'
            f'background:{PAPER};border-radius:24px;box-shadow:{SHADOW}">{inner}</div>')


def progress(i: int, n: int, w: int) -> str:
    """The year as a route: n stops on a hairline, the ones flown in ink, this one orange."""
    gap = w / (n - 1)
    dots = []
    for k in range(n):
        x = k * gap
        if k == i:
            dots.append(f'<div style="position:absolute;left:{x - 11:.1f}px;top:-11px;width:22px;height:22px;'
                        f'border-radius:50%;background:{ORANGE};box-shadow:0 0 0 7px rgba(255,90,0,.16)"></div>')
        else:
            fill = INK if k < i else PAPER
            dots.append(f'<div style="position:absolute;left:{x - 6:.1f}px;top:-6px;width:12px;height:12px;'
                        f'border-radius:50%;box-sizing:border-box;background:{fill};'
                        f'border:2px solid {INK};opacity:{.5 if k < i else .28}"></div>')
    done = i * gap
    return (f'<div style="position:relative;height:2px;margin:46px 8px 6px;background:{RULE}">'
            f'<div style="position:absolute;left:0;top:0;width:{done:.1f}px;height:2px;background:{INK};opacity:.4">'
            f'</div>{"".join(dots)}</div>')


def stop_card(num: str, place: str, date: str, title: str, body: str, w: int = 900, of: int = 11) -> str:
    """One leg of the year: number, place and date, a short title, two or three lines of copy, the route."""
    head = (f'<div style="display:flex;align-items:center">'
            f'<div style="font:600 60px/1 {F_DISP};color:{ORANGE};letter-spacing:-1px;'
            f'font-variant-numeric:tabular-nums">{E(num)}</div>'
            f'<div style="width:2px;height:34px;background:{RULE};margin:0 24px 0 26px"></div>'
            f'<div style="font:500 30px/1 {F_TXT};color:{INK};opacity:.72;letter-spacing:2px">{E(place)}</div>'
            f'<div style="margin-left:auto;font:500 27px/1 {F_CODE};color:{GREY};letter-spacing:1.5px">{E(date)}</div>'
            f'</div>')
    rule = f'<div style="height:2px;background:{RULE};margin:32px 0 34px"></div>'
    t = f'<div style="font:700 68px/1.22 {F_DISP};color:{INK};letter-spacing:1px">{E(title)}</div>'
    b = (f'<div style="font:400 40px/1.72 {F_TXT};color:{TEXT};margin-top:22px;{TYPESET}">{E(body)}</div>')
    return _box(w, head + rule + t + b + progress(int(num) - 1, of, w - 116 - 16))


def preface_card(kicker: str, title: str, lines: list[str], w: int = 480) -> str:
    """The opening note: short lines, one thought per line, the last line in ink."""
    k = f'<div style="font:600 24px/1 {F_CODE};color:{ORANGE};letter-spacing:5px">{E(kicker)}</div>'
    t = f'<div style="font:700 54px/1.22 {F_DISP};color:{INK};letter-spacing:3px;margin-top:30px">{E(title)}</div>'
    rule = f'<div style="width:56px;height:4px;background:{ORANGE};margin:32px 0 30px;border-radius:2px"></div>'
    ps = "".join(
        f'<div style="font:{"600" if i == len(lines) - 1 else "400"} 38px/1.66 {F_TXT};'
        f'color:{INK if i == len(lines) - 1 else TEXT};margin-top:{0 if i == 0 else 20}px;{TYPESET}">{E(s)}</div>'
        for i, s in enumerate(lines))
    return _box(w, k + t + rule + ps, pad="52px 50px 56px")


def finale_card(kicker: str, place: str, line: str, when: str, w: int = 960) -> str:
    """Next stop: CES 2027. Big destination, one line of copy, the booth (the sign-off moved to finale_sign)."""
    k = (f'<div style="display:flex;align-items:center;font:600 26px/1 {F_CODE};letter-spacing:5px;color:{ORANGE}">'
         f'{E(kicker)}<div style="flex:1;height:2px;background:{RULE};margin-left:26px"></div></div>')
    dest = (f'<div style="display:flex;align-items:baseline;gap:26px;margin-top:34px">'
            f'<div style="font:700 112px/1 {F_DISP};color:{INK};letter-spacing:-2px">CES 2027</div>'
            f'<div style="font:500 34px/1 {F_TXT};color:{GREY};letter-spacing:3px">{E(place)}</div></div>')
    ln = f'<div style="font:400 40px/1.6 {F_TXT};color:{TEXT};margin-top:30px;{TYPESET}">{E(line)}</div>'
    data = (f'<div style="display:inline-block;margin-top:30px;padding:16px 22px;border-radius:12px;'
            f'background:rgba(255,90,0,.08);font:600 32px/1 {F_TXT};color:{INK};letter-spacing:1px">{E(when)}</div>')
    return _box(w, k + dest + ln + data, pad="52px 60px 56px")


def finale_sign(kicker: str, lead: str, sign: str, logo: str, w: int = 1080) -> str:
    """The last screen, set straight on the sunset clouds: a thank-you line, the slogan, the logo."""
    glow = "text-shadow:0 0 26px rgba(255,247,238,.95),0 0 8px rgba(255,247,238,.9)"
    sign_cn, _, sign_en = sign.partition("  ")
    return (f'<div style="position:absolute;left:0;top:30px;width:{w}px;text-align:center">'
            f'<div style="font:600 26px/1 {F_CODE};color:{ORANGE};letter-spacing:8px;{glow}">{E(kicker)}</div>'
            f'<div style="font:500 42px/1.4 {F_TXT};color:{TEXT};margin-top:40px;letter-spacing:2px;{glow}">{E(lead)}</div>'
            f'<div style="font:800 124px/1.1 {F_DISP};color:{INK};margin-top:44px;letter-spacing:10px;{glow}">'
            f'{E(sign_cn)}</div>'
            f'<div style="font:600 28px/1 {F_TXT};color:{ORANGE};margin-top:34px;letter-spacing:9px;'
            f'text-transform:uppercase;{glow}">{E(sign_en)}</div>'
            f'<div style="width:64px;height:5px;border-radius:3px;background:{ORANGE};margin:52px auto 0"></div>'
            f'<img src="{logo}" style="height:62px;display:block;margin:50px auto 0;'
            f'filter:drop-shadow(0 0 14px rgba(255,247,238,.95))"></div>')


def tag(num: str, label: str) -> str:
    """Place label baked into the world."""
    n = (f'<span style="display:inline-block;min-width:40px;height:40px;line-height:40px;border-radius:20px;'
         f'background:{ORANGE};color:#fff;text-align:center;font:600 22px/40px {F_DISP};padding:0 4px;'
         f'box-sizing:border-box">{E(num)}</span>') if num else ""
    return (f'<div style="position:absolute;left:12px;top:10px;display:inline-flex;align-items:center;gap:14px;'
            f'padding:10px 24px 10px {12 if num else 24}px;background:rgba(252,250,246,.95);border-radius:40px;'
            f'font:600 26px/1 {F_TXT};color:{INK};letter-spacing:2px;'
            f'box-shadow:0 8px 18px -6px rgba(38,26,12,.45)">{n}<span>{E(label)}</span></div>')


def pill(text: str) -> str:
    """Tap hint under the hovering aircraft."""
    return (f'<div style="position:absolute;left:16px;top:12px;display:inline-flex;align-items:center;gap:18px;'
            f'padding:20px 36px 20px 28px;background:{INK};border-radius:60px;font:500 32px/1 {F_TXT};color:#fff;'
            f'letter-spacing:4px;box-shadow:0 12px 24px -8px rgba(0,0,0,.5)">'
            f'<span style="width:16px;height:16px;border-radius:50%;background:{ORANGE};'
            f'box-shadow:0 0 0 7px rgba(255,90,0,.3)"></span>{E(text)}</div>')


def launch_screen(w: int = 600, h: int = 460) -> str:
    """The launch-event theme on the stage screen (warped onto the screen afterwards)."""
    return (f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;background:{INK}">'
            f'<div style="font:600 34px/1 {F_CODE};color:{ORANGE};letter-spacing:10px">COOLFLY 2026</div>'
            f'<div style="font:900 118px/1.12 {F_DISP};color:#fff;margin-top:30px;letter-spacing:6px">这一次，</div>'
            f'<div style="font:900 118px/1.12 {F_DISP};color:#fff;letter-spacing:6px">真的能飞</div>'
            f'</div>')
