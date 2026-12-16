"""Build the v3 article: one continuous world, one aircraft flying down the river from stop to stop.

The page opens on dawn clouds above the world (the poster and the preface, static, at y < 0), then the cover: the
aircraft waiting on the helipad under the start button. One tap starts the whole journey: the aircraft flies a leg,
stays DWELL seconds at the stop while its card comes in, then flies on by itself, down to CES 2027 and up into the
sunset clouds, where the ending lines come in one group after another. Every animation is timed from
that one tap (begin="click+Ns"), and a click only reaches the ancestors of the element it lands on, so every timed
layer sits on one path from the root down to the cover's tap rect (WeChat-safe SMIL only: translate / opacity,
click triggers, restart="never"):

  ground events (fireworks, rings, other aircraft)    E > CE > E > CE ...   E slides in, CE cancels it for the rest
    FLY > CFLY                                        the aircraft: one path animation per leg, and the negation
      cards (they stay: a reader can stop and read while the aircraft flies on)
        ending lines
          FLY_FIN > climb (scale + fade)              the aircraft grows towards the camera and fades
            SH (the climb's shadow, fading)
              TIP: the cover's tap button and tap rect, fading at the tap

Nesting order is drawing order, so the aircraft passes under the cards. Layers never animate opacity while what is
inside them must stay visible: they come in with a translate that their counter layer cancels.

python3 build/v3/journey.py   -> dist/flightlog_v3.preview.html (+ .standalone.html with data URIs)
LOOK=2d python3 build/v3/journey.py   -> dist/flightlog_v3_2d.* (same journey on the hand-painted world)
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

DWELL = 3.5           # seconds at each stop before the aircraft flies on by itself

URL = {}
TIMELINE: list = []
TAG = SUFFIX                                                # output name suffix
RESOLVE: list = [str]                                       # file name -> src, set by build()


def url(key: str) -> str:
    return RESOLVE[0](URL[key])


def size(key: str) -> tuple[int, int]:
    m = MAN[key]
    return m["w"], m["h"]


def img(key: str, x: float, y: float) -> str:
    w, h = size(key)
    return image(url(key), x, y, w, h)


def img_top(key: str, y: float) -> str:
    """Centred across the page, top at y."""
    w, h = size(key)
    return image(url(key), (1080 - w) / 2, y, w, h)


def solid_box(key: str) -> tuple[int, int, int, int]:
    """The opaque part of an image (a capsule without its soft shadow): x, y, w, h inside the image."""
    if "box" not in MAN[key]:
        from PIL import Image
        import numpy as np
        a = np.asarray(Image.open(A / MAN[key]["file"]).convert("RGBA"))[..., 3]
        ys, xs = np.where(a > 250)
        MAN[key]["box"] = [int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)]
    return tuple(MAN[key]["box"])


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


def a_path(vals: list[tuple[float, float]], kt: list[float], t: float, dur: float, sign: int = 1) -> str:
    v = ";".join(f"{fmt(x * sign)} {fmt(y * sign)}" for x, y in vals)
    k = ";".join(f"{t:.4f}".rstrip("0").rstrip(".") if t not in (0, 1) else str(int(t)) for t in kt)
    return (f'<animateTransform attributeName="transform" type="translate" values="{v}" keyTimes="{k}" '
            f'begin="{at(t)}" dur="{fmt(dur)}s" fill="freeze" restart="never"/>')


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


def pulse_capsule(x: float, y: float, w: float, h: float, r: float, grow: float = 30) -> str:
    """Two orange outlines breathing out of the start button's capsule (x, y, w, h, corner radius r)."""
    sx, sy = 1 + 2 * grow / w, 1 + 2 * grow / h
    out = []
    for b in (0, -1.0):
        sc = (f'<animateTransform attributeName="transform" type="scale" values="1 1;{sx:.3f} {sy:.3f}" dur="2s" '
              f'begin="{b}s" repeatCount="indefinite"/>')
        op = f'<animate attributeName="opacity" values="0.85;0" dur="2s" begin="{b}s" repeatCount="indefinite"/>'
        out.append(g(f'<g>{sc}{op}<rect x="{fmt(-w / 2)}" y="{fmt(-h / 2)}" width="{fmt(w)}" height="{fmt(h)}" '
                     f'rx="{fmt(r)}" fill="none" stroke="{ORANGE}" stroke-width="3"/></g>', tr=(x + w / 2, y + h / 2)))
    return "".join(out)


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
    """Arrival events of segment k (1-based). t is seconds after the segment's departure. kind: ground (under the
    aircraft), card (over it) or finale."""
    stop = L.SEGMENTS[k - 1]["to"]
    ev: list[dict] = []
    if stop == "FIN":
        return finale_events(arrive)
    if stop != "S11":
        ev.append(dict(t=arrive - 0.15, dur=0.75, frm=card_from(stop), body=card(stop), kind="card"))
    if k == 1:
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
    elif stop == "L04":                           # 保险方案: rings round the three models under the umbrella
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(788, 9852, 150, 50)))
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
    elif stop == "L09":                           # two robots, each on an Urban, flying over the park's stage
        ev.append(dict(t=arrive + 0.1, dur=3.0, frm=(-700, 40), spline=EASE_OUT,
                       body=actor("sp_urban_robot", "sp_urban_shadow", (520, 19670), 60,
                                  [(0, 0), (90, -30), (150, 20), (40, 60), (-80, 30), (0, 0)], 12)))
        ev.append(dict(t=arrive + 0.7, dur=3.0, frm=(-700, 140), spline=EASE_OUT,
                       body=actor("sp_urban_robot2", "sp_urban_shadow", (300, 19820), 56,
                                  [(0, 0), (40, 25), (90, -10), (50, -35), (0, 0)], 10)))
    elif stop == "L10":
        ev.append(dict(t=arrive + 0.1, dur=3.2, frm=(-700, -40), spline=EASE_OUT,
                       body=actor("sp_pro_pilot", "sp_pro_shadow", (520, 21070), 66,
                                  [(0, 0), (60, 30), (120, 0), (60, -30), (0, 0)], 10)))
    elif stop == "L12":
        ev.append(dict(t=arrive, dur=0.001, frm=(0, 0), body=rings(365, 25362, 70, 25)))
    elif stop == "S11":
        ev.append(dict(t=arrive - 0.2, dur=0.9, frm=card_from("S11"), body=card("S11"), kind="card"))
        ev.append(dict(t=arrive + 0.6, dur=0.001, frm=(0, 0),
                       body=fireworks([(800, 27090, 62), (700, 26880, 54), (900, 26940, 48), (960, 27170, 44),
                                       (600, 27000, 40)], 11)))
    return ev


ENDING = [("end_couplet", 0), ("end_statement", 100), ("end_close", 100), ("end_sign", 120)]    # key, gap above


def ending_boxes() -> list[tuple[str, float, float, float, float]]:
    """The ending groups down the sunset clouds: key, x, y, w, h."""
    out, y = [], L.ENDING_Y
    for key, gap in ENDING:
        w, h = size(key)
        y += gap
        out.append((key, (1080 - w) / 2, y, w, h))
        y += h
    return out


def finale_events(arrive: float) -> list[dict]:
    """After the climb: the ending lines rise in one group after another on the calm stretch below, then a few
    sparkles."""
    ev = [dict(t=arrive + 1.0 + i * 1.3, dur=1.2, frm=(0, 40), fade=0.9, spline=EASE_OUT, kind="finale",
               body=img(key, x, y)) for i, (key, x, y, w, h) in enumerate(ending_boxes())]
    _, _, ys, _, hs = ending_boxes()[-1]
    y0 = L.ENDING_Y
    ev.append(dict(t=arrive + 1.0 + len(ENDING) * 1.3, dur=0.001, frm=(0, 0), kind="finale",
                   body=sparkles([(120, y0 + 60), (960, y0 + 40), (80, y0 + 520), (1000, y0 + 480),
                                  (150, ys + hs * 0.35), (930, ys + hs * 0.3), (540, ys + hs + 90)], 13, size=16)))
    return ev


def placed(key: str, cx: float, cy: float) -> tuple[float, float, float, float]:
    """Image key placed so that its capsule (solid_box) is centred on (cx, cy): the image's x, y, w, h."""
    bx, by, bw, bh = solid_box(key)
    w, h = size(key)
    return cx - bx - bw / 2, cy - by - bh / 2, w, h


def tip_box() -> tuple[float, float, float, float]:
    """The cover's start button, centred over the morning mist above the waiting aircraft."""
    _, by, _, bh = solid_box("tip_go")
    return placed("tip_go", 540, L.TIP_Y + by + bh / 2)


def hint_box() -> tuple[float, float, float, float]:
    """The scroll hint that takes the start button's place once the aircraft has left."""
    _, by, _, bh = solid_box("tip_go")
    return placed("hint_follow", 540, L.TIP_Y + by + bh / 2)


def tip() -> str:
    """Innermost layer: the start button with its breathing outline and the cover's tap rect, fading at the tap."""
    x, y, _, _ = tip_box()
    bx, by, bw, bh = solid_box("tip_go")
    return (f'<g>{a_fade_out(0, 0.45)}{pulse_capsule(x + bx, y + by, bw, bh, 56)}{img("tip_go", x, y)}'
            f'{click_rect(0, 0, 1080, 1250)}</g>')


def overlaps(a, b) -> bool:
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def check_layout() -> list[str]:
    """Card vs. the aircraft waiting at its stop, cards inside the page, the cover's button and hint (x, y, w, h)."""
    out = []
    hw, hh = size("sp_hero")
    for seg in L.SEGMENTS:
        stop = seg["to"]
        if stop == "FIN":
            continue
        x, y = STOP_AT[stop]
        cb = card_box(stop)
        if overlaps(cb, (x - hw / 2, y - hh / 2, hw, hh + L.ALT)):
            out.append(f"{stop}: card covers the aircraft")
        if cb[0] < 0 or cb[0] + cb[2] > 1080:
            out.append(f"{stop}: card leaves the page")
    x, y = L.START
    for name, box in (("start button", tip_box()), ("scroll hint", hint_box())):
        if box[0] < 0 or box[0] + box[2] > 1080:
            out.append(f"{name} leaves the page")
        if overlaps(box, (x - hw / 2, y - hh / 2, hw, hh + L.ALT)):
            out.append(f"{name} covers the waiting aircraft")
    pw, ph = size("poster_title")
    fw, fh = size("preface")
    if L.POSTER_Y + ph > L.PREFACE_Y or L.PREFACE_Y + fh > tip_box()[1] or L.POSTER_Y < L.TOP:
        out.append("opening: poster, preface and start button overlap or leave the page")
    _, ex, ey, ew, eh = ending_boxes()[-1]
    if ey + eh > L.H_END - 16:
        out.append("ending: the last group runs off the page")
    return out


def climb(p0: tuple[float, float], t0: float, dur: float, cfly: str) -> str:
    """The finale: the aircraft (a 3x sprite shown at 1/3) grows as it climbs towards the camera, then fades out.
    Scale and fade sit on an ancestor of the tap rect (clicks only reach ancestors); what is inside is un-scaled by a
    static scale(3), exact until the scale starts 0.5 s into the climb, by when the shadow has faded and the tap
    button has long gone."""
    x, y = p0
    s0, s1, ts = 1 / 3, 0.95, 0.5
    sc = (f'<animateTransform attributeName="transform" type="scale" values="{s0:.4f};{s1}" calcMode="spline" '
          f'keyTimes="0;1" keySplines="0.5 0 0.85 0.55" begin="{at(t0 + ts)}" dur="{fmt(dur - ts)}s" fill="freeze" '
          f'restart="never"/>')
    fade = (f'<animate attributeName="opacity" values="1;0" begin="{at(t0 + dur - 0.85)}" dur="0.85s" fill="freeze" '
            f'restart="never"/>')
    w, h = size("sp_hero_hi")
    bob = loop_translate([(0, 0), (0, -24), (0, 0)], 2.6)
    plane = leaf(image(url("sp_hero_hi"), -w / 2, -h / 2, w, h), bob)
    return (f'<g transform="translate({fmt(x)} {fmt(y)})"><g transform="scale({s0:.4f})">{sc}{fade}'
            f'<g transform="scale(3) translate({fmt(-x)} {fmt(-y)})">{cfly}</g>{plane}</g></g>')


def wrap(e: dict, inner: str) -> str:
    """Event layer e around `inner`: e's body comes in (a slide, a drop or a jump) at e["t"], optionally fades in,
    and leaves at e["hide"]; a counter layer undoes e's movement for `inner`. Before it comes in it waits off-canvas
    (static -OFF), unless e["static"] says otherwise."""
    spl = e.get("spline", EASE_OUT)
    if "path" in e:
        vals, kt = e["path"]
        a_in, c_in = a_path(vals, kt, e["t"], e["dur"]), a_path(vals, kt, e["t"], e["dur"], sign=-1)
    elif "keys" in e:
        a_in = a_keys(e["keys"], e["kt"], e["splines"], e["t"], e["dur"])
        c_in = a_keys(e["keys"], e["kt"], e["splines"], e["t"], e["dur"], sign=-1)
    elif e["dur"] <= 0.01:
        a_in, c_in = a_set(0, 0, e["t"]), a_set(0, 0, e["t"])
    else:
        a_in, c_in = a_slide(e["frm"], e["t"], e["dur"], spl), a_slide(e["frm"], e["t"], e["dur"], spl, sign=-1)
    hide = e.get("hide")
    a_out = a_set(-OFF, 0, hide) if hide is not None else ""
    c_out = a_set(OFF, 0, hide) if hide is not None else ""
    # a fade on a layer also fades everything inside it: only where that is invisible at the time
    fade = a_fade_in(e["t"], e["fade"]) if e.get("fade") else ""
    fade += a_fade_out(e["fade_out"][0], e["fade_out"][1]) if e.get("fade_out") else ""
    st = e.get("static", -OFF)
    tr = (lambda v: f' transform="translate({fmt(v)} 0)"') if st else (lambda v: "")
    return f'<g{tr(st)}>{a_in}{a_out}{fade}{e["body"]}<g{tr(-st)}>{c_in}{c_out}{inner}</g></g>'


def journey(log: list) -> str:
    """Every layer of the journey on one path down to the tap rect, in drawing order (see the module docstring)."""
    plan, t = [], 0.0
    for k, seg in enumerate(L.SEGMENTS, 1):
        vals, kt, dur = flight(seg)
        plan.append(dict(k=k, seg=seg, t0=t, vals=vals, kt=kt, dur=dur))
        t += dur + DWELL
    ground, cards, finale = [], [], []
    for i, p in enumerate(plan):
        seg, t0, dur = p["seg"], p["t0"], p["dur"]
        log.append(dict(k=p["k"], to=seg["to"], depart=round(t0, 2), arrive=round(t0 + dur, 2), keys=len(p["vals"])))
        TIMELINE.append(dict(k=p["k"], to=seg["to"], p0=seg["pts"][0], vals=p["vals"], kt=p["kt"], t0=t0, dur=dur))
        for e in events(p["k"], dur):
            e = dict(e, t=t0 + e["t"])
            {"card": cards, "finale": finale}.get(e.get("kind"), ground).append(e)
    cards.append(dict(t=0.5, dur=0.7, frm=(0, 26), fade=0.6, hide=plan[1]["t0"],
                      body=img("hint_follow", *hint_box()[:2])))
    fin = plan[-1]
    fx, fy = fin["seg"]["pts"][0]
    # the climb's shadow: takes over from the last hero's at departure and fades before the scale starts
    inner = wrap(dict(t=fin["t0"], dur=0.001, fade_out=(fin["t0"], 0.45),
                      body=img_c("sp_hero_shadow", fx + 10, fy + L.ALT)), tip())
    cfly = f'<g transform="translate({OFF} 0)">{a_path(fin["vals"], fin["kt"], fin["t0"], fin["dur"], sign=-1)}{inner}</g>'
    inner = (f'<g transform="translate({-OFF} 0)">{a_path(fin["vals"], fin["kt"], fin["t0"], fin["dur"])}'
             f'{climb((fx, fy), fin["t0"], fin["dur"], cfly)}</g>')
    by_time = lambda es: sorted(es, key=lambda e: e["t"])  # noqa: E731
    for e in reversed(by_time(cards) + by_time(finale)):
        inner = wrap(e, inner)
    inner = flyer(plan[:-1], fin["t0"], inner)
    for e in reversed(by_time(ground)):
        inner = wrap(e, inner)
    return inner


def flyer(plan: list[dict], t_off: float, inner: str) -> str:
    """One aircraft for every leg: one layer, one path animation per leg (each leg starts where the last one
    ended, so the frozen end of one is the start of the next), gone at t_off when the climb takes over."""
    x0, y0 = L.START
    fly, back = [], []
    for p in plan:
        px, py = p["seg"]["pts"][0]
        vals = [(x + px - x0, y + py - y0) for x, y in p["vals"]]
        fly.append(a_path(vals, p["kt"], p["t0"], p["dur"]))
        back.append(a_path(vals, p["kt"], p["t0"], p["dur"], sign=-1))
    return (f'<g>{"".join(fly)}{a_set(-OFF, 0, t_off)}{hero(L.START)}'
            f'<g>{"".join(back)}{a_set(OFF, 0, t_off)}{inner}</g></g>')


def poster_fleet() -> str:
    """The opening poster: Urban, Dream Pro and Dream ST flying in formation over the dawn clouds, each bobbing on its
    own beat above its shadow (loops from page load, outside the tap's path)."""
    out = []
    for i, f in enumerate(L.POSTER_FLEET):
        key = f"sp_{f['sprite']}"
        w, h = size(key)
        dw, dh = f["w"], h * f["w"] / w
        cx, cy = f["c"]
        sk = f"sp_{f['shadow']}"
        sw, shh = size(sk)
        k = dw * 0.9 / sw
        out.append(image(url(sk), cx + dw * 0.04 - sw * k / 2, cy + f["drop"] - shh * k / 2, sw * k, shh * k))
        bob = loop_translate([(0, 0), (0, -dw * 0.035), (0, 0)], 2.8 + i * 0.35, begin=-i * 0.9)
        out.append(leaf(image(url(key), cx - dw / 2, cy - dh / 2, dw, dh), bob))
    return "".join(out)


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
    opening = img_top("poster_title", L.POSTER_Y) + poster_fleet() + img_top("preface", L.PREFACE_Y)
    body = bg + opening + ambient() + journey(log)
    # world y runs from layout.TOP (< 0, the opening) to layout.H_END
    svg = screen(L.H_END - L.TOP, f'<g transform="translate(0 {-L.TOP})">{body}</g>')
    html = article([
        paragraph(COPY["article"]["sound_hint"], size=14, color="#8a8478", align="center", margin="0 16px 10px"),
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
    (ROOT / "assets" / "work" / f"v3{SUFFIX}" / "timeline.json").write_text(json.dumps(dict(h=L.H_END, top=L.TOP, tip=L.TIP_Y, ending=L.ENDING_Y, segs=TIMELINE)))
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
