"""Design kit for the passport-style flight log (v2).

Everything here returns SVG/HTML strings; `render()` turns them into PNG layers with
Chromium (build/render_html.js), so SVG filters, fonts and fine line art are free to use.
Security-print motifs (guilloche, microtext, MRZ) are generated, not drawn by AI.
"""
from __future__ import annotations

import html
import json
import math
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
E = html.escape

# ---------------------------------------------------------------- palette (VI + page tints)
INK = "#1D1D1F"
ORANGE = "#FF5A00"
GREY = "#8A8478"
BODY = "#3A3A3C"
PAPER = "#F2EEE6"
PAGE = "#F6F2EA"          # passport page, a touch lighter than the desk
COVER = "#232326"

# one tint per leg for the security print (lines only; the paper stays cream)
TINTS = {
    "S00": ("#E2B79A", "#C9C2B4"), "S01": ("#D9C7B0", "#C9C2B4"),
    "L01": ("#E0B48E", "#D7C4A6"),   # desert sand
    "L02": ("#A9BCC8", "#C6CED3"),   # ice
    "L03": ("#AFC09A", "#CBD1B8"),   # prairie
    "L04": ("#F0A878", "#D9C2AE"),   # brand orange
    "L05": ("#B9AECB", "#D2CAD8"),   # lavender
    "L06": ("#C8B8A4", "#D6CDBF"),   # warm stone
    "L07": ("#D59A86", "#D9C1B5"),   # maple
    "L08": ("#94C3C4", "#C3D8D6"),   # lagoon
    "L09": ("#AEB4BC", "#CDD0D3"),   # graphite
    "S11": ("#E2B79A", "#C9C2B4"),
}

F_SANS = "'Noto Sans','Noto Sans CJK SC',sans-serif"
F_CJK = "'Noto Sans CJK SC','Noto Sans',sans-serif"
F_MONO = "'IBM Plex Mono','Noto Sans Mono',monospace"
F_OCR = "'OCR B','OCR-B',monospace"


# ---------------------------------------------------------------- guilloche

def _pts(points) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def rosette(cx, cy, r0, amp, waves, rings, step, color, width=1.0, opacity=1.0, phase_turn=0.5,
            samples=720) -> str:
    """Concentric wavy rings; each ring is phase-shifted so the waves weave into a rosette."""
    out = []
    for k in range(rings):
        r = r0 + k * step
        ph = k * phase_turn
        pts = []
        for i in range(samples + 1):
            t = 2 * math.pi * i / samples
            rr = r + amp * math.sin(waves * t + ph) + amp * 0.35 * math.sin((waves * 2 + 1) * t - ph)
            pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
        out.append(f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    return f'<g opacity="{opacity}">{"".join(out)}</g>'


def spiro(cx, cy, R, r, d, color, width=1.0, opacity=1.0, turns=None, samples=4000) -> str:
    """Hypotrochoid (spirograph) - the classic banknote flower."""
    g = math.gcd(int(R), int(r))
    turns = turns or int(r // g)
    pts = []
    for i in range(samples + 1):
        t = 2 * math.pi * turns * i / samples
        x = (R - r) * math.cos(t) + d * math.cos((R - r) / r * t)
        y = (R - r) * math.sin(t) - d * math.sin((R - r) / r * t)
        pts.append((cx + x, cy + y))
    return (f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'opacity="{opacity}"/>')


def wave_band(x0, x1, y, h, lines, waves, color, width=0.9, opacity=1.0, samples=400) -> str:
    """Woven horizontal band of phase-shifted sine lines."""
    out = []
    for k in range(lines):
        ph = k * math.pi * 2 / lines
        pts = []
        for i in range(samples + 1):
            x = x0 + (x1 - x0) * i / samples
            t = waves * 2 * math.pi * i / samples
            pts.append((x, y + h / 2 * math.sin(t + ph) * (0.75 + 0.25 * math.cos(t / 3 + ph))))
        out.append(f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    return f'<g opacity="{opacity}">{"".join(out)}</g>'


def line_field(w, h, color, gap=7, amp=10, period=180, width=0.6, opacity=0.55, tilt=0.0) -> str:
    """Fine background of wavy horizontal lines (security paper)."""
    out = []
    y = -amp
    k = 0
    while y < h + amp:
        pts = []
        for x in range(0, w + 12, 12):
            pts.append((x, y + amp * math.sin(2 * math.pi * x / period + k * 0.22) + tilt * x))
        out.append(f'<polyline points="{_pts(pts)}" fill="none" stroke="{color}" stroke-width="{width}"/>')
        y += gap
        k += 1
    return f'<g opacity="{opacity}">{"".join(out)}</g>'


def microtext(x, y, length, text="COOLFLY·FLIGHT·LOG·2026·BORN·TO·RISE·生而向上·", size=11,
              color=GREY, opacity=0.8, spacing=1.2) -> str:
    n = max(1, int(length / (size * 0.62 * len(text) / 1.1)) + 2)
    s = E(text * n)
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{length}px;overflow:hidden;white-space:nowrap;'
            f'font:500 {size}px/1 {F_SANS};letter-spacing:{spacing}px;color:{color};opacity:{opacity}">{s}</div>')


def mrz(lines: list[str], x, y, size=40, color=INK, opacity=0.86, spacing=5.2) -> str:
    rows = "".join(f"<div>{E(l)}</div>" for l in lines)
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;font:400 {size}px/1.45 {F_OCR};'
            f'letter-spacing:{spacing}px;color:{color};opacity:{opacity};white-space:pre">{rows}</div>')


def mrz_line(*parts: str, n=36) -> str:
    s = "<".join(p.upper().replace(" ", "<").replace("·", "<").replace("-", "") for p in parts)
    return (s + "<" * n)[:n]


def field(label_cn, label_en, value, x, y, w=300, vsize=34, mono=False) -> str:
    vf = F_MONO if mono else F_CJK
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px">'
            f'<div style="font:500 20px/1 {F_SANS};letter-spacing:2.5px;color:{GREY}">'
            f'{E(label_cn)} <span style="letter-spacing:3px">/ {E(label_en.upper())}</span></div>'
            f'<div style="font:500 {vsize}px/1.25 {vf};color:{INK};margin-top:12px;white-space:nowrap">{E(value)}</div></div>')


# ---------------------------------------------------------------- svg wrappers

INK_FILTER = """
<filter id="ink" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="{seed}" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 0 0 0 0" result="na"/>
  <feComponentTransfer in="na" result="holes"><feFuncA type="discrete" tableValues="0 0 0.6 1 1 1 1 1 1 1"/></feComponentTransfer>
  <feTurbulence type="fractalNoise" baseFrequency="0.011" numOctaves="2" seed="{seed2}" result="big"/>
  <feColorMatrix in="big" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.1 0 0 0 0.38" result="dens"/>
  <feComposite in="holes" in2="dens" operator="arithmetic" k1="1" k2="0" k3="0" k4="0" result="mask"/>
  <feComposite in="SourceGraphic" in2="mask" operator="in" result="inked"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="{seed3}" result="w"/>
  <feDisplacementMap in="inked" in2="w" scale="4.5" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="7"/>
  <feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 0.10"/></feComponentTransfer></filter>
"""


def svg(w, h, body, defs="", style="position:absolute;left:0;top:0") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'style="{style}"><defs>{defs}</defs>{body}</svg>')


def ink_defs(seed=3) -> str:
    return INK_FILTER.format(seed=seed, seed2=seed + 11, seed3=seed + 23)


# ---------------------------------------------------------------- render

def render(jobs: list[dict]) -> None:
    """jobs: [{html, width, height, out}] -> PNGs (transparent where nothing is painted)."""
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False)
        tmp = f.name
    subprocess.run(["node", str(ROOT / "build" / "render_html.js"), tmp], check=True, cwd=ROOT,
                   stdout=subprocess.DEVNULL)
    Path(tmp).unlink()


def quant(path: Path, quality: str = "70-92") -> None:
    """Lossy palette PNG (pngquant) - keeps noisy/grainy layers under WeChat's 1 MB per image."""
    subprocess.run(["pngquant", "--quality", quality, "--speed", "1", "--force", "--output", str(path), str(path)],
                   check=True)


def data_uri(path: Path) -> str:
    import base64
    mime = "image/png" if path.suffix == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
