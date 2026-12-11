"""WeChat package for the v3 article.

  python3 build/v3/wechat.py            -> dist/flightlog_v3_upload_images.zip (every image the article uses),
                                           dist/flightlog_v3_upload_new.zip (only images without a current
                                           WeChat URL: new, or changed since their URL was matched) and, once
                                           url_map_v3.json has them all, dist/flightlog_v3.wechat.html + .insert.js

url_map_v3.sha1.json records which version of each file its URL shows (written by build/match_urls.py).

Flow (same as Phase 0, notes/wechat_test_v3.md):
  1. Alex inserts every image of the zip into an "image bed" draft, runs tools/export_image_urls.js there and
     pastes the result into the chat.
  2. python3 build/match_urls.py pasted.txt assets/v3 --map url_map_v3.json
  3. python3 build/v3/wechat.py  -> insert.js, which Alex runs in a new blank draft (it sets the body through the
     editor's own API and reports whether every animation tag survived).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "build" / "v3"))
import journey as J  # noqa: E402
from validate import validate_html  # noqa: E402
from wechat_out import INSERT_TMPL  # noqa: E402

DIST = ROOT / "dist"
MAP = ROOT / "url_map_v3.json"
SHA = ROOT / "url_map_v3.sha1.json"
NAME = f"flightlog_v3{J.TAG}"
# the gated chain keeps every stop's loops alive (hidden ones too); measured fine in Chromium, judged on the phone
SOFT = ("too many loops running",)


def files() -> list[str]:
    """The images this build uses (the music button only with MUSIC=1)."""
    used: set = set()
    J.build(lambda f: used.add(f) or f)
    return sorted(used)


def main() -> None:
    fs = files()
    zp = DIST / f"{NAME}_upload_images.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
        for f in fs:
            z.write(J.A / f, f)
    big = [f for f in fs if (J.A / f).stat().st_size >= 1024 * 1024]
    print(f"{zp.relative_to(ROOT)}: {len(fs)} images, {zp.stat().st_size / 1e6:.1f} MB", "over 1 MB:", big or "none")

    url = json.loads(MAP.read_text()) if MAP.exists() else {}
    sha = json.loads(SHA.read_text()) if SHA.exists() else {}
    stale = [f for f in fs if f in url and sha.get(f) != hashlib.sha1((J.A / f).read_bytes()).hexdigest()]
    for f in stale:
        del url[f]
    missing = [f for f in fs if f not in url]
    if missing:
        zn = DIST / f"{NAME}_upload_new.zip"
        with zipfile.ZipFile(zn, "w", zipfile.ZIP_STORED) as z:
            for f in missing:
                z.write(J.A / f, f)
        print(f"{MAP.name}: {len(fs) - len(missing)}/{len(fs)} images have a current WeChat URL "
              f"({len(stale)} changed since); upload {zn.relative_to(ROOT)} ({len(missing)} images, "
              f"{zn.stat().st_size / 1e6:.1f} MB): {missing}")
        return
    html, _ = J.build(lambda f: url[f])
    # the editor's own audio block (class, src) is WeChat's component, not ours: check everything else
    problems, stats = validate_html(html.replace(J.AUDIO, "") if J.AUDIO else html, image_dir=J.A)
    hard = [p for p in problems if not p.startswith(SOFT)]
    for p in problems:
        print("  ", "FAIL" if p in hard else "note", p)
    if hard:
        raise SystemExit(1)
    (DIST / f"{NAME}.wechat.html").write_text(html, encoding="utf-8")
    expect = {k: stats[k] for k in ("svg", "animate", "animateTransform", "foreignObject")}
    if J.AUDIO:                  # the audio block over the music button must survive the editor too
        expect["audio"] = html.count("<mp-common-mpaudio")
        expect["aim"] = len(re.findall(r"scale\(\s*14\s*\)|justify-content:\s*flex-end|max-width:\s*none\s*!important"
                                       r"|transform-origin:\s*372px", html, re.I))
    js = INSERT_TMPL.format(name=NAME, html_json=json.dumps(html, ensure_ascii=False), expect_json=json.dumps(expect))
    (DIST / f"{NAME}.insert.js").write_text(js, encoding="utf-8")
    print(f"wrote dist/{NAME}.wechat.html ({len(html.encode()) / 1024:.0f} KB) and dist/{NAME}.insert.js", stats)


if __name__ == "__main__":
    main()
