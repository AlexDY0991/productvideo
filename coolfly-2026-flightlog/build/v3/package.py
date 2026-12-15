"""One self-contained package per round, like the 丽尚 pack: Alex needs nothing back from Claude to publish it.

python3 build/v3/package.py 6   -> dist/CoolFly飞行日志_v6/ and dist/CoolFly飞行日志_v6.zip

  操作步骤.txt            the steps, in Chinese
  图床图片/               every image the article uses; each has its own pixel size
  1_登记图片.txt          run in a new image-bed draft once every image is in it: finds each image by its size and
                          remembers its WeChat URL in this browser (localStorage, one key per version)
  2_插入正文.txt          run in the article draft with the cursor where the animation goes: puts those URLs into the
                          article and inserts it, then checks that every animation tag survived the editor
  预览_可直接打开.html     the article with its images inlined, for a desktop browser

The article is built with a placeholder __IMG:name__ for each image; script 2 swaps in the URLs script 1 found.
"""
from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "build" / "v3"))
import journey as J  # noqa: E402
from validate import validate_html  # noqa: E402

DIST = ROOT / "dist"
SOFT = ("too many loops running",)     # see wechat.py

REGISTER = r"""// CoolFly 2026 飞行日志 v{v} · 第 1 段：登记图片
// 在「飞行日志图床 v{v}」草稿的编辑页按 F12 → Console（控制台），粘贴本文件全部内容，回车。
(async () => {{
  const NEED = {need};
  const KEY = '{key}';
  const all = Object.values(NEED);
  const api = window.__MP_Editor_JSAPI__;
  let html = await new Promise((res) => {{
    if (!api) {{ res(null); return; }}
    api.invoke({{ apiName: 'mp_editor_get_content', sucCb: (r) => res((r && r.content) || ''), errCb: () => res(null) }});
  }});
  if (html === null) {{
    html = document.body.innerHTML;
    document.querySelectorAll('iframe').forEach((f) => {{ try {{ html += f.contentDocument.body.innerHTML; }} catch (e) {{}} }});
  }}
  const doc = new DOMParser().parseFromString(html, 'text/html');
  const imgs = [...doc.querySelectorAll('img')].map((im) => ({{
    u: (im.getAttribute('data-src') || im.getAttribute('src') || '').replace(/&amp;/g, '&').replace(/^http:/, 'https:'),
    w: parseInt(im.getAttribute('data-w') || '0', 10),
    r: parseFloat(im.getAttribute('data-ratio') || '0'),
  }})).filter((x) => /^https:\/\/[a-z0-9]+\.qpic\.cn\//.test(x.u));
  if (!imgs.length) {{ alert('这一页里没有找到已上传的图片。请先把「图床图片」里的图全部拖进正文，等上传完成再运行。'); return; }}
  const measure = (u) => new Promise((res) => {{
    const i = new Image(); i.onload = () => res([i.naturalWidth, i.naturalHeight]); i.onerror = () => res([0, 0]); i.src = u;
  }});
  const map = {{}}, dup = new Set(), sizes = [];
  for (const it of imgs) {{
    let w = it.w, h = it.r ? Math.round(it.w * it.r) : 0;
    if (!w || !h) [w, h] = await measure(it.u);
    sizes.push(w + 'x' + h);
    const name = NEED[w + 'x' + h];
    if (!name) continue;
    if (map[name] && map[name] !== it.u) dup.add(name);
    map[name] = it.u;
  }}
  if (dup.size) alert('注意：这些图在页面里有两张同样大小的不同图片：' + [...dup].join('、') +
    '\n如果是同一张图传了两次，可以忽略；如果这篇草稿里混有旧版本的图片，请新建一篇草稿，只放这次「图床图片」里的图，再运行一次。');
  const lack = all.filter((n) => !map[n]);
  localStorage.setItem(KEY, JSON.stringify(map));
  console.log('图片对照表', map, '页面里的尺寸', sizes);
  alert('找到 ' + imgs.length + ' 张图片，认出 ' + Object.keys(map).length + ' / ' + all.length + ' 张。' +
    (lack.length ? '\n还缺：' + lack.join('、') + '\n请把缺的图片拖进来，等上传完成后再运行一次。'
                 : '\n全部认出，已记住。请保存这篇草稿（以后不要删），然后去正文草稿运行第 2 段代码。'));
}})();
"""

INSERT = r"""// CoolFly 2026 飞行日志 v{v} · 第 2 段：插入正文
// 在正式文章的草稿里，先把光标点在要放动画的位置，再按 F12 → Console（控制台），粘贴本文件全部内容，回车。
// 要先在同一个浏览器里运行过第 1 段（1_登记图片.txt）。
(() => {{
  const T = {html};
  const expect = {expect};
  const KEY = '{key}';
  const map = JSON.parse(localStorage.getItem(KEY) || '{{}}');
  const lack = [];
  const html = T.replace(/__IMG:([A-Za-z0-9_\-]+)__/g, (m, n) => {{ if (!map[n]) {{ lack.push(n); return m; }} return map[n]; }});
  if (lack.length) {{
    alert('还缺 ' + [...new Set(lack)].length + ' 张图片的地址：' + [...new Set(lack)].join('、') +
      '\n请先在图床草稿里运行第 1 段代码（1_登记图片.txt），并且要在同一个浏览器里。');
    return;
  }}
  const api = window.__MP_Editor_JSAPI__;
  if (!api) {{ alert('没有找到公众号编辑器：请在公众号后台「写新图文」的编辑页里运行。'); return; }}
  const count = (s) => ({{
    svg: (s.match(/<svg/gi) || []).length,
    animate: (s.match(/<animate[\s>]/gi) || []).length,
    animateTransform: (s.match(/<animateTransform/gi) || []).length,
    foreignObject: (s.match(/<foreignObject/gi) || []).length,
  }});
  const fail = (step) => (e) => {{ console.error('❌ ' + step + ' 失败', e); alert('❌ ' + step + ' 失败，请截图控制台发给 Claude'); }};
  const check = (before) => setTimeout(() => api.invoke({{ apiName: 'mp_editor_get_content', sucCb: (after) => {{
    const a = count((after && after.content) || '');
    const ok = Object.keys(expect).every((k) => a[k] - before[k] >= expect[k]);
    console.log('插入的代码', expect, '插入前', before, '插入后', a);
    alert((ok ? '✅ 已插入，动画代码完整保留。' : '⚠️ 插入了，但部分动画代码被编辑器删掉了。请把控制台截图发给 Claude。') +
      '\n\n接下来：不要点正文里的动画区域，直接「保存为草稿」→「预览」→ 发送到手机。');
  }}, errCb: fail('检查插入结果') }}), 800);
  api.invoke({{ apiName: 'mp_editor_get_content', sucCb: (cur) => {{
    const before = count((cur && cur.content) || '');
    if (before.animate > 0 && !confirm('这篇草稿里好像已经有一段动画了。再插入会出现两段。确定继续吗？')) return;
    api.invoke({{ apiName: 'mp_editor_insert_html', apiParam: {{ html, isSelect: false }}, sucCb: () => check(before),
      errCb: (e) => {{
        console.error('insert_html', e);
        if (!confirm('在光标处插入失败。要改成「替换整篇正文」吗？\n（只在空白草稿里这样做；配乐可以之后再加在最前面。）')) return;
        api.invoke({{ apiName: 'mp_editor_set_content', apiParam: {{ content: html }}, sucCb: () => check(count('')),
          errCb: fail('写入正文') }});
      }} }});
  }}, errCb: fail('读取当前正文') }});
}})();
"""

STEPS = """CoolFly 2026 飞行日志 · v{v} · 放进公众号的步骤（用电脑上的 Chrome 或 Edge）

★ 每一版都要新建一篇图床草稿，重新登记一次图片（这一版 {n} 张）。
  旧版本的图和新图可能一样大小，放在同一篇草稿里会认错。

一、上传图片
1. 公众号后台 → 新建一篇图文草稿，标题写「飞行日志图床 v{v}」，这篇只用来放图，以后不要删。
2. 把「图床图片」文件夹里的 {n} 张图全部选中，一起拖进正文。等全部上传完（不再转圈）。
3. 在这个页面按 F12 → 点「Console / 控制台」，把「1_登记图片.txt」的全部内容粘贴进去，回车。
   （第一次粘贴时，Chrome 可能要求先输入 allow pasting 回车，再粘贴。）
4. 弹窗显示「认出 {n} / {n} 张」就成功了。点保存草稿。
   如果提示还缺几张：把缺的图再拖进来，等上传完，重新运行第 3 步。

二、插入正文
5. 打开正式文章的草稿。配乐可以先插在最前面，然后把光标点在要放动画的位置（比如配乐下面的空行）。
6. 同样按 F12 → Console，把「2_插入正文.txt」的全部内容粘贴进去，回车。
   要和第 3 步用同一个浏览器：第 1 段把图片地址记在这个浏览器里，第 2 段从这里读。
7. 弹窗显示「✅ 已插入」后，直接保存。不要在编辑器里点动画区域。
8. 点「预览」发到手机，像普通读者一样看：
   - 开头是一张海报：晨光云海上，Urban、Dream Pro、Dream ST 三款飞行器编队飞行，上面是标题；
     往下滑是「让飞行，回到个人。」那段序言。
   - 再往下到杭州总部，停机坪上方有「轻触起飞 · 开启 2026 航程」的按钮。
     点它，飞行器出发，按钮的位置换成「跟着它，慢慢往下滑」。
   - 往下滑跟着它：每到一站，卡片滑进来，停 3.5 秒后自动飞往下一站，一共 12 站。
   - 到 CES 2027 之后爬升进晚霞云海；往下滑穿出云层，是黄昏的天空和平静的水面，
     结尾文字一组一组浮上来，最后是落日前的「高度，由你定义。」和标志。从点击到结尾约 2 分 20 秒。
   - 卡片会一直留在页面上，可以停下来慢慢看；读者滑得慢，飞行器会先飞到前面。

注意
1. 群发前请用真手机（苹果、安卓各一台）完整看一遍，Wi-Fi 和 4G/5G 各看一次。
2. 图片文件不要改名、不要压缩、不要裁剪：第 1 段代码按图片尺寸自动对号入座。
3. 「预览_可直接打开.html」可以在电脑浏览器里先看效果（往下滑到起飞按钮，点一下开始）。
4. 弹窗出现 ⚠️ 或 ❌ 时，截图控制台发给 Claude。
"""


def main() -> None:
    v = sys.argv[1] if len(sys.argv) > 1 else "dev"
    key = f"coolfly_flightlog_imgmap_v{v}"
    used: set = set()
    html, _ = J.build(lambda f: used.add(f) or f"__IMG:{Path(f).stem}__")
    files = sorted(used)
    sizes: dict = {}
    for f in files:
        with Image.open(J.A / f) as im:
            sizes.setdefault(f"{im.width}x{im.height}", []).append(f)
    clash = {s: fs for s, fs in sizes.items() if len(fs) > 1}
    if clash:
        raise SystemExit(f"images share a size, script 1 could not tell them apart: {clash}")
    need = {s: Path(fs[0]).stem for s, fs in sizes.items()}

    # check the article as WeChat will get it (URLs about as long as real ones)
    fake = html.replace("__IMG:", "https://mmbiz.qpic.cn/sz_mmbiz_png/" + "x" * 96 + "/0?wx_fmt=png&from=appmsg#")
    problems, stats = validate_html(fake, image_dir=J.A)
    hard = [p for p in problems if not p.startswith(SOFT)]
    for p in problems:
        print("  ", "FAIL" if p in hard else "note", p)
    if hard:
        raise SystemExit(1)
    expect = {k: stats[k] for k in ("svg", "animate", "animateTransform", "foreignObject")}

    out = DIST / f"CoolFly飞行日志_v{v}"
    if out.exists():
        shutil.rmtree(out)
    (out / "图床图片").mkdir(parents=True)
    for f in files:
        shutil.copy2(J.A / f, out / "图床图片" / f)
    (out / "1_登记图片.txt").write_text(
        REGISTER.format(v=v, key=key, need=json.dumps(need, ensure_ascii=False)), encoding="utf-8")
    (out / "2_插入正文.txt").write_text(
        INSERT.format(v=v, key=key, html=json.dumps(html, ensure_ascii=False), expect=json.dumps(expect)),
        encoding="utf-8")
    (out / "操作步骤.txt").write_text(STEPS.format(v=v, n=len(files)), encoding="utf-8")
    shutil.copy2(DIST / f"flightlog_v3{J.TAG}.standalone.html", out / "预览_可直接打开.html")
    zp = DIST / f"CoolFly飞行日志_v{v}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(out.rglob("*")):
            if p.is_file():
                z.write(p, Path(out.name) / p.relative_to(out))
    print(f"{zp.relative_to(ROOT)}: {len(files)} images, {zp.stat().st_size / 1e6:.1f} MB; "
          f"article {len(fake.encode()) / 1024:.0f} KB with real-length URLs; expect {expect}")


if __name__ == "__main__":
    main()
