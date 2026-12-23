// 把 src/ 里的样式、字体、脚本和地图图片写进一个 index.html：node build.js
const fs = require('fs'), path = require('path'), src = path.join(__dirname, 'src');
const read = f => fs.readFileSync(path.join(src, f), 'utf8');
const inline = (f, tag) => {
  const t = read(f);
  if (new RegExp('</' + tag, 'i').test(t)) throw new Error(f + ' 含有 </' + tag + '，不能直接内嵌');
  return `<${tag}>\n/* ${f} */\n${t}\n</${tag}>`;
};
const css = f => inline(f, 'style').replace(/url\(\.\.\/((img|font)\/[^)]+)\)/g, (_, i, k) => `url(data:${k === 'img' ? 'image/jpeg' : 'font/woff2'};base64,${fs.readFileSync(path.join(src, i)).toString('base64')})`);
// 界面用字必须都在裁好的字体里，否则会掉回系统字体
{ const bare = t => t.replace(/<!--[\s\S]*?-->|\/\*[\s\S]*?\*\/|(?<![:'"])\/\/[^\n]*/g, ''), have = new Set(read('font/chars.txt')), miss = [...new Set(['index.html', 'js/main.js', 'js/levels.js', 'js/world.js'].map(f => bare(read(f))).join('').match(/[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]/g))].filter(c => !have.has(c));
  if (miss.length) throw new Error('字体缺字：' + miss.join('') + '，请重跑 fonts.py'); }
const html = read('index.html')
  .replace(/<link rel="stylesheet" href="([^"]+)">/g, (_, f) => css(f))
  .replace(/<script src="([^"]+)"><\/script>/g, (_, f) => inline(f, 'script'));
fs.writeFileSync(path.join(__dirname, 'index.html'), html);
console.log('index.html', (html.length / 1024).toFixed(0) + ' KB');
