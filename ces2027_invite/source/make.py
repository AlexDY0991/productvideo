import sys, pathlib
S='/tmp/claude-0/s/956474375747/scratchpad'
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:864px;height:1152px;background:#191B1F}
.p{position:relative;width:864px;height:1152px;overflow:hidden;font-family:'Noto Sans','Noto Sans SC',sans-serif;color:#fff}
.bg{position:absolute;inset:0;background:url(KV) center/cover no-repeat}
.shade{position:absolute;inset:0;background:
 linear-gradient(180deg,rgba(14,16,20,.72) 0%,rgba(14,16,20,.35) 30%,rgba(14,16,20,0) 44%),
 linear-gradient(0deg,rgba(12,13,16,.96) 0%,rgba(12,13,16,.82) 17%,rgba(12,13,16,0) 34%)}
.hd{position:absolute;left:56px;top:50px;display:flex;align-items:center;gap:22px}
.hd .cf{height:27px}.hd .sep{width:1px;height:28px;background:rgba(255,255,255,.45)}.hd .ces{height:24px}
.kick{position:absolute;left:56px;top:142px;display:flex;align-items:center;gap:14px;color:#FF5A00;font-weight:500;font-size:14px;letter-spacing:.3em}
.kick i{display:block;width:30px;height:2px;background:#FF5A00}
.h1{position:absolute;left:52px;top:166px;font-weight:700;font-stretch:75%;line-height:.96;letter-spacing:-.01em}
.h1 .o{color:#FF5A00;font-weight:700}
.sub{position:absolute;left:56px;color:rgba(255,255,255,.82);font-weight:400}
.info{position:absolute;left:56px;right:56px;bottom:92px;border-top:1px solid rgba(255,255,255,.28);padding-top:22px;display:grid;gap:0}
.info .c{padding-right:18px}
.info .c+.c{border-left:1px solid rgba(255,255,255,.18);padding-left:22px}
.lb{font-size:11.5px;letter-spacing:.22em;color:#B9BEC6;font-weight:500;margin-bottom:10px}
.v{font-size:24px;font-weight:500;line-height:1.2;white-space:nowrap}
.v2{font-size:14px;color:rgba(255,255,255,.7);margin-top:6px;font-weight:400;white-space:nowrap}
.v.o{color:#FF5A00}
.ft{position:absolute;left:56px;right:56px;bottom:44px;display:flex;justify-content:space-between;font-size:10.5px;letter-spacing:.42em;color:rgba(255,255,255,.5);font-weight:400}
"""
def page(lang):
    if lang=='en':
        kick="YOU'RE INVITED"
        h1='<div style="font-size:96px">YOUR FLIGHT</div><div class="o" style="font-size:96px">STARTS HERE</div>'
        sub_top=392; sub='<div style="font-size:19px;line-height:1.55">Meet CoolFly personal aircraft up close<br>at CES 2027 in Las Vegas.</div>'
        cols='grid-template-columns:1.05fr 1.25fr .9fr'
        info=[('DATE','JAN 6–9, 2027','CES 2027',''),('VENUE','LVCC North Hall','Las Vegas Convention Center',''),('BOOTH','#15927','See you there','o')]
        ft=('COOLFLY  PERSONAL  AIRCRAFT','LAS VEGAS · USA')
    else:
        kick="拉斯维加斯见"
        h1='<div style="font-size:76px;letter-spacing:.02em">你的飞行</div><div class="o" style="font-size:76px;letter-spacing:.02em">从这里开始</div>'
        sub_top=366; sub='<div style="font-size:20px;line-height:1.7;letter-spacing:.04em">酷飞（CoolFly）个人飞行器亮相 CES 2027<br>欢迎莅临展位，近距离了解个人飞行器</div>'
        cols='grid-template-columns:1.2fr 1.2fr .85fr'
        info=[('日期 DATE','2027 年 1 月 6—9 日','CES 2027',''),('地点 VENUE','LVCC 北馆','美国拉斯维加斯会展中心',''),('展位 BOOTH','15927','现场见','o')]
        ft=('COOLFLY  PERSONAL  AIRCRAFT','LAS VEGAS · USA')
    cells=''.join(f'<div class="c"><div class="lb">{a}</div><div class="v {o}">{b}</div><div class="v2">{c}</div></div>' for a,b,c,o in info)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wdth,wght@62.5..100,100..900&family=Noto+Sans+SC:wght@100..900&display=swap" rel="stylesheet">
<style>{CSS.replace('KV','file://'+S+'/kv/kv2.png')}</style></head><body><div class="p">
<div class="bg"></div><div class="shade"></div>
<div class="hd"><img class="cf" src="file://{S}/assets/lockup_white.png"><div class="sep"></div><img class="ces" src="file://{S}/assets/ces_white.png"></div>
<div class="kick"><i></i>{kick}</div>
<div class="h1">{h1}</div>
<div class="sub" style="top:{sub_top}px">{sub}</div>
<div class="info" style="{cols}">{cells}</div>
<div class="ft"><span>{ft[0]}</span><span>{ft[1]}</span></div>
</div></body></html>"""
for lang in ['en','cn']:
    pathlib.Path(f'{S}/build/{lang}.html').write_text(page(lang),encoding='utf-8')
