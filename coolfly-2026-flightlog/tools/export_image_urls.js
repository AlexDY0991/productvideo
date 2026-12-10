// CoolFly 飞行日志 · 导出图床草稿里的图片地址
// 用法：在「图床草稿」的编辑页面打开浏览器控制台，粘贴本段运行。结果会自动复制到剪贴板，直接粘贴发给 Claude。
(() => {
  const finish = (html) => {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const list = [...doc.querySelectorAll('img')]
      .map((img) => ({
        src: img.getAttribute('data-src') || img.getAttribute('src') || '',
        w: img.getAttribute('data-w') || '',
        ratio: img.getAttribute('data-ratio') || '',
      }))
      .filter((x) => /^https:\/\/[a-z0-9]+\.qpic\.cn\//.test(x.src));
    const out = 'COOLFLY_URLS ' + JSON.stringify(list);
    try { copy(out); } catch (e) { /* copy() only exists in the DevTools console */ }
    console.log(out);
    alert('找到 ' + list.length + ' 张图片，地址已复制到剪贴板。\n直接在和 Claude 的对话里粘贴发送即可。');
  };
  const api = window.__MP_Editor_JSAPI__;
  if (api) {
    api.invoke({ apiName: 'mp_editor_get_content', sucCb: (r) => finish((r && r.content) || ''),
      errCb: (e) => { console.error(e); alert('读取正文失败，请截图控制台发给 Claude'); } });
  } else {
    // fallback: read the editor DOM directly (old editor in an iframe, or the page itself)
    let html = document.body.innerHTML;
    document.querySelectorAll('iframe').forEach((f) => { try { html += f.contentDocument.body.innerHTML; } catch (e) {} });
    finish(html);
  }
})();
