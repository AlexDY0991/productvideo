"""Match pasted mmbiz URLs to local image files and update url_map.json.

Input: the text the export script copied ("COOLFLY_URLS [...]"), saved to a file.
python3 build/match_urls.py pasted.txt assets/phase0 [assets/final ...] [--map url_map_v3.json]

Each URL is downloaded and compared with every local image (size first, then a
small grayscale thumbnail), so upload order does not matter.
"""
from __future__ import annotations

import io
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
URL_MAP = ROOT / "url_map.json"


def thumb(im: Image.Image) -> Image.Image:
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bg, im.convert("RGBA")).convert("L")
    return im.resize((48, 48), Image.BILINEAR)


def fetch(url: str) -> Image.Image:
    req = urllib.request.Request(url.replace("&amp;", "&"), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return Image.open(io.BytesIO(r.read()))


def main() -> None:
    global URL_MAP
    args = sys.argv[1:]
    if "--map" in args:
        i = args.index("--map")
        URL_MAP = ROOT / args[i + 1]
        del args[i:i + 2]
    sys.argv = [sys.argv[0]] + args
    raw = Path(sys.argv[1]).read_text(encoding="utf-8")
    m = re.search(r"\[.*\]", raw, re.S)
    items = json.loads(m.group(0))
    dirs = [Path(d) for d in sys.argv[2:]]
    local = {}
    for d in dirs:
        for p in sorted(d.iterdir()):
            if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif") and not p.name.startswith("_"):
                im = Image.open(p)
                local[p.name] = (im.size, thumb(im))

    url_map = json.loads(URL_MAP.read_text(encoding="utf-8")) if URL_MAP.exists() else {}
    used = set()
    for it in items:
        url = it["src"].replace("&amp;", "&")
        try:
            im = fetch(url)
        except Exception as e:  # noqa: BLE001
            print("download failed:", url[:90], e)
            continue
        ar = im.size[1] / im.size[0]
        t = thumb(im)
        best = None
        # exact pixel size first (compose.py makes every upload's size unique), then aspect ratio
        same = {n: v for n, v in local.items() if v[0] == im.size}
        for name, (size, lt) in (same or local).items():
            if abs(size[1] / size[0] - ar) > 0.01:
                continue
            diff = ImageStat.Stat(ImageChops.difference(t, lt)).mean[0]
            if best is None or diff < best[1]:
                best = (name, diff)
        if best and best[1] < 12:
            name = best[0]
            if name in used:
                print(f"duplicate upload of {name} (keeping the first)")
                continue
            used.add(name)
            url_map[name] = url
            print(f"{name:26s} <- {url[:70]}...  (diff {best[1]:.1f}, {im.size[0]}x{im.size[1]})")
        else:
            print(f"NO MATCH for {url[:90]} ({im.size}) best={best}")

    URL_MAP.write_text(json.dumps(url_map, ensure_ascii=False, indent=2), encoding="utf-8")
    # which version of each file the URL shows: build/v3/wechat.py re-asks only for files changed since
    sha_path = URL_MAP.with_suffix(".sha1.json")
    sha = json.loads(sha_path.read_text()) if sha_path.exists() else {}
    for d in dirs:
        for name in used:
            if (d / name).exists():
                sha[name] = hashlib.sha1((d / name).read_bytes()).hexdigest()
    sha_path.write_text(json.dumps(sha, indent=1, sort_keys=True), encoding="utf-8")
    missing = [n for n in local if n not in url_map]
    print(f"\nurl_map.json: {len(url_map)} entries; not uploaded yet: {missing or 'none'}")


if __name__ == "__main__":
    main()
