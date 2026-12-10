"""Small builder for WeChat-safe interactive SVG (SMIL only, no id/class/style tags).

Building blocks follow GUIDE.md section 7:
  - image layers:      g > foreignObject > svg(background-image)
  - loops:             time-triggered animations on leaf <g> only (R5)
  - click chains:      nested <g>, outer -> inner by start time, click rect innermost (R1-R6)
  - expand (egg):      button svg width animation reveals a long image (7.4)

Every image is referenced by a key; `resolve(key)` turns it into a URL, so the
same scene description renders a local preview and the mmbiz version.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable

Resolver = Callable[[str], str]

ROOT_SVG_STYLE = (
    "display:block;width:100%;max-width:none !important;pointer-events:none;"
    "-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;"
)
BUTTON_SVG_STYLE = (
    "display:block;max-width:none !important;pointer-events:none;"
    "-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;"
)
SECTION_STYLE ="margin:0 auto;font-size:0;line-height:0;pointer-events:none;overflow:hidden;"
EASE = "0.45 0 0.55 1"          # ease-in-out
EASE_OUT = "0.2 0.8 0.3 1"
EASE_IN = "0.55 0 1 0.45"


def fmt(v: float) -> str:
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


# ---------------------------------------------------------------- image layers

def image(url: str, x: float, y: float, w: float, h: float) -> str:
    return (
        f'<g><foreignObject x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" style="display:block;width:100%;'
        f"background-image:url({url});background-size:100% 100%;background-repeat:no-repeat;"
        f'pointer-events:none;"></svg></foreignObject></g>'
    )


def image_crop(url: str, full_w: float, full_h: float, x: float, y: float, w: float, h: float) -> str:
    """Show only the (x, y, w, h) part of a full-size image at its original position.

    Used as a 'patch' (R4) without uploading a separate cropped file.
    """
    size_x = full_w / w * 100
    size_y = full_h / h * 100
    pos_x = 0 if full_w == w else x / (full_w - w) * 100
    pos_y = 0 if full_h == h else y / (full_h - h) * 100
    return (
        f'<g><foreignObject x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" style="display:block;width:100%;'
        f"background-image:url({url});background-size:{fmt(size_x)}% {fmt(size_y)}%;"
        f'background-position:{fmt(pos_x)}% {fmt(pos_y)}%;background-repeat:no-repeat;pointer-events:none;"></svg>'
        f"</foreignObject></g>"
    )


def image_tag(url: str, x: float, y: float, w: float, h: float) -> str:
    """Plain SVG <image>. Not proven safe on WeChat: Phase 0 test only."""
    return (
        f'<image x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" preserveAspectRatio="none" '
        f'href="{url}" xlink:href="{url}"></image>'
    )


# ---------------------------------------------------------------- loops (leaf only)

def _spline_attrs(n_segments: int, spline: str | None) -> str:
    if not spline:
        return ""
    return f' calcMode="spline" keySplines="{";".join([spline] * n_segments)}"'


def loop_translate(points: Iterable[tuple[float, float]], dur: float, begin: float = 0,
                   key_times: list[float] | None = None, spline: str | None = EASE) -> str:
    pts = list(points)
    values = ";".join(f"{fmt(x)} {fmt(y)}" for x, y in pts)
    if key_times is None:
        key_times = [i / (len(pts) - 1) for i in range(len(pts))]
    kt = ";".join(fmt(k) for k in key_times)
    return (
        f'<animateTransform attributeName="transform" type="translate" values="{values}" keyTimes="{kt}"'
        f'{_spline_attrs(len(pts) - 1, spline)} dur="{fmt(dur)}s" begin="{fmt(begin)}s" repeatCount="indefinite"/>'
    )


def loop_opacity(values: list[float], dur: float, begin: float = 0, spline: str | None = EASE) -> str:
    v = ";".join(fmt(x) for x in values)
    kt = ";".join(fmt(i / (len(values) - 1)) for i in range(len(values)))
    return (
        f'<animate attributeName="opacity" values="{v}" keyTimes="{kt}"{_spline_attrs(len(values) - 1, spline)} '
        f'dur="{fmt(dur)}s" begin="{fmt(begin)}s" repeatCount="indefinite"/>'
    )


def loop_rotate(angles: list[float], cx: float, cy: float, dur: float, begin: float = 0,
                spline: str | None = EASE) -> str:
    v = ";".join(f"{fmt(a)} {fmt(cx)} {fmt(cy)}" for a in angles)
    kt = ";".join(fmt(i / (len(angles) - 1)) for i in range(len(angles)))
    return (
        f'<animateTransform attributeName="transform" type="rotate" values="{v}" keyTimes="{kt}"'
        f'{_spline_attrs(len(angles) - 1, spline)} dur="{fmt(dur)}s" begin="{fmt(begin)}s" repeatCount="indefinite"/>'
    )


def leaf(content: str, *loops: str) -> str:
    return f"<g>{''.join(loops)}{content}</g>"


def path_points_even(points: list[tuple[float, float]], back_and_forth: bool = True):
    """Key times proportional to distance so a moving dot keeps a constant speed."""
    pts = list(points)
    if back_and_forth:
        pts = pts + pts[-2::-1]
    dist = [0.0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        dist.append(dist[-1] + ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    total = dist[-1]
    return pts, [d / total for d in dist]


# ---------------------------------------------------------------- click chains

@dataclass
class ClickAnim:
    kind: str                      # "opacity" | "translate" | "scale"
    start: float                   # seconds after click
    dur: float
    frm: tuple[float, ...]         # opacity: (0,), translate: (dx, dy)
    to: tuple[float, ...]
    spline: str | None = None

    def render(self) -> str:
        begin = "click" if self.start == 0 else f"click+{fmt(self.start)}s"
        spline = (f' calcMode="spline" keyTimes="0;1" keySplines="{self.spline}"' if self.spline else "")
        if self.kind == "opacity":
            return (
                f'<animate attributeName="opacity" values="{fmt(self.frm[0])};{fmt(self.to[0])}"{spline} '
                f'begin="{begin}" dur="{fmt(self.dur)}s" fill="freeze" restart="never"/>'
            )
        vals = f"{fmt(self.frm[0])} {fmt(self.frm[1])};{fmt(self.to[0])} {fmt(self.to[1])}"
        return (
            f'<animateTransform attributeName="transform" type="{self.kind}" values="{vals}"{spline} '
            f'begin="{begin}" dur="{fmt(self.dur)}s" fill="freeze" restart="never"/>'
        )


def appear(start: float = 0, dur: float = 0.01) -> ClickAnim:
    return ClickAnim("opacity", start, dur, (0,), (1,))


def slide_in(dx: float, dy: float, start: float, dur: float, spline: str | None = EASE_OUT) -> ClickAnim:
    return ClickAnim("translate", start, dur, (dx, dy), (0, 0), spline)


def scale_in(s0: float, start: float, dur: float, spline: str | None = EASE_OUT, sy: float | None = None) -> ClickAnim:
    return ClickAnim("scale", start, dur, (s0, s0 if sy is None else sy), (1, 1), spline)


def pop_at(cx: float, cy: float, s0: float, start: float, dur: float, spline: str | None = EASE_OUT):
    """Scale s0 -> 1 around (cx, cy): returns (outer translate anim, inner scale anim) for two nested layers.
    The outer translate compensates the scale origin; same timing and spline keep the centre fixed."""
    return (ClickAnim("translate", start, dur, (cx * (1 - s0), cy * (1 - s0)), (0, 0), spline),
            ClickAnim("scale", start, dur, (s0, s0), (1, 1), spline))


@dataclass
class Layer:
    name: str
    content: list[str] = field(default_factory=list)
    anims: list[ClickAnim] = field(default_factory=list)
    rides: bool = False        # moves with its outer layer on purpose (skip R6)
    transient: bool = False    # may end in a non-neutral state (only innermost layers)

    @property
    def hidden_until_click(self) -> bool:
        return any(a.kind == "opacity" and a.frm[0] == 0 for a in self.anims)

    @property
    def visible_from(self) -> float:
        ops = [a.start for a in self.anims if a.kind == "opacity"]
        return min(ops) if ops else 0.0

    @property
    def moving_until(self) -> float:
        tr = [a.start + a.dur for a in self.anims if a.kind in ("translate", "scale")]
        return max(tr) if tr else 0.0


def click_rect(x: float, y: float, w: float, h: float) -> str:
    return (
        '<g><animateTransform attributeName="transform" type="translate" values="20000 0" '
        'begin="click" dur="0.001s" fill="freeze" restart="never"/>'
        f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="red" opacity="0" '
        'style="pointer-events:painted;"/></g>'
    )


def check_chain(layers: list[Layer]) -> list[str]:
    """R2 / R3 / R6 checks. Returns a list of problems (empty = ok)."""
    problems = []
    for i, l in enumerate(layers):
        if l.transient:
            if not all(x.transient for x in layers[i:]):
                problems.append(f"R3: transient layer '{l.name}' has non-transient layers inside")
            continue
        for a in l.anims:
            if a.kind == "opacity" and a.to[0] != 1:
                problems.append(f"R3: opacity must end at 1 ({a})")
            if a.kind == "translate" and tuple(a.to) != (0, 0):
                problems.append(f"R3: translate must end at 0 0 ({a})")
            if a.kind == "scale" and tuple(a.to) != (1, 1):
                problems.append(f"R3: scale must end at 1 1 ({a})")
    for i, outer in enumerate(layers):
        for inner in layers[i + 1:]:
            if inner.rides or inner.transient:
                continue
            if outer.moving_until > 0 and inner.visible_from < outer.moving_until - 1e-6:
                problems.append(
                    f"R6: '{inner.name}' becomes visible at {inner.visible_from}s while outer "
                    f"'{outer.name}' still moves until {outer.moving_until}s"
                )
    # a layer without its own opacity animation is visible whenever its outer layers are
    starts = [l.visible_from for l in layers
              if not l.transient and any(a.kind == "opacity" for a in l.anims)]
    if starts != sorted(starts):
        problems.append(f"R2: layers not ordered by appearance time {starts}")
    return problems


def chain(layers: list[Layer], rect: str) -> str:
    problems = check_chain(layers)
    if problems:
        raise ValueError("click chain broken:\n  " + "\n  ".join(problems))
    inner = rect
    for layer in reversed(layers):
        op = ' opacity="0"' if layer.hidden_until_click else ""
        anims = "".join(a.render() for a in layer.anims)
        inner = f"<g{op}>{anims}{''.join(layer.content)}{inner}</g>"
    return inner


# ---------------------------------------------------------------- screens

def screen(h: float, body: str, w: float = 1080, xlink: bool = False) -> str:
    ns = ' xmlns:xlink="http://www.w3.org/1999/xlink"' if xlink else ""
    return (
        f'<section style="{SECTION_STYLE}">'
        f'<svg xmlns="http://www.w3.org/2000/svg"{ns} viewBox="0 0 {fmt(w)} {fmt(h)}" style="{ROOT_SVG_STYLE}">'
        f"{body}</svg></section>"
    )


def expand(btn_url: str, btn_h: float, long_url: str, long_h: float, overlay: str = "",
           rect: tuple[float, float, float, float] | None = None, w: float = 1080,
           save_img: bool = True, unfold_s: float = 2.5) -> str:
    """Tap the button, the long image unfolds below (GUIDE 7.4).

    The button svg keeps its aspect ratio, so animating its width to P% makes it
    exactly as tall as the long image; overflow:hidden crops the extra width.
    """
    p = long_h / btn_h * 100
    # dur is huge so the final value holds; the unfold itself takes unfold_s seconds
    # (keyTime = unfold_s / dur). The 3% frame forces a relayout first.
    kt = f"{unfold_s / 10000000:.10f}".rstrip("0")
    rx, ry, rw, rh = rect or (0, 0, w, btn_h)
    save = (
        f'<section style="height:0;line-height:0;font-size:0;">'
        f'<img src="{long_url}" style="display:block;width:100%;opacity:0;pointer-events:painted;"/></section>'
        if save_img else ""
    )
    return (
        f'<section style="overflow:hidden;line-height:0;font-size:0;margin:0 auto;pointer-events:none;">'
        f'<section style="height:0;line-height:0;font-size:0;pointer-events:none;">{save}'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(long_h)}" style="display:block;width:100%;'
        f"background-image:url({long_url});background-size:100% 100%;background-repeat:no-repeat;"
        f'pointer-events:none;"></svg></section>'
        # transform:scale(1) puts the button above the opacity:0 save-image (both make
        # stacking contexts; the later one wins). No width in the inline style: it would
        # beat the animated width attribute.
        f'<section style="transform:scale(1);line-height:0;font-size:0;">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(btn_h)}" '
        f'style="{BUTTON_SVG_STYLE}">'
        f'<animate attributeName="width" values="100%;3%;{fmt(p)}%;{fmt(p)}%" keyTimes="0;1e-9;{kt};1" '
        f'calcMode="spline" keySplines="0 0 1 1;0.42 0 0.58 1;0 0 1 1" '
        f'begin="click" dur="10000000s" fill="freeze" restart="never"/>'
        f"<g>"
        f'<animate attributeName="opacity" values="1;0;0" keyTimes="0;0.0000001;1" begin="click" dur="100000s" '
        f'fill="freeze" restart="never"/>'
        f'<animateTransform attributeName="transform" type="translate" values="20000 0" begin="click+0.01s" '
        f'dur="0.001s" fill="freeze" restart="never"/>'
        f"{image(btn_url, 0, 0, w, btn_h)}{image(btn_url, 0, 1, w, btn_h)}{overlay}"
        f'<rect x="{fmt(rx)}" y="{fmt(ry)}" width="{fmt(rw)}" height="{fmt(rh)}" fill="red" opacity="0" '
        f'style="pointer-events:painted;"/>'
        f"</g></svg></section></section>"
    )


def paragraph(text: str, size: int = 15, color: str = "#3e3e3e", align: str = "left", bold: bool = False,
              margin: str = "0 0 12px") -> str:
    weight = "font-weight:bold;" if bold else ""
    return (
        f'<p style="margin:{margin};font-size:{size}px;line-height:1.75;color:{color};text-align:{align};{weight}">'
        f"{text}</p>"
    )


def article(parts: list[str]) -> str:
    return '<section style="margin:0;padding:0;">' + "".join(parts) + "</section>"
