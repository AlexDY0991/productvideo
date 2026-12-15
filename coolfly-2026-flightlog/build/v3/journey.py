"""Build the v3 article: one continuous world, one aircraft flying down the river from stop to stop.

Structure (one SVG, WeChat-safe SMIL only: translate / opacity, click triggers, restart="never"):

  background slices, ambient loops (snow, leaves), then chain(1):

  chain(k) = GATE_k  [static -20000; set 0 at click+T_k]      content: chain(k+1) (drawn last, on top)
               CG_k  [static +20000; set 0 at click+T_k]      cancels GATE_k for segment k itself
                 E_1 > CE_1 > E_2 > CE_2 ...                  arrival events; E slides in, CE cancels it
                   FLY_k  [path translate from click]          shadow + hovering hero
                     CFLY_k [negated path]                     keeps the tip in place
                       TIP_k [opacity 1 -> 0 at click]          tip pill + copy of the previous stop's card
                         rect_k [translate 20000 at click]

Clicks only reach ancestors, so segment k+1 (inside GATE_k, beside CG_k) never hears tap k, and its rect is
off-canvas until GATE_k opens at the moment the aircraft arrives. Events never animate opacity on a layer that
has children: they come in with a translate that their counter layer cancels for everything inside.

python3 build/v3/journey.py   -> dist/flightlog_v3.preview.html (+ .standalone.html with data URIs)
LOOK=2d python3 build/v3/journey.py   -> dist/flightlog_v3_2d.* (same journey on the hand-painted world)
MUSIC=1 python3 build/v3/journey.py   -> dist/flightlog_v3_music.* (music button above the cover, needs
                                         content/wechat_audio.html from tools/export_audio.js)
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "build" / "v3"))
import layout as L  # noqa: E402
from svgkit import (EASE, EASE_OUT, article, click_rect, fmt, image, leaf, loop_opacity,  # noqa: E402
                    loop_rotate, loop_translate, paragraph, screen)

LOOK = os.environ.get("LOOK", "clay")              # clay | 2d (see assets.py)
SUFFIX = "" if LOOK == "clay" else f"_{LOOK}"
A = ROOT / "assets" / f"v3{SUFFIX}"
MAN = json.loads((A / "manifest.json").read_text())
COPY = json.loads((ROOT / "content" / "copy.json").read_text())
SPEED = 470.0          # px/s along the river
RAMP = 240.0           # px of acceleration / braking at both ends of each hop
STEP = 30.0            # px between path keyframes
OFF = 20000
ORANGE = "#FF5A00"

URL = {}
TIMELINE: list = []
# The WeChat audio block as the editor stores it (tools/export_audio.js). Audio cannot start from inside the SVG
# (tested: a player laid in a foreignObject neither played nor let later taps through), so when present it goes
# above the cover, transparent, over a clay 「轻触 · 打开配乐」 button: the reader's tap lands on the real player.
# MUSIC=1 builds that version (dist/flightlog_v3_music.*); the default build has no audio.
AUDIO_FILE = ROOT / "content" / "wechat_audio.html"
AUDIO_GHOST = float(os.environ.get("AUDIO_GHOST", "0"))     # >0: show the player faintly, to check its position
AUDIO = AUDIO_FILE.read_text().strip() if os.environ.get("MUSIC") == "1" and AUDIO_FILE.exists() else ""
TAG = SUFFIX + ("_music" if AUDIO else "") + ("_ghost" if AUDIO and AUDIO_GHOST else "")   # output name
RESOLVE: list = [str]                                       # file name -> src, set by build()


def url(key: str) -> str:
    return RESOLVE[0](URL[key])


def size(key: str) -> tuple[int, int]:
    m = MAN[key]
    return m["w"], m["h"]


def img(key: str, x: float, y: float) -> str:
    w, h = size(key)
    return image(url(key), x, y, w, h)


def img_c(key: str, cx: float, cy: float) -> str:
    w, h = size(key)
    return image(url(key), cx - w / 2, cy - h / 2, w, h)


# ---------------------------------------------------------------- SMIL pieces

def at(t: float) -> str:
    return "click" if t <= 0 else f"click+{fmt(t)}s"


def a_set(x: float, y: float, t: float) -> str:
    return (f'<animateTransform attributeName="transform" type="translate" values="{fmt(x)} {fmt(y)};{fmt(x)} {fmt(y)}" '
            f'begin="{at(t)}" dur="0.001s" fill="freeze" restart="never"/>')


def a_slide(frm: tuple[float, float], t: float, dur: float, spline: str = EASE_OUT, sign: int = 1) -> str:
    fx, fy = frm[0] * sign, frm[1] * sign
    return (f'<animateTransform attributeName="transform" type="translate" values="{fmt(fx)} {fmt(fy)};0 0" '
            f'calcMode="spline" keyTimes="0;1" keySplines="{spline}" begin="{at(t)}" dur="{fmt(dur)}s" '
            f'fill="freeze" restart="never"/>')


def a_path(vals: list[tuple[float, float]], kt: list[float], dur: float, sign: int = 1) -> str:
    v = ";".join(f"{fmt(x * sign)} {fmt(y * sign)}" for x, y in vals)
    k = ";".join(f"{t:.4f}".rstrip("0").rstrip(".") if t not in (0, 1) else str(int(t)) for t in kt)
    return (f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
            f'begin="click" dur="{fmt(dur)}s" fill="freeze" restart="never"/>')


def a_keys(keys: list[tuple[float, float]], kt: list[float], splines: list[str], t: float, dur: float,
           sign: int = 1) -> str:
    """Translate through several offsets (a drop with a bounce); the last one is 0 0."""
    v = ";".join(f"{fmt(x * sign)} {fmt(y * sign)}" for x, y in keys)
    return (f'<animateTransform attributeName="transform" type="translate" values="{v}" calcMode="spline" '
            f'keyTimes="{";".join(fmt(k) for k in kt)}" keySplines="{";".join(splines)}" begin="{at(t)}" '
            f'dur="{fmt(dur)}s" fill="freeze" restart="never"/>')


def a_fade_in(t: float, dur: float) -> str:
    return (f'<animate attributeName="opacity" values="0;1" begin="{at(t)}" dur="{fmt(dur)}s" fill="freeze" '
            f'restart="never"/>')


def a_fade_out(t: float, dur: float) -> str:
    return (f'<animate attributeName="opacity" values="1;0" begin="{at(t)}" dur="{fmt(dur)}s" fill="freeze" '
            f'restart="never"/>')


def g(*parts: str, tr: tuple[float, float] | None = None) -> str:
    t = f' transform="translate({fmt(tr[0])} {fmt(tr[1])})"' if tr else ""
    return f"<g{t}>{''.join(parts)}</g>"


# ---------------------------------------------------------------- path timing

def catmull(pts: list[tuple[float, float]], step: float) -> list[tuple[float, float]]:
    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    if len(pts) < 2:
        return pts
    ext = [pts[0]] + pts + [pts[-1]]
    dense = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n = max(2, int(math.dist(p1, p2) / 6))
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            dense.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                      + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    dense.append(pts[-1])
    # resample by arc length
    out, acc, last = [dense[0]], 0.0, dense[0]
    for p in dense[1:]:
        acc += math.dist(last, p)
        last = p
        if acc >= step:
            out.append(p)
            acc = 0.0
    if out[-1] != pts[-1]:
        out.append(pts[-1])
    return out


def hop_times(pts: list[tuple[float, float]], speed: float = SPEED) -> list[float]:
    """Time at each sample of one hop: accelerate over RAMP px, cruise, brake over RAMP px."""
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.dist(a, b))
    total = s[-1]
    a = min(RAMP, total / 2.5)
    t_ramp = 2 * a / speed
    t_cruise = (total - 2 * a) / speed

    def t_of(x: float) -> float:
        if x <= a:
            return math.sqrt(4 * a * x) / speed
        if x <= total - a:
            return t_ramp + (x - a) / speed
        r = total - x
        return 2 * t_ramp + t_cruise - math.sqrt(4 * a * max(r, 0)) / speed

    return [t_of(x) for x in s]


def flight(seg: dict) -> tuple[list[tuple[float, float]], list[float], float]:
    """Dense offsets (relative to the first point), keyTimes and duration for one segment."""
    pts, pauses = seg["pts"], seg.get("pauses", {})
    cuts = [0] + sorted(pauses) + [len(pts) - 1]
    vals, times, t0 = [], [], 0.0
    for i, (c0, c1) in enumerate(zip(cuts, cuts[1:])):
        hop = catmull(pts[c0:c1 + 1], STEP)
        ts = hop_times(hop, seg.get("speed", SPEED))
        for j, (p, t) in enumerate(zip(hop, ts)):
            if vals and j == 0:
                continue
            vals.append(p)
            times.append(t0 + t)
        t0 += ts[-1]
        if c1 in pauses:
            vals.append(vals[-1])
            t0 += pauses[c1]
            times.append(t0)
    x0, y0 = pts[0]
    dur = times[-1]
    return [(x - x0, y - y0) for x, y in vals], [t / dur for t in times], dur


# ---------------------------------------------------------------- content pieces

def hero(p: tuple[float, float]) -> str:
    """Shadow on the ground + hovering Dream ST, centred on p."""
    x, y = p
    bob = loop_translate([(0, 0), (0, -8), (0, 0)], 2.6)
    return img_c("sp_hero_shadow", x + 10, y + L.ALT) + leaf(img_c("sp_hero", x, y), bob)


def actor(key: str, shadow: str, p: tuple[float, float], alt: float, drift: list[tuple[float, float]],
          drift_dur: float) -> str:
    x, y = p
    bob = loop_translate([(0, 0), (0, -6), (0, 0)], 2.2, begin=-0.7)
    body = img_c(shadow, x + 6, y + alt) + leaf(img_c(key, x, y), bob)
    return leaf(body, loop_translate(drift, drift_dur)) if drift else body


def sparkles(points: list[tuple[float, float]], seed: int, size: float = 18) -> str:
    rnd = random.Random(seed)
    out = []
    for x, y in points:
        s = size * rnd.uniform(0.7, 1.2)
        star = (f'<path d="M0 {-s} L{s * .22} {-s * .22} L{s} 0 L{s * .22} {s * .22} L0 {s} L{-s * .22} {s * .22} '
                f'L{-s} 0 L{-s * .22} {-s * .22} Z" fill="#fff"/><circle r="{s * .18:.1f}" fill="{ORANGE}"/>')
        dur = rnd.uniform(1.6, 2.6)
        b = -rnd.uniform(0, dur)
        inner = (f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;0.55;0.62;0.8;1" '
                 f'dur="{dur:.2f}s" begin="{b:.2f}s" repeatCount="indefinite"/>{star}</g>')
        out.append(g(inner, tr=(x, y)))
    return "".join(out)


def burst(cx: float, cy: float, r: float, color: str, dur: float, begin: float) -> str:
    rays = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        c, s = math.cos(a), math.sin(a) * 0.62          # squashed: seen from above at an angle
        rays.append(f'<line x1="{c * r * .38:.1f}" y1="{s * r * .38:.1f}" x2="{c * r:.1f}" y2="{s * r:.1f}" '
                    f'stroke="{color}" stroke-width="4" stroke-linecap="round"/>'
                    f'<circle cx="{c * r * 1.08:.1f}" cy="{s * r * 1.08:.1f}" r="3.4" fill="{color}"/>')
    scale = (f'<animateTransform attributeName="transform" type="scale" values="0.15;1;1.12" keyTimes="0;0.35;1" '
             f'calcMode="spline" keySplines="{EASE_OUT};0 0 1 1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>')
    fade = (f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.06;0.5;1" dur="{dur}s" '
            f'begin="{begin}s" repeatCount="indefinite"/>')
    return g(f'<g opacity="0">{scale}{fade}{"".join(rays)}</g>', tr=(cx, cy))


def fireworks(spots: list[tuple[float, float, float]], seed: int) -> str:
    rnd = random.Random(seed)
    cols = ["#FFD27A", ORANGE, "#FFFFFF", "#FFB36B"]
    return "".join(burst(x, y, r, cols[i % len(cols)], round(rnd.uniform(2.4, 3.2), 2), round(-rnd.uniform(0, 3), 2))
                   for i, (x, y, r) in enumerate(spots))


def rings(cx: float, cy: float, rx: float, ry: float) -> str:
    out = []
    for b in (0, -1.1):
        sc = (f'<animateTransform attributeName="transform" type="scale" values="0.55;1.45" dur="2.2s" begin="{b}s" '
              f'repeatCount="indefinite"/>')
        op = f'<animate attributeName="opacity" values="0.95;0" dur="2.2s" begin="{b}s" repeatCount="indefinite"/>'
        out.append(g(f'<g>{sc}{op}<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{ORANGE}" stroke-width="4"/></g>',
                     tr=(cx, cy)))
    return "".join(out)


def pulse_ring(cx: float, cy: float, r: float) -> str:
    """Two rings swelling out of the tap button's orange push button."""
    out = []
    for b in (0, -0.8):
        sc = (f'<animateTransform attributeName="transform" type="scale" values="1;1.9" dur="1.6s" begin="{b}s" '
              f'repeatCount="indefinite"/>')
        op = f'<animate attributeName="opacity" values="0.9;0" dur="1.6s" begin="{b}s" repeatCount="indefinite"/>'
        out.append(g(f'<g>{sc}{op}<circle r="{r}" fill="none" stroke="{ORANGE}" stroke-width="4"/></g>', tr=(cx, cy)))
    return "".join(out)


def pin(i: int) -> str:
    """Stop pin i (layout.TAGS order), placed by its tip."""
    m = MAN[f"pin_{i:02d}"]
    _, _, x, y = L.TAGS[i]
    return image(url(f"pin_{i:02d}"), x - m["ax"], y - m["ay"], m["w"], m["h"])


def pin_box(i: int) -> tuple[float, float, float, float]:
    m = MAN[f"pin_{i:02d}"]
    _, _, x, y = L.TAGS[i]
    return x - m["ax"], y - m["ay"], m["w"], m["h"]


DROP = dict(keys=[(0, -150), (0, 9), (0, -3), (0, 0)], kt=[0, 0.58, 0.8, 1],
            splines=["0.55 0 1 0.45", "0 0 0.58 1", "0.42 0 0.58 1"])


def snow(x0: float, y0: float, x1: float, y1: float, n: int, seed: int) -> str:
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.uniform(2.2, 4.2)
        dur = rnd.uniform(6, 10)
        b = -rnd.uniform(0, dur)
        dx = rnd.uniform(-30, 30)
        mv = loop_translate([(0, -30), (dx, 230)], dur, begin=b, spline=None)
        op = loop_opacity([0, 0.95, 0.95, 0], dur, begin=b, spline=None)
        out.append(f'<g>{mv}{op}<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff"/></g>')
    return "".join(out)


def leaves(x0: float, y0: float, x1: float, y1: float, n: int, seed: int) -> str:
    rnd = random.Random(seed)
    cols = ["#E8742A", "#C9452B", "#F0A23B", "#B8352A"]
    out = []
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        s = rnd.uniform(7, 11)
        dur = rnd.uniform(7, 11)
        b = -rnd.uniform(0, dur)
        shape = (f'<path d="M0 {-s} C{s * .9} {-s * .6} {s * .9} {s * .5} 0 {s} C{-s * .9} {s * .5} {-s * .9} {-s * .6} 0 {-s} Z" '
                 f'fill="{cols[i % 4]}"/>')
        spin = loop_rotate([0, 160, 320], 0, 0, rnd.uniform(3, 5), begin=b, spline=None)
        fall = loop_translate([(x, y), (x + rnd.uniform(-60, 60), y + 140), (x + rnd.uniform(-40, 80), y + 280)],
                              dur, begin=b)
        op = loop_opacity([0, 1, 1, 0], dur, begin=b, spline=None)
        out.append(f'<g>{fall}{op}<g>{spin}{shape}</g></g>')
    return "".join(out)


# ---------------------------------------------------------------- stops and events

STOP_AT = {seg["to"]: seg["pts"][-1] for seg in L.SEGMENTS}
STOP_AT["S00"] = L.START


def card(stop: str) -> str:
    x, y = L.CARDS[stop]
    return img(f"card_{stop}", x, y)


def card_box(stop: str) -> tuple[float, float, float, float]:
    x, y = L.CARDS[stop]
    w, h = size(f"card_{stop}")
    return x, y, w, h


def card_from(stop: str) -> tuple[float, float]:
    x, _, w, _ = card_box(stop)
    return (1100, 0) if x + w / 2 > 540 else (-1100, 0)


def events(k: int, arrive: float) -> list[dict]:
    """Arrival events of segment k (1-based). t is seconds after the tap."""
    stop = L.SEGMENTS[k - 1]["to"]
    ev: list[dict] = []
    if stop == "FIN":
        return finale_events(arrive)
    ev.append(dict(t=arrive - 0.05, dur=0.8, body=pin(k - 1), **DROP))           # the stop's pin drops in
    if stop != "S11":
        ev.append(dict(t=arrive - 0.15, dur=0.75, frm=card_from(stop), body=card(stop), hide=True))
    if k == 1:
        ev.insert(0, dict(t=1.6, dur=0.9, frm=(700, 0), body=card("S01")))
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0),
                       body=sparkles([(350, 2970), (500, 2950), (300, 3060), (545, 3050), (430, 2920), (470, 3110),
                                      (260, 3000), (600, 2990)], 1)))
    elif stop == "L02":
        ev.append(dict(t=arrive + 0.1, dur=3.0, frm=(560, -60), spline=EASE_OUT,
                       body=actor("sp_urban_pilot", "sp_urban_shadow", (690, 5850), 58,
                                  [(0, 0), (-70, 12), (-30, 34), (40, 14), (0, 0)], 9)))
        ev.append(dict(t=arrive + 0.4, dur=0.001, frm=(0, 0),
                       body=fireworks([(640, 5310, 70), (840, 5250, 56), (520, 5200, 48), (930, 5380, 44),
                                       (760, 5150, 60)], 2)))
    elif stop == "L03":                           # 种子独角兽: fireworks over the winged unicorn
        ev.append(dict(t=arrive + 0.3, dur=0.001, frm=(0, 0),
                       body=fireworks([(800, 7300, 64), (690, 7380, 46), (935, 7390, 50), (870, 7210, 40),
                                       (720, 7230, 38)], 3)))
    elif stop == "L04":                           # 保险方案: rings round the Dream ST parked under the umbrella
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(700, 9900, 92, 32)))
    elif stop == "L05":
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(264, 10990, 96, 34)))
    elif stop == "L06":
        lawn = [("sp_urban_pilot_s", "sp_urban_shadow_s", (165, 13150), 50),
                ("sp_st_pilot_s", "sp_st_shadow_s", (300, 13095), 62),
                ("sp_pro_pilot_s", "sp_st_shadow_s", (405, 13200), 62)]
        for i, (key, sh, (x, y), alt) in enumerate(lawn):
            ev.append(dict(t=arrive + 0.2 + i * 0.45, dur=0.001, frm=(0, 0), body=img_c(sh, x + 6, y + alt)))
            ev.append(dict(t=arrive + 0.2 + i * 0.45, dur=2.0, frm=(0, alt - 6), spline=EASE_OUT,
                           body=leaf(img_c(key, x, y), loop_translate([(0, 0), (0, -6), (0, 0)], 2.4, begin=-i * 0.8))))
        m = MAN["screen_l04"]
        ev.append(dict(t=arrive + 1.6, dur=0.001, frm=(0, 0), body=img("screen_l04", m["x"], m["y"])))
    elif stop == "L07":
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(585, 14892, 84, 30)))
    elif stop == "L08":
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(283, 17364, 80, 28)))
    elif stop == "L09":
        ev.append(dict(t=arrive + 0.1, dur=3.0, frm=(-700, 40), spline=EASE_OUT,
                       body=actor("sp_urban_robot", "sp_urban_shadow", (520, 19670), 60,
                                  [(0, 0), (90, -30), (150, 20), (40, 60), (-80, 30), (0, 0)], 12)))
    elif stop == "L10":
        ev.append(dict(t=arrive + 0.1, dur=3.2, frm=(-700, -40), spline=EASE_OUT,
                       body=actor("sp_pro_pilot", "sp_pro_shadow", (520, 21070), 66,
                                  [(0, 0), (60, 30), (120, 0), (60, -30), (0, 0)], 10)))
    elif stop == "L12":
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(365, 25362, 70, 25)))
    elif stop == "S11":
        ev.append(dict(t=arrive - 0.2, dur=0.9, frm=card_from("S11"), body=card("S11")))
        ev.append(dict(t=arrive + 0.6, dur=0.001, frm=(0, 0),
                       body=fireworks([(800, 27090, 62), (700, 26880, 54), (900, 26940, 48), (960, 27170, 44),
                                       (600, 27000, 40)], 11)))
    return ev


def finale_events(arrive: float) -> list[dict]:
    """After the climb: the sign fades in on the clouds where the aircraft was, then a few sparkles."""
    m = MAN["finale_sign"]
    return [
        dict(t=arrive + 0.15, dur=1.8, frm=(0, 46), fade=1.6, spline=EASE_OUT,
             body=img("finale_sign", (1080 - m["w"]) / 2, L.FINALE_Y)),
        dict(t=arrive + 1.4, dur=0.001, frm=(0, 0),
             body=sparkles([(150, L.FINALE_Y + 120), (930, L.FINALE_Y + 90), (90, L.FINALE_Y + 420),
                            (990, L.FINALE_Y + 380), (220, L.FINALE_Y + 640), (860, L.FINALE_Y + 660),
                            (540, L.FINALE_Y - 40)], 13, size=16)),
    ]


def tip_key(k: int) -> str:
    return "tip_go" if k == 1 else "tip_up" if L.SEGMENTS[k - 1]["to"] == "FIN" else "tip_next"


def tip_box(k: int) -> tuple[float, float, float, float]:
    """The tap button under the aircraft waiting at the start of segment k."""
    prev = "S00" if k == 1 else L.SEGMENTS[k - 2]["to"]
    x, y = STOP_AT[prev]
    w, h = size(tip_key(k))
    return min(max(x - w / 2, 14), 1066 - w), y + L.ALT + 28, w, h


def tip_content(k: int) -> str:
    """Shown at stop k-1 until tap k: the tap button and (k > 1) a copy of that stop's card (S11's card stays)."""
    prev = "S00" if k == 1 else L.SEGMENTS[k - 2]["to"]
    key = tip_key(k)
    bx, by, w, h = tip_box(k)
    m = MAN[key]
    tip = img(key, bx, by) + pulse_ring(bx + m["ax"], by + m["ay"], 36)
    if L.SEGMENTS[k - 1]["to"] == "FIN":           # the climb: its shadow stays behind and fades with the tip
        x, y = STOP_AT[prev]
        tip = img_c("sp_hero_shadow", x + 10, y + L.ALT) + tip
    return (card(prev) if 1 < k and prev != "S11" else "") + tip


# WeChat's audio card (measured on their own page and scripts, build/v3/audio_probe.js): at most 400 css px wide,
# padding 24/16 px, its 24 px ▶ button at the right end of the bottom row, centred 28 px from the right edge and
# 36 px above the bottom edge. While it plays a progress bar appears below that row (the ▶ button ends up 48 px above
# the bottom); a bigger reader font grows the cover and the title above it.
CARD_W = 400
PLAY_X = CARD_W - 28
PLAY_UP = 42          # aim between 36 (stopped) and 48 (playing), counted from the card's bottom edge
BOX_H = 220           # the card sits at the bottom of a box this tall, so its growth goes upwards
PLAY_SCALE = 14       # the ▶ button blown up to 336 px: it alone fills the music button, with room for the shifts


def music_button() -> str:
    """The clay music button with WeChat's audio card over it, invisible.

    A tap on the card body opens WeChat's full-screen player; only its small ▶ button plays in place. So the card is
    laid out at its full width at the bottom of a box, shifted so its ▶ button sits in the middle of the music
    button, scaled up around that button until the ▶ alone fills the window, and clipped to the music button."""
    m = MAN["tip_music"]
    pct = m["w"] / 1080 * 100                   # same scale as the buttons inside the SVG
    band = round(m["h"] * 390 / 1080)           # css px on a 390 px wide column
    oy = BOX_H - PLAY_UP                        # the aim point inside the box
    fixed = "max-width:none!important;box-sizing:border-box;-webkit-text-size-adjust:100%;text-size-adjust:100%;"
    return (f'<section style="width:{pct:.2f}%;margin:0 auto 14px;">'
            f'<section style="padding:4px 0;font-size:0;line-height:0;">'
            f'<img src="{url("tip_music")}" style="display:block;width:100%;"/></section>'
            f'<section style="height:{band}px;margin-top:-{band + 4}px;margin-bottom:4px;overflow:hidden;'
            f'opacity:{AUDIO_GHOST:g};">'
            f'<section style="margin-left:50%;width:{CARD_W}px;{fixed}">'
            f'<section style="width:{CARD_W}px;height:{BOX_H}px;{fixed}display:flex;flex-direction:column;'
            f'justify-content:flex-end;margin-left:-{PLAY_X}px;margin-top:{band / 2 - oy:g}px;'
            f'transform:scale({PLAY_SCALE});transform-origin:{PLAY_X}px {oy}px;">'
            f'{AUDIO}</section></section></section></section>')


def rect_for(k: int) -> str:
    if k == 1:
        return click_rect(0, 0, 1080, 1250)
    prev = L.SEGMENTS[k - 2]["to"]
    x, y = STOP_AT[prev]
    cx, cy, cw, ch = card_box(prev)
    top = min(y - 360, cy - 40)
    bot = max(y + 330, cy + ch + 40)
    return click_rect(0, top, 1080, bot - top)


def overlaps(a, b) -> bool:
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def check_layout() -> list[str]:
    """Card vs. tap button vs. hovering hero at every stop, and every pin against cards and stops (boxes x, y, w, h)."""
    out = []
    hw, hh = size("sp_hero")
    stops = [seg["to"] for seg in L.SEGMENTS if seg["to"] != "FIN"]
    heroes = {}
    for k, seg in enumerate(L.SEGMENTS, 1):
        stop = seg["to"]
        if stop == "FIN":
            continue
        x, y = STOP_AT[stop]
        heroes[stop] = hero_box = (x - hw / 2, y - hh / 2, hw, hh + L.ALT)
        cb = card_box(stop)
        if overlaps(cb, hero_box):
            out.append(f"{stop}: card covers the aircraft")
        tip = tip_box(k + 1)
        if stop != "S11" and overlaps(cb, tip):
            out.append(f"{stop}: card covers the tap button")
        if cb[0] < 0 or cb[0] + cb[2] > 1080:
            out.append(f"{stop}: card leaves the page")
        if tip[0] < 0 or tip[0] + tip[2] > 1080:
            out.append(f"{stop}: tap button leaves the page")
    for i, stop in enumerate(stops):
        pb = pin_box(i)
        if pb[0] < 0 or pb[0] + pb[2] > 1080:
            out.append(f"pin {i + 1}: leaves the page")
        for other in stops:
            if overlaps(pb, card_box(other)):
                out.append(f"pin {i + 1}: under the {other} card")
            if overlaps(pb, heroes[other]):
                out.append(f"pin {i + 1}: under the aircraft at {other}")
        for k in range(1, len(L.SEGMENTS) + 1):
            if overlaps(pb, tip_box(k)):
                out.append(f"pin {i + 1}: under tap button {k}")
    return out


def climb(p0: tuple[float, float], dur: float, cfly: str) -> str:
    """The finale: the aircraft (a 3x sprite shown at 1/3) grows as it climbs towards the camera, then fades out.
    Scale and fade sit on an ancestor of the tap rect (clicks only reach ancestors); the tip inside is
    un-scaled by a static scale(3), exact until the scale starts at 0.5 s, by when the tip has faded."""
    x, y = p0
    s0, s1, t0 = 1 / 3, 0.95, 0.5
    sc = (f'<animateTransform attributeName="transform" type="scale" values="{s0:.4f};{s1}" calcMode="spline" '
          f'keyTimes="0;1" keySplines="0.5 0 0.85 0.55" begin="{at(t0)}" dur="{fmt(dur - t0)}s" fill="freeze" '
          f'restart="never"/>')
    fade = (f'<animate attributeName="opacity" values="1;0" begin="{at(dur - 0.85)}" dur="0.85s" fill="freeze" '
            f'restart="never"/>')
    w, h = size("sp_hero_hi")
    bob = loop_translate([(0, 0), (0, -24), (0, 0)], 2.6)
    plane = leaf(image(url("sp_hero_hi"), -w / 2, -h / 2, w, h), bob)
    return (f'<g transform="translate({fmt(x)} {fmt(y)})"><g transform="scale({s0:.4f})">{sc}{fade}'
            f'<g transform="scale(3) translate({fmt(-x)} {fmt(-y)})">{cfly}</g>{plane}</g></g>')


def chain(k: int, log: list) -> str:
    seg = L.SEGMENTS[k - 1]
    vals, kt, dur = flight(seg)
    p0 = seg["pts"][0]
    ev = events(k, dur)
    gate_t = max([dur + 0.2] + [e["t"] + e["dur"] + 0.05 for e in ev if e.get("hide")])
    log.append(dict(k=k, to=seg["to"], dur=round(dur, 2), gate=round(gate_t, 2), keys=len(vals)))
    TIMELINE.append(dict(k=k, to=seg["to"], p0=p0, vals=vals, kt=kt, dur=dur, gate=gate_t,
                         tap=(STOP_AT["S00"] if k == 1 else STOP_AT[L.SEGMENTS[k - 2]["to"]])))

    tip = f'<g>{a_fade_out(0, 0.45)}{tip_content(k)}{rect_for(k)}</g>'
    cfly = f"<g>{a_path(vals, kt, dur, sign=-1)}{tip}</g>"
    last = k == len(L.SEGMENTS)
    hide_fly = "" if last else a_set(-OFF, 0, gate_t)
    if seg["to"] == "FIN":
        inner = f"<g>{a_path(vals, kt, dur)}{climb(p0, dur, cfly)}</g>"
    else:
        inner = f"<g>{a_path(vals, kt, dur)}{hide_fly}{hero(p0)}{cfly}</g>"
    for e in reversed(ev):
        spl = e.get("spline", EASE_OUT)
        if "keys" in e:
            a_in = a_keys(e["keys"], e["kt"], e["splines"], e["t"], e["dur"])
            c_in = a_keys(e["keys"], e["kt"], e["splines"], e["t"], e["dur"], sign=-1)
        elif e["dur"] <= 0.01:
            a_in, c_in = a_set(0, 0, e["t"]), a_set(0, 0, e["t"])
        else:
            a_in, c_in = a_slide(e["frm"], e["t"], e["dur"], spl), a_slide(e["frm"], e["t"], e["dur"], spl, sign=-1)
        a_out = a_set(-OFF, 0, gate_t) if e.get("hide") else ""
        c_out = a_set(OFF, 0, gate_t) if e.get("hide") else ""
        # a fade on an event layer also fades everything inside it: only after the finale's aircraft is gone
        fade = a_fade_in(e["t"], e["fade"]) if e.get("fade") else ""
        counter = f'<g transform="translate({OFF} 0)">{c_in}{c_out}{inner}</g>'
        inner = f'<g transform="translate({-OFF} 0)">{a_in}{a_out}{fade}{e["body"]}{counter}</g>'
    if last:
        return inner
    cg = f'<g transform="translate({OFF} 0)">{a_set(0, 0, gate_t)}{inner}</g>'
    return f'<g transform="translate({-OFF} 0)">{a_set(0, 0, gate_t)}{cg}{chain(k + 1, log)}</g>'


def ambient() -> str:
    return (snow(0, 3900, 1080, 6250, 46, 5)
            + leaves(560, 20690, 1080, 21440, 16, 7) + leaves(0, 20740, 330, 22190, 10, 8))


def build(resolve) -> tuple[str, list]:
    URL.clear()
    TIMELINE.clear()
    RESOLVE[0] = resolve                     # resolved on use, so the WeChat build asks only for images it uses
    for k, m in MAN.items():
        if isinstance(m, dict) and "file" in m:
            URL[k] = m["file"]
    bg = "".join(image(resolve(b["file"]), 0, b["y"], 1080, b["h"]) for b in MAN["bg"])
    log: list = []
    body = bg + ambient() + chain(1, log)
    svg = screen(L.H_END, body)
    intro = COPY["article"]["intro"]
    html = article([
        *([] if AUDIO else [paragraph(COPY["article"]["sound_hint"], size=14, color="#8a8478", align="center",
                                      margin="0 16px 10px")]),
        paragraph(intro, size=15, color="#3e3e3e", margin="0 16px 18px"),
        *([music_button()] if AUDIO else []),
        svg,
        paragraph(COPY["article"]["comment_prompt"], size=15, color="#3e3e3e", margin="22px 16px 8px"),
    ])
    return html, log


def page(html: str, title: str) -> str:
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
            f'initial-scale=1"><title>{title}</title></head><body style="margin:0;background:#fff">'
            f'<div style="max-width:430px;margin:0 auto;padding:16px 0 40px">{html}</div></body></html>')


def main() -> None:
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    html, log = build(lambda f: f"../assets/v3{SUFFIX}/{f}")
    for w in check_layout():
        print("LAYOUT:", w)
    for row in log:
        print(row)
    (ROOT / "assets" / "work" / f"v3{SUFFIX}").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "work" / f"v3{SUFFIX}" / "timeline.json").write_text(json.dumps(dict(h=L.H_END, segs=TIMELINE)))
    print("svg html bytes:", len(html.encode()))
    (dist / f"flightlog_v3{TAG}.body.html").write_text(html)
    (dist / f"flightlog_v3{TAG}.preview.html").write_text(page(html, f"CoolFly 2026 飞行日志 · v3{TAG}"))
    import base64

    def data(f: str) -> str:
        p = A / f
        mime = "image/png" if p.suffix == ".png" else "image/jpeg"
        return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

    html2, _ = build(data)
    (dist / f"flightlog_v3{TAG}.standalone.html").write_text(page(html2, "CoolFly 2026 飞行日志"))
    print("standalone MB:", round(len(html2) / 1e6, 2))


if __name__ == "__main__":
    main()
