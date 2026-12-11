"""Write preview / WeChat / console-insert outputs for one article build."""
from __future__ import annotations

import json
from pathlib import Path

from validate import validate_html

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
URL_MAP = ROOT / "url_map.json"

PREVIEW_TMPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 本地预览</title></head>
<body style="margin:0;background:#2b2b2b;font-family:-apple-system,'PingFang SC','Noto Sans SC',sans-serif;">
<div style="color:#ddd;text-align:center;padding:12px 0;font-size:13px;">本地预览（375px 手机宽度）· 点击效果只触发一次，刷新页面可重来 ·
<a href="javascript:location.reload()" style="color:#ff8a3d;">刷新</a></div>
<div style="width:375px;margin:0 auto 40px;background:#fff;border-radius:28px;overflow:hidden;box-shadow:0 10px 40px rgba(0,0,0,.5);">
<div style="padding:20px 16px 0;">
{body}
</div></div></body></html>
"""

INSERT_TMPL = r"""// CoolFly 飞行日志 · {name} · 粘贴到公众号「新建图文」编辑页的浏览器控制台里运行
// 会【替换】当前这篇草稿的全部正文，所以一定要在新建的空白草稿里运行，不要在图床草稿里运行。
(() => {{
  const html = {html_json};
  const expect = {expect_json};
  const api = window.__MP_Editor_JSAPI__;
  if (!api) {{ alert('没找到公众号编辑器接口：请在公众号后台「新建图文」的编辑页面里运行。'); return; }}
  const count = (s) => ({{
    svg: (s.match(/<svg/gi) || []).length,
    animate: (s.match(/<animate[\s>]/gi) || []).length,
    animateTransform: (s.match(/<animateTransform/gi) || []).length,
    foreignObject: (s.match(/<foreignObject/gi) || []).length,
    audio: (s.match(/<mp-common-mpaudio/gi) || []).length,
    // the styles that aim the hidden audio card's ▶ button at the music button
    aim: (s.match(/scale\(\s*14\s*\)|justify-content:\s*flex-end|max-width:\s*none\s*!important|transform-origin:\s*372px/gi) || []).length,
  }});
  const fail = (step) => (e) => {{ console.error('❌ ' + step + ' 失败', e); alert('❌ ' + step + ' 失败，请截图控制台发给 Claude'); }};
  api.invoke({{ apiName: 'mp_editor_get_isready', sucCb: (r) => {{
    if (!r || !r.isNew) {{ alert('当前不是新版编辑器（isNew=false），这个方法用不了，请告诉 Claude。'); return; }}
    api.invoke({{ apiName: 'mp_editor_get_content', sucCb: (cur) => {{
      const text = (cur && cur.content || '').replace(/<[^>]+>/g, '').replace(/&nbsp;|\s/g, '');
      const imgs = (cur && cur.content || '').match(/<img/gi) || [];
      if ((text.length > 0 || imgs.length > 0) && !confirm('这篇草稿里已经有内容（' + imgs.length + ' 张图），继续会全部替换掉。确定要继续吗？\n\n如果这是图床草稿，请点「取消」！')) return;
      api.invoke({{ apiName: 'mp_editor_set_content', apiParam: {{ content: html }}, sucCb: () => {{
        setTimeout(() => api.invoke({{ apiName: 'mp_editor_get_content', sucCb: (after) => {{
          const got = count(after.content || '');
          const ok = Object.keys(expect).every((k) => got[k] >= expect[k]);
          console.log('导入前', expect, '编辑器里现在', got);
          const msg = (ok ? '✅ 导入完成，动画代码完整保留。' : '⚠️ 导入了，但部分动画代码被编辑器删掉了。请把控制台截图发给 Claude。') +
            '\n\n接下来：不要点正文里的任何图片区域，直接「保存为草稿」→「预览」→ 发送到手机。';
          alert(msg);
        }}, errCb: fail('读取导入结果') }}), 800);
      }}, errCb: fail('写入正文') }});
    }}, errCb: fail('读取当前正文') }});
  }}, errCb: fail('检查编辑器') }});
}})();
"""


def load_url_map() -> dict[str, str]:
    if URL_MAP.exists():
        return json.loads(URL_MAP.read_text(encoding="utf-8"))
    return {}


def write_outputs(name: str, build, keys: list[str], local_dir: str, title: str = "CoolFly 飞行日志") -> None:
    DIST.mkdir(exist_ok=True)

    body_local = build(lambda k: f"../{local_dir}/{k}")
    (DIST / f"{name}.preview.html").write_text(PREVIEW_TMPL.format(title=title, body=body_local), encoding="utf-8")
    print(f"wrote dist/{name}.preview.html")

    # single-file preview (images inlined) that can be opened anywhere
    import base64
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif"}

    def data_uri(k: str) -> str:
        f = ROOT / local_dir / k
        return f"data:{mime[f.suffix.lower()]};base64," + base64.b64encode(f.read_bytes()).decode()

    standalone = PREVIEW_TMPL.format(title=title, body=build(data_uri))
    (DIST / f"{name}.preview.standalone.html").write_text(standalone, encoding="utf-8")
    print(f"wrote dist/{name}.preview.standalone.html ({len(standalone) / 1024:.0f} KB)")

    url_map = load_url_map()
    missing = [k for k in keys if k not in url_map]
    if missing:
        print(f"url_map.json is missing {len(missing)} of {len(keys)} images -> WeChat version not written yet:")
        for k in missing:
            print("   ", k)
        return

    body = build(lambda k: url_map[k])
    problems, stats = validate_html(body, image_dir=ROOT / local_dir)
    (DIST / f"{name}.article.wechat.html").write_text(body, encoding="utf-8")
    print(f"wrote dist/{name}.article.wechat.html  ({len(body.encode()) / 1024:.1f} KB)")
    expect = {k: stats[k] for k in ("svg", "animate", "animateTransform", "foreignObject")}
    js = INSERT_TMPL.format(name=name, html_json=json.dumps(body, ensure_ascii=False),
                            expect_json=json.dumps(expect))
    (DIST / f"{name}.insert.js").write_text(js, encoding="utf-8")
    print(f"wrote dist/{name}.insert.js")
    if problems:
        print("VALIDATION FAILED:")
        for p in problems:
            print("   ", p)
        raise SystemExit(1)
    print("validate: OK", stats)
