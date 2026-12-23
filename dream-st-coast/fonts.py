"""把界面用到的字裁成小字体，写进 src/font/。改了界面文字后重跑一次：
   npm i @fontsource/noto-sans @fontsource/noto-sans-sc   （任意目录，SIL OFL 授权）
   pip install fonttools brotli
   python3 fonts.py <上面的 node_modules 路径>
build.js 会检查有没有漏字。"""
import re, sys, pathlib
from fontTools import subset
root = pathlib.Path(__file__).parent; src = root / 'src'; nm = pathlib.Path(sys.argv[1]) / '@fontsource'
bare = lambda t: re.sub(r'<!--.*?-->|/\*.*?\*/|(?<![:\'"])//[^\n]*', '', t, flags=re.S)  # 注释里的字不算
text = ''.join(bare((src / f).read_text()) for f in ('index.html', 'js/main.js', 'js/levels.js'))
LIGHT = '关卡挑战已暂停第通过时间到出发秒距终点还有米'  # 细体只用于大标题
cjk = ''.join(sorted(set(re.findall(r'[\u2014-\u2026\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]', text))))
latin = ''.join(chr(c) for c in range(0x20, 0x7f)) + '·×−'
def cut(a, b, t):
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga', 'tnum', 'palt']; o.hinting = False
    f = subset.load_font(str(a), o); s = subset.Subsetter(o); s.populate(text=t); s.subset(f); subset.save_font(f, str(b), o)
for w in (300, 400, 500):
    cut(nm / f'noto-sans/files/noto-sans-latin-{w}-normal.woff2', src / f'font/en-{w}.woff2', latin)
    cut(nm / f'noto-sans-sc/files/noto-sans-sc-chinese-simplified-{w}-normal.woff2', src / f'font/sc-{w}.woff2', LIGHT if w == 300 else cjk)
(src / 'font/chars.txt').write_text(cjk); print(len(cjk), '字', sum(f.stat().st_size for f in (src / 'font').glob('*.woff2')) // 1024, 'KB')
