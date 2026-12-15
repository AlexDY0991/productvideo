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


# names that must not break across lines
KEEP_TOGETHER = ["Dream ST", "Dream Pro", "R&A PARK", "FAA Part 103", "A3 Ultra", "T800", "NA80", "CES", "IFA", "EAA"]


def nobreak(text: str) -> str:
    """Escaped text with the names in KEEP_TOGETHER kept on one line."""
    out = E(text)
    for name in KEEP_TOGETHER:
        e = E(name)
        out = out.replace(e, f'<span style="white-space:nowrap">{e}</span>')
    return out


def stop_card(num: str, place: str, date: str, title: str, body: str, w: int = 900) -> str:
    """One leg of the year: number, place and date, a short title, two or three lines of copy."""
    head = (f'<div style="display:flex;align-items:center">'
            f'<div style="font:600 60px/1 {F_DISP};color:{ORANGE};letter-spacing:-1px;'
            f'font-variant-numeric:tabular-nums">{E(num)}</div>'
            f'<div style="width:2px;height:34px;background:{RULE};margin:0 24px 0 26px"></div>'
            f'<div style="font:500 30px/1 {F_TXT};color:{INK};opacity:.72;letter-spacing:2px">{E(place)}</div>'
            f'<div style="margin-left:auto;font:500 27px/1 {F_CODE};color:{GREY};letter-spacing:1.5px">{E(date)}</div>'
            f'</div>')
    rule = f'<div style="height:2px;background:{RULE};margin:32px 0 34px"></div>'
    t = f'<div style="font:700 68px/1.22 {F_DISP};color:{INK};letter-spacing:1px">{nobreak(title)}</div>'
    b = (f'<div style="font:400 40px/1.72 {F_TXT};color:{TEXT};margin-top:22px;{TYPESET}">{nobreak(body)}</div>')
    return _box(w, head + rule + t + b)


def finale_card(kicker: str, place: str, line: str, when: str, w: int = 960) -> str:
    """Next stop: CES 2027. Big destination, one line of copy, the booth (the sign-off is in the ending lines)."""
    k = (f'<div style="display:flex;align-items:center;font:600 26px/1 {F_CODE};letter-spacing:5px;color:{ORANGE}">'
         f'{E(kicker)}<div style="flex:1;height:2px;background:{RULE};margin-left:26px"></div></div>')
    dest = (f'<div style="display:flex;align-items:baseline;gap:26px;margin-top:34px">'
            f'<div style="font:700 112px/1 {F_DISP};color:{INK};letter-spacing:-2px">CES 2027</div>'
            f'<div style="font:500 34px/1 {F_TXT};color:{GREY};letter-spacing:3px">{E(place)}</div></div>')
    ln = f'<div style="font:400 40px/1.6 {F_TXT};color:{TEXT};margin-top:30px;{TYPESET}">{E(line)}</div>'
    data = (f'<div style="display:inline-block;margin-top:30px;padding:16px 22px;border-radius:12px;'
            f'background:rgba(255,90,0,.08);font:600 32px/1 {F_TXT};color:{INK};letter-spacing:1px">{E(when)}</div>')
    return _box(w, k + dest + ln + data, pad="52px 60px 56px")


def _lines(lines: list[str], css: str, gap: int = 0) -> str:
    return "".join(f'<div style="{css};margin-top:{gap if i else 0}px">{E(t)}</div>' for i, t in enumerate(lines))


def preface(title: str, paragraphs: list[list[str]], w: int = 1080) -> str:
    """The opening note, set straight on the dawn sea (no glow or shadow): a title, a short orange rule, two centred
    paragraphs."""
    t = f'<div style="font:700 84px/1.2 {F_DISP};color:{INK};letter-spacing:6px">{E(title)}</div>'
    rule = f'<div style="width:64px;height:5px;border-radius:3px;background:{ORANGE};margin:44px auto 48px"></div>'
    body = f"font:400 38px/1.95 {F_TXT};color:{TEXT};letter-spacing:1.5px"
    ps = "".join(f'<div style="margin-top:{40 if i else 0}px">{_lines(p, body)}</div>' for i, p in enumerate(paragraphs))
    return f'<div style="position:absolute;left:0;top:30px;width:{w}px;text-align:center">{t}{rule}{ps}</div>'


def ending(kind: str, lines: list[str], sub: str = "", logo: str = "", w: int = 1080) -> str:
    """One group of the ending, set straight on the calm dusk sky and water (no glow or shadow): couplet, statement,
    thanks, or the sign with the logo."""
    box = f'position:absolute;left:0;top:30px;width:{w}px;text-align:center'
    if kind == "couplet":
        inner = _lines(lines, f"font:700 58px/1.55 {F_DISP};color:{INK};letter-spacing:10px")
    elif kind == "sign":
        inner = (f'<div style="font:800 108px/1.1 {F_DISP};color:{INK};letter-spacing:10px">{E(lines[0])}</div>'
                 f'<div style="font:600 32px/1 {F_TXT};color:{ORANGE};margin-top:30px;letter-spacing:9px">'
                 f'{E(sub)}</div>'
                 f'<div style="width:64px;height:5px;border-radius:3px;background:{ORANGE};margin:40px auto 0"></div>'
                 f'<img src="{logo}" style="height:56px;display:block;margin:40px auto 0">')
    else:                               # statement, thanks
        inner = _lines(lines, f"font:500 40px/1.8 {F_TXT};color:{TEXT};letter-spacing:3px")
    return f'<div style="{box}">{inner}</div>'


def start_pill(line: str, sub: str) -> str:
    """The cover's tap button, after the reference pack: a paper capsule, two centred lines, nothing else."""
    return (f'<div style="position:absolute;left:{M}px;top:{M - 6}px;padding:30px 64px 28px;background:{PAPER};'
            f'border:2px solid rgba(255,90,0,.38);border-radius:56px;text-align:center;'
            f'box-shadow:0 18px 36px -16px rgba(38,26,12,.45),0 2px 6px rgba(38,26,12,.10)">'
            f'<div style="font:600 38px/1.2 {F_TXT};color:{INK};letter-spacing:4px;white-space:nowrap">{E(line)}</div>'
            f'<div style="font:500 29px/1.2 {F_TXT};color:{ORANGE};letter-spacing:5px;margin-top:14px;white-space:nowrap">'
            f'{E(sub)}</div></div>')


def hint_pill(text: str) -> str:
    """Takes the tap button's place after the tap: the same paper capsule, one line and an arrow."""
    return (f'<div style="position:absolute;left:{M}px;top:{M - 6}px;padding:24px 52px;background:{PAPER};'
            f'border:2px solid rgba(29,29,31,.10);border-radius:50px;white-space:nowrap;'
            f'box-shadow:0 18px 36px -16px rgba(38,26,12,.45),0 2px 6px rgba(38,26,12,.10);'
            f'font:500 32px/1.2 {F_TXT};color:{INK};letter-spacing:4px">'
            f'{E(text)}<span style="color:{ORANGE};font-weight:700;margin-left:16px">↓</span></div>')


def launch_screen(title: str, w: int = 640, h: int = 360) -> str:
    """The launch stop's title on the 16:9 stage screen, in two lines at its comma (warped onto the painted screen
    afterwards)."""
    l1, l2 = title.split("，", 1)
    return (f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;background:{INK}">'
            f'<div style="font:600 30px/1 {F_CODE};color:{ORANGE};letter-spacing:10px">COOLFLY 2026</div>'
            f'<div style="font:900 112px/1.08 {F_DISP};color:#fff;margin-top:22px;letter-spacing:6px">{E(l1)}，</div>'
            f'<div style="font:900 112px/1.08 {F_DISP};color:#fff;letter-spacing:6px">{E(l2)}</div>'
            f'</div>')
