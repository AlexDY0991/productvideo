"""Typography for the v3 journey: stop cards, preface, finale, world tags, tip pills, launch screen.

All text is rendered to PNG (Chromium) at the 1080-wide canvas scale. On a phone the canvas shows at about
0.36 x, so body copy is set at 40 px (~15 px on screen), titles at 66 px (~24 px), labels at 28 px (~10 px).
"""
from __future__ import annotations

import html
import re

INK = "#1D1D1F"
ORANGE = "#FF5A00"
GREY = "#8A8478"
TEXT = "#4A463F"
PAPER = "#FCFAF6"
RULE = "rgba(29,29,31,.09)"

F_TXT = "'Inter','Noto Sans CJK SC',sans-serif"
F_DISP = "'Inter Display','Noto Sans CJK SC',sans-serif"
F_CODE = "'IBM Plex Mono','Noto Sans CJK SC',monospace"
M = 30  # transparent margin around every card

E = html.escape
TYPESET = "line-break:strict;text-wrap:pretty;font-kerning:normal;font-feature-settings:'palt' 0"


# names that must not break across lines
KEEP_TOGETHER = ["Maldives Expo 2026", "Dream ST", "Dream Pro", "R&A PARK", "FAA Part 103", "A3 Ultra", "T800", "NA80", "CES", "IFA", "EAA"]


def nobreak(text: str) -> str:
    """Escaped text with the names in KEEP_TOGETHER kept on one line."""
    out = E(text)
    for name in KEEP_TOGETHER:
        e = E(name)
        out = out.replace(e, f'<span style="white-space:nowrap">{e}</span>')
    return out


CARD_W = 760                        # stop cards: compact, after the reference pack (about 0.7 of the page)
PAPER_BG = "rgba(251,248,242,.97)"
EDGE = "rgba(150,118,80,.30)"
BROWN = "#6E6151"


def _paper(w: int, inner: str, pad: str = "50px 56px 50px") -> str:
    """A flat paper card: thin warm edge, no shadow, an orange bar on the left edge beside the title."""
    bar = (f'<div style="position:absolute;left:-2px;top:58px;width:8px;height:64px;border-radius:0 4px 4px 0;'
           f'background:{ORANGE}"></div>')
    return (f'<div style="position:absolute;left:{M}px;top:{M}px;width:{w}px;box-sizing:border-box;padding:{pad};'
            f'background:{PAPER_BG};border:2px solid {EDGE};border-radius:22px">{bar}{inner}</div>')


def _meta(lead: str, place: str, date: str) -> str:
    """The line under the title: orange number (or lead), place, and the date at the right."""
    return (f'<div style="display:flex;align-items:baseline;margin-top:16px">'
            f'<div style="font:600 32px/1 {F_DISP};color:{ORANGE};letter-spacing:1px;white-space:nowrap">{E(lead)}</div>'
            f'<div style="font:500 31px/1 {F_TXT};color:{BROWN};letter-spacing:2px;white-space:nowrap">'
            f'｜{E(place)}</div>'
            f'<div style="margin-left:auto;padding-left:20px;font:500 24px/1 {F_CODE};color:{GREY};letter-spacing:1px;'
            f'white-space:nowrap">{E(date)}</div></div>')


RULE_P = f'<div style="height:2px;background:{EDGE};margin:30px 0 26px"></div>'


def _em(text: str) -> float:
    """Rough width of a bold title in em: CJK and full-width 1, capitals .68, other Latin .58, spaces .26."""
    return sum(1.0 if ord(c) > 0x2E80 else .26 if c == " " else .68 if c.isupper() else .58 for c in text)


def title_px(title: str, inner: int, most: int = 60) -> int:
    """The biggest size, up to `most`, that keeps the title on one line."""
    return min(most, int(inner / (_em(title) * 1.04 + .02 * len(title))))


# Chinese words in the card copy that read badly split across two lines (企 / 业, 亮 / 相): kept whole
WORDS = sorted(["企业", "睿派", "完成", "亮相", "设计", "博览会", "提前", "感受", "飞行", "飞行器", "发布", "展出",
                "举行", "互动", "合作", "方案", "舞台", "市场", "交付", "执照", "框架", "机型", "展馆", "观众",
                "面对面", "看见", "中国人民财产保险", "中国太平洋财产保险", "一揽子", "覆盖", "双方大使馆", "马尔代夫", "邀请", "并完成了", "跨岛载人飞行", "行业首个", "第三者", "众擎", "空中", "无需", "飞行员", "超轻型", "该框架", "赛道", "表演", "电池", "热管理", "超低温", "杭州", "柏林", "欧洲", "海外"],
               key=len, reverse=True)
_WORDS = re.compile("|".join(WORDS))


def body_html(body: str) -> str:
    """nobreak(), with the WORDS kept whole too."""
    return _WORDS.sub(lambda m: f'<span style="white-space:nowrap">{m.group(0)}</span>', nobreak(body))


def stop_card(num: str, place: str, date: str, title: str, body: str, w: int = CARD_W) -> str:
    """One leg of the year, laid out like the reference pack's cards: a big title on one line, the number and place
    under it, a thin rule, then the copy."""
    px = title_px(title, w - 2 * 56 - 4)
    t = (f'<div style="font:700 {px}px/1.25 {F_DISP};color:{INK};letter-spacing:1px;white-space:nowrap">'
         f'{E(title)}</div>')
    b = f'<div style="font:400 36px/1.75 {F_TXT};color:{TEXT};{TYPESET}">{body_html(body)}</div>'
    return _paper(w, t + _meta(num, place, date) + RULE_P + b)


def finale_card(kicker: str, place: str, line: str, when: str, w: int = 820) -> str:
    """Next stop: CES 2027, on the same paper card. when = "date · booth"."""
    date, _, booth = when.partition(" · ")
    t = f'<div style="font:700 76px/1.15 {F_DISP};color:{INK};letter-spacing:0">CES 2027</div>'
    b = f'<div style="font:400 36px/1.75 {F_TXT};color:{TEXT};{TYPESET}">{E(line)}</div>'
    tag = (f'<div style="display:inline-block;margin-top:22px;padding:14px 20px;border-radius:12px;'
           f'background:rgba(255,90,0,.08);font:600 28px/1 {F_TXT};color:{INK};letter-spacing:1px">{E(booth)}</div>')
    return _paper(w, t + _meta(kicker.split(" · ")[-1], place, date) + RULE_P + b + tag)


def _lines(lines: list[str], css: str, gap: int = 0) -> str:
    return "".join(f'<div style="{css};margin-top:{gap if i else 0}px">{E(t)}</div>' for i, t in enumerate(lines))


def preface(title: str, paragraphs: list[list[str]], w: int = 1080) -> str:
    """The opening note on plain paper, after the reference pack: an orange title, a short rule, airy centred
    lines."""
    t = f'<div style="font:700 66px/1.3 {F_DISP};color:{ORANGE};letter-spacing:8px">{E(title)}</div>'
    rule = f'<div style="width:56px;height:4px;border-radius:2px;background:{ORANGE};opacity:.55;margin:40px auto 46px"></div>'
    body = f"font:400 37px/2.05 {F_TXT};color:{TEXT};letter-spacing:2px"
    ps = "".join(f'<div style="margin-top:{44 if i else 0}px">{_lines(p, body)}</div>' for i, p in enumerate(paragraphs))
    return f'<div style="position:absolute;left:0;top:30px;width:{w}px;text-align:center">{t}{rule}{ps}</div>'


def ending(kind: str, lines: list[str], sub: str = "", logo: str = "", w: int = 1080) -> str:
    """One group of the ending on the plain dusk sky, after the reference pack: a bold couplet, airy short lines,
    the slogan in orange and a small logo."""
    box = f'position:absolute;left:0;top:30px;width:{w}px;text-align:center'
    if kind in ("couplet", "close"):         # the opening and closing couplets
        inner = _lines(lines, f"font:700 54px/1.8 {F_DISP};color:{INK};letter-spacing:8px")
    elif kind == "sign":
        inner = (f'<div style="font:700 64px/1.2 {F_DISP};color:{ORANGE};letter-spacing:8px">{E(lines[0])}</div>'
                 f'<div style="font:600 22px/1 {F_TXT};color:{ORANGE};opacity:.8;margin-top:24px;letter-spacing:8px">'
                 f'{E(sub)}</div>'
                 f'<img src="{logo}" style="height:40px;display:block;margin:58px auto 0">')
    else:                               # statement
        inner = _lines(lines, f"font:400 37px/2.05 {F_TXT};color:{TEXT};letter-spacing:3px")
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
