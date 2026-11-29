#!/usr/bin/env python3
"""Write PowerPoint motion into the deck pptxgenjs produced.

pptxgenjs writes no transitions or animations, so this adds them from motion.json:
  * a slide transition per slide (morph, fly-through and flash fall back to fade on older PowerPoint);
  * entrance / exit effects that start by themselves when the slide opens (no clicks), staggered by delay;
  * background videos that play muted and loop from the moment the slide appears.
It also replaces image alt text that pptxgenjs fills with local file paths.
Usage: python3 pptx/add_motion.py pptx/CoolFly-PreA.raw.pptx pptx/motion.json pptx/CoolFly-PreA.pptx
"""
import json, re, sys, zipfile
from xml.sax.saxutils import escape

src, spec_path, dst = sys.argv[1:4]
spec = json.load(open(spec_path, encoding='utf-8'))['slides']

MC = 'http://schemas.openxmlformats.org/markup-compatibility/2006'
P14 = 'http://schemas.microsoft.com/office/powerpoint/2010/main'
P159 = 'http://schemas.microsoft.com/office/powerpoint/2015/09/main'


def transition(kind):
    plain = {
        'fade': '<p:transition spd="slow"><p:fade/></p:transition>',
        'fadeBlack': '<p:transition spd="slow"><p:fade thruBlk="1"/></p:transition>',
        'push': '<p:transition spd="slow"><p:push dir="u"/></p:transition>',
        'wipe': '<p:transition spd="slow"><p:wipe dir="r"/></p:transition>',
        'circle': '<p:transition spd="slow"><p:circle/></p:transition>',
    }
    if kind in plain:
        return plain[kind]
    fallback = '<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback>'
    if kind == 'morph':
        choice = f'<mc:Choice xmlns:p159="{P159}" Requires="p159"><p:transition spd="slow"><p159:morph option="byObject"/></p:transition></mc:Choice>'
    elif kind == 'flythrough':
        choice = f'<mc:Choice xmlns:p14="{P14}" Requires="p14"><p:transition spd="slow" p14:dur="1250"><p14:flythrough/></p:transition></mc:Choice>'
    elif kind == 'flash':
        choice = f'<mc:Choice xmlns:p14="{P14}" Requires="p14"><p:transition spd="slow" p14:dur="1000"><p14:flash/></p:transition></mc:Choice>'
    else:
        raise SystemExit(f'unknown transition {kind}')
    return f'<mc:AlternateContent xmlns:mc="{MC}">{choice}{fallback}</mc:AlternateContent>'


class Ids:
    def __init__(self, start):
        self.n = start

    def __call__(self):
        self.n += 1
        return self.n


def tgt(spid):
    return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'


def set_vis(nid, spid, val='visible', delay=0):
    return (f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst></p:cTn>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="{val}"/></p:to></p:set>')


def anim_prop(nid, spid, attr, frm, to, dur):
    return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>{tgt(spid)}'
            f'<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
            f'<p:tav tm="0"><p:val><p:strVal val="{frm}"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="{to}"/></p:val></p:tav></p:tavLst></p:anim>')


def effect(nid, spid, kind, delay, dur):
    """One auto-starting effect. Entrance unless kind == 'exit'."""
    fade = lambda d=dur: f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tgt(spid)}</p:cBhvr></p:animEffect>'
    if kind == 'fade':
        preset, sub, cls, body = 10, 0, 'entr', set_vis(nid, spid) + fade()
    elif kind == 'rise':  # Float In: fade + slide up a little
        preset, sub, cls, body = 42, 0, 'entr', set_vis(nid, spid) + fade() + anim_prop(nid, spid, 'ppt_x', '#ppt_x', '#ppt_x', dur) + anim_prop(nid, spid, 'ppt_y', '#ppt_y+.04', '#ppt_y', dur)
    elif kind in ('wipeL', 'wipeR', 'wipeU'):
        preset, sub, filt = 22, {'wipeL': 8, 'wipeR': 2, 'wipeU': 4}[kind], {'wipeL': 'wipe(left)', 'wipeR': 'wipe(right)', 'wipeU': 'wipe(down)'}[kind]
        cls = 'entr'
        body = set_vis(nid, spid) + f'<p:animEffect transition="in" filter="{filt}"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}"/>{tgt(spid)}</p:cBhvr></p:animEffect>'
    elif kind == 'zoom':  # subtle zoom: fade + grow from 80 %
        preset, sub, cls = 53, 16, 'entr'
        body = set_vis(nid, spid) + fade() + anim_prop(nid, spid, 'ppt_w', '#ppt_w*0.8', '#ppt_w', dur) + anim_prop(nid, spid, 'ppt_h', '#ppt_h*0.8', '#ppt_h', dur)
    elif kind == 'blink':  # appear, then flash three times
        preset, sub, cls = 10, 0, 'entr'
        body = set_vis(nid, spid) + fade(150)
        for k in range(3):
            body += (f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="120"><p:stCondLst><p:cond delay="{200 + k * 260}"/></p:stCondLst></p:cTn>{tgt(spid)}</p:cBhvr></p:animEffect>'
                     f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="120"><p:stCondLst><p:cond delay="{330 + k * 260}"/></p:stCondLst></p:cTn>{tgt(spid)}</p:cBhvr></p:animEffect>')
    elif kind == 'exit':
        preset, sub, cls = 10, 0, 'exit'
        body = (f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}"/>{tgt(spid)}</p:cBhvr></p:animEffect>'
                + set_vis(nid, spid, 'hidden', max(0, dur - 1)))
    else:
        raise SystemExit(f'unknown effect {kind}')
    return (f'<p:par><p:cTn id="{nid()}" presetID="{preset}" presetClass="{cls}" presetSubtype="{sub}" fill="hold" nodeType="withEffect">'
            f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst></p:cTn></p:par>')


def media_call(nid, spid, dur):
    return (f'<p:par><p:cTn id="{nid()}" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="withEffect">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)">'
            f'<p:cBhvr><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>{tgt(spid)}</p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par>')


def media_node(nid, spid):
    return (f'<p:video><p:cMediaNode vol="0" mute="1"><p:cTn id="{nid()}" repeatCount="indefinite" fill="hold" display="0">'
            f'<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn>{tgt(spid)}</p:cMediaNode></p:video>')


def shapes(xml):
    """name → id for every drawing object; '@title' / '@eyebrow' for the layout placeholders."""
    out = {}
    for m in re.finditer(r'<p:cNvPr id="(\d+)" name="([^"]*)"', xml):
        out.setdefault(m.group(2), m.group(1))
    for blk in re.findall(r'<p:sp>.*?</p:sp>', xml, re.S):
        ph = re.search(r'<p:ph\s[^>]*type="(title|body)"', blk)
        if ph:
            sid = re.search(r'<p:cNvPr id="(\d+)"', blk).group(1)
            out['@title' if ph.group(1) == 'title' else '@eyebrow'] = sid
    return out


def timing(xml, fx, videos):
    ids = shapes(xml)
    nid = Ids(2)
    inner, missing = [], []
    for v in videos or []:
        sid = ids.get(escape(v['name'], {'"': '&quot;'}))
        if sid:
            inner.append(media_call(nid, sid, v['dur']))
        else:
            missing.append(v['name'])
    for e in sorted(fx or [], key=lambda e: e['delay']):
        sid = ids.get(escape(e['name'], {'"': '&quot;'}))
        if not sid:
            missing.append(e['name'])
            continue
        inner.append(effect(nid, sid, e['effect'], e['delay'], e['dur']))
    if not inner:
        return '', missing
    grp_a, grp_b = nid(), nid()
    seq = (f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
           f'<p:par><p:cTn id="{grp_a}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
           f'<p:par><p:cTn id="{grp_b}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>{"".join(inner)}</p:childTnLst></p:cTn></p:par>'
           f'</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
           f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
           f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>')
    vids = ''.join(media_node(nid, ids[escape(v['name'], {'"': '&quot;'})]) for v in videos or [] if escape(v['name'], {'"': '&quot;'}) in ids)
    return (f'<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            f'{seq}{vids}</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'), missing


def alt_text(xml):
    def fix(m):
        stem = m.group(1).rsplit('.', 1)[0]
        if stem.startswith(('shade', 'stars')):
            return 'descr=""'
        return 'descr="' + stem.replace('-cut', '').replace('-', ' ') + '"'
    return re.sub(r'descr="[^"]*/media/([^"/]+)"', fix, xml)


zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
report = []
for item in zin.infolist():
    data = zin.read(item.filename)
    m = re.fullmatch(r'ppt/slides/slide(\d+)\.xml', item.filename)
    if m:
        xml = alt_text(data.decode('utf-8'))
        sp = spec.get(m.group(1), {})
        tim, missing = timing(xml, sp.get('fx'), sp.get('videos'))
        tr = transition(sp['transition']) if sp.get('transition') else ''
        assert '<p:timing' not in xml and '<p:transition' not in xml
        xml = xml.replace('</p:clrMapOvr>', '</p:clrMapOvr>' + tr + tim, 1)
        data = xml.encode('utf-8')
        report.append((int(m.group(1)), len(sp.get('fx') or []), len(sp.get('videos') or []), sp.get('transition', '-'), missing))
    elif item.filename.endswith('.xml') or item.filename.endswith('.rels'):
        data = alt_text(data.decode('utf-8')).encode('utf-8')
    zi = zipfile.ZipInfo(item.filename, item.date_time)
    zi.compress_type = zipfile.ZIP_STORED if item.filename.endswith(('.mp4', '.png', '.jpg', '.jpeg')) else zipfile.ZIP_DEFLATED
    zout.writestr(zi, data)
zout.close()
for n, f, v, t, miss in sorted(report):
    print(f'slide {n:2d}: {f:3d} effects, {v} video, transition {t}' + (f'  MISSING {miss}' if miss else ''))
