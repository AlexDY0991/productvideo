// 把 src/ 里的样式、脚本和选关缩略图写进一个 index.html：node build.js
const fs = require('fs'), path = require('path'), src = path.join(__dirname, 'src');
const read = f => fs.readFileSync(path.join(src, f), 'utf8');
const inline = (f, tag) => {
  const t = read(f);
  if (new RegExp('</' + tag, 'i').test(t)) throw new Error(f + ' 含有 </' + tag + '，不能直接内嵌');
  return `<${tag}>\n/* ${f} */\n${t}\n</${tag}>`;
};
const css = f => inline(f, 'style').replace(/url\(\.\.\/(img\/[^)]+)\)/g, (_, i) => `url(data:image/jpeg;base64,${fs.readFileSync(path.join(src, i)).toString('base64')})`);
const html = read('index.html')
  .replace(/<link rel="stylesheet" href="([^"]+)">/g, (_, f) => css(f))
  .replace(/<script src="([^"]+)"><\/script>/g, (_, f) => inline(f, 'script'));
fs.writeFileSync(path.join(__dirname, 'index.html'), html);
console.log('index.html', (html.length / 1024).toFixed(0) + ' KB');
