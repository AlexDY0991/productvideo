import pathlib
S='/tmp/claude-0/s/956474375747/scratchpad'
FONT='<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wdth,wght@62.5..100,100..900&family=Noto+Sans+SC:wght@100..900&display=swap" rel="stylesheet">'
BASE="""*{margin:0;padding:0;box-sizing:border-box}
html,body{width:864px;height:1152px}
.p{position:relative;width:864px;height:1152px;overflow:hidden;font-family:'Noto Sans','Noto Sans SC',sans-serif;color:#fff}
.bg{position:absolute;inset:0;background:center/cover no-repeat}
.hd{position:absolute;display:flex;align-items:center;gap:20px}
.hd .cf{height:26px}.hd .sep{width:1px;height:26px;background:rgba(255,255,255,.5)}.hd .ces{height:23px}
.cond{font-stretch:62.5%}
"""
LOCK=f'<img class="cf" src="file://{S}/assets/lockup_white.png"><div class="sep"></div><img class="ces" src="file://{S}/assets/ces_white.png">'

SUBS=None
VENUE_EN='LVCC NORTH HALL'
VENUE_CN='LVCC 北馆'
FOOT_EN='LAS VEGAS, USA'
def poster_a(lang):
    if lang=='en':
        kick="YOU'RE INVITED &nbsp;·&nbsp; CES 2027"
        tag='<div class="tag cond">STARTS HERE.</div>'
        cols=[('DATE','JAN 6–9, 2027',''),('VENUE',VENUE_EN,''),('BOOTH','#15927','o')]
        foot=('COOLFLY PERSONAL AIRCRAFT','MEET US AT CES 2027')
        SUBS=['Wed – Sat','Las Vegas, USA','See you there']
    else:
        kick="CES 2027 &nbsp;·&nbsp; 拉斯维加斯见"
        tag='<div class="tag cn">你的飞行，从这里开始</div>'
        cols=[('日期 DATE','2027.1.6 – 1.9',''),('地点 VENUE',VENUE_CN,''),('展位 BOOTH','15927','o')]
        foot=('COOLFLY PERSONAL AIRCRAFT','CES 2027 · LAS VEGAS')
        SUBS=['周三至周六','美国 · 拉斯维加斯','现场见']
    css=BASE+"""
.bg{background-image:url(file://%s/clean/a1.png)}
.topshade{position:absolute;left:0;top:0;width:100%%;height:520px;background:radial-gradient(120%% 90%% at 0%% 0%%,rgba(10,8,10,.55) 0%%,rgba(10,8,10,0) 60%%)}
.hd{left:48px;top:44px}.hd .cf{height:29px}.hd .sep{height:29px}.hd .ces{height:26px}
.kick{position:absolute;left:50px;top:112px;color:#FF5A00;font-size:15px;font-weight:600;letter-spacing:.26em}
.h1{position:absolute;left:44px;top:132px;color:#FF5A00;font-weight:900;font-size:118px;line-height:.9;letter-spacing:-.005em;text-shadow:0 6px 30px rgba(0,0,0,.25)}
.tag{position:absolute;left:49px;top:356px;color:#fff;font-weight:600;font-size:40px;letter-spacing:.02em}
.tag.cn{font-size:25px;font-weight:700;letter-spacing:.06em;top:362px}
.bar{position:absolute;left:0;right:0;bottom:0;height:178px;background:linear-gradient(180deg,rgba(12,11,12,.55),rgba(12,11,12,.88));backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-top:1px solid rgba(255,255,255,.14);padding:26px 48px 0}
.cols{display:grid;grid-template-columns:repeat(3,1fr);grid-auto-flow:row}
.cols>*{padding-left:24px;border-left:1px solid rgba(255,255,255,.16)}
.cols>.k0{padding-left:0;border-left:none}
.lb{font-size:11px;letter-spacing:.24em;color:rgba(255,255,255,.55);font-weight:500;padding-bottom:8px}
.v{font-weight:700;font-size:30px;line-height:1;white-space:nowrap;align-self:baseline}
.v.o{color:#FF5A00;font-size:40px;font-weight:800}
.sb{font-size:13px;color:rgba(255,255,255,.62);padding-top:7px;white-space:nowrap}
.bar.two{height:198px}
.ft{position:absolute;left:48px;right:48px;bottom:24px;display:flex;justify-content:space-between;font-size:10.5px;letter-spacing:.34em;color:rgba(255,255,255,.5)}
"""%S
    n=len(cols)
    lbs=''.join(f'<div class="lb k{i}">{a}</div>' for i,(a,b,o) in enumerate(cols))
    vs=''.join(f'<div class="v cond {o} k{i}">{b}</div>' for i,(a,b,o) in enumerate(cols))
    subs=''.join(f'<div class="sb k{i}">{c}</div>' for i,c in enumerate(SUBS)) if SUBS else ''
    cells=lbs+vs+subs
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">{FONT}<style>{css}</style></head><body><div class="p">
<div class="bg"></div><div class="topshade"></div>
<div class="hd">{LOCK}</div>
<div class="kick">{kick}</div>
<div class="h1 cond">YOUR<br>FLIGHT</div>
{tag}
<div class="bar{" two" if SUBS else ""}"><div class="cols">{cells}</div><div class="ft"><span>{foot[0]}</span><span>{foot[1]}</span></div></div>
</div></body></html>'''

def poster_b(lang):
    if lang=='en':
        kick="YOU'RE INVITED TO CES 2027"
        L=('LAS VEGAS, USA','JAN 6–9, 2027'); R=('LVCC NORTH HALL','BOOTH #15927')
    else:
        kick="CES 2027 · 拉斯维加斯见"
        L=('美国 · 拉斯维加斯','2027.1.6 – 1.9'); R=('LVCC 北馆','展位 15927')
    css=BASE+"""
.bg{background-image:url(file://%s/clean/b1.png)}
.hd{left:0;right:0;top:40px;justify-content:center;gap:26px}.hd .cf{height:34px}.hd .sep{height:34px}.hd .ces{height:30px}
.kick{position:absolute;left:36px;top:150px;color:#F4ECDD;font-size:17px;font-weight:500;letter-spacing:.32em;text-shadow:0 1px 12px rgba(0,40,40,.35)}
.kick.cn{letter-spacing:.24em;font-size:18px}
.bar{position:absolute;left:0;right:0;top:1013px;bottom:0;background:#094648;display:flex;align-items:center;padding:0 40px}
.blk{flex:1}
.blk.r{padding-left:34px;border-left:1px solid rgba(244,236,221,.3)}
.lb{font-size:14px;letter-spacing:.28em;color:#F4ECDD;opacity:.82;font-weight:400;margin-bottom:4px}
.v{font-weight:800;font-size:50px;line-height:1;color:#F4ECDD;white-space:nowrap}
.v.o{color:#FF5A00}
.v.cn{font-stretch:100%%;font-size:40px;font-weight:700}
"""%S
    cn=' cn' if lang=='cn' else ''
    v2=' cn' if lang=='cn' else ''
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">{FONT}<style>{css}</style></head><body><div class="p">
<div class="bg"></div>
<div class="hd">{LOCK}</div>
<div class="kick{cn}">{kick}</div>
<div class="bar"><div class="blk"><div class="lb">{L[0]}</div><div class="v cond">{L[1]}</div></div>
<div class="blk r"><div class="lb">{R[0]}</div><div class="v cond o{v2 if lang=='cn' else ''}">{R[1]}</div></div></div>
</div></body></html>'''

for lang in ['en','cn']:
    pathlib.Path(f'{S}/build/A_{lang}.html').write_text(poster_a(lang),encoding='utf-8')
    pathlib.Path(f'{S}/build/B_{lang}.html').write_text(poster_b(lang),encoding='utf-8')
