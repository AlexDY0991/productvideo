// CoolFly 飞行日志 · 导出草稿里「音频」的代码
// 用法：在一篇已经插入了配乐音频的草稿编辑页，打开浏览器控制台，粘贴本段运行。结果会自动复制到剪贴板，直接粘贴发给 Claude。
(() => {
  const finish = (html) => {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const sel = 'mp-common-mpaudio, mpvoice, mp-common-audio, mpaudio, [voice_encode_fileid], [data-voice_encode_fileid], ' +
      '[data-pluginname*="audio" i], [data-pluginname*="voice" i]';
    const all = [...doc.querySelectorAll(sel)];
    // keep the outermost matches only
    const top = all.filter((el) => !all.some((o) => o !== el && o.contains(el)));
    const list = top.map((el) => el.outerHTML);
    const out = 'COOLFLY_AUDIO ' + JSON.stringify(list);
    try { copy(out); } catch (e) { /* copy() only exists in the DevTools console */ }
    console.log(out);
    alert(list.length
      ? '找到 ' + list.length + ' 个音频，代码已复制到剪贴板。\n直接在和 Claude 的对话里粘贴发送即可。'
      : '没找到音频：请先在这篇草稿里用工具栏「音频」插入配乐，再运行一次。');
  };
  const api = window.__MP_Editor_JSAPI__;
  if (api) {
    api.invoke({ apiName: 'mp_editor_get_content', sucCb: (r) => finish((r && r.content) || ''),
      errCb: (e) => { console.error(e); alert('读取正文失败，请截图控制台发给 Claude'); } });
  } else {
    let html = document.body.innerHTML;
    document.querySelectorAll('iframe').forEach((f) => { try { html += f.contentDocument.body.innerHTML; } catch (e) {} });
    finish(html);
  }
})();
