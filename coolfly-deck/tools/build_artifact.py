#!/usr/bin/env python3
"""Write artifact.html: index.html without the document wrapper (doctype, html/head/body, charset and
viewport metas), which the claude.ai artifact host adds itself. Run after build_fonts.py."""
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
s = (root / 'index.html').read_text(encoding='utf-8')
s = re.sub(r'<!doctype html>\s*', '', s, flags=re.I)
s = re.sub(r'<html[^>]*>\s*|</html>\s*', '', s)
s = re.sub(r'<head>\s*|</head>\s*|<body>\s*|</body>\s*', '', s)
s = re.sub(r'<meta charset="utf-8">\s*', '', s)
s = re.sub(r'<meta name="viewport"[^>]*>\s*', '', s)
(root / 'artifact.html').write_text(s, encoding='utf-8')
print('artifact.html', len(s) // 1024, 'KB')
