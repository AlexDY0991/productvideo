"""storyboard sheet for the lantern film. board.py <folder of key frames .jpg> <out.jpg>"""
import sys,os,subprocess,json
src,out=sys.argv[1],sys.argv[2]; F='/tmp/claude-0/s/348198099212/scratchpad/fonts'
P=[('a01_0046','01','0–4.5s','雪夜，一盏没有点亮的羊灯睡着了。一粒火星飘下来。',''),
('a01_0104','02','','火星落进胸口，光从里到外亮起来，它醒了，第一眼看见你。','一盏灯，醒了。'),
('a02_0032','03','4.5–7s','它的光照见一架被雪盖住的 Dream ST。',''),
('a03_0034','04','7–10s','坐进座舱，雪一口气吹散，旋翼转起来。',''),
('a04_0042','05','10–12s','从雪码头离地，灯影贴着黑水飞。',''),
('a05_0062','06','12–16s','俯拍：它飞过的地方，整条河的莲花灯一盏接一盏亮。','一条河，醒了。'),
('a06_0046','07','16–19s','锦鲤灯从水里跃起，越过机舱，鱼跃龙门。',''),
('a07b_0036','08','19–21.5s','光传到岸边，玉羊和红羊也醒了。三羊开泰。',''),
('a07_0066','09','21.5–26s','青绿山水一座一座点亮，千里江山变成一片灯山。','千重山，醒了。'),
('a08_0092','10','26–30s','冲出云海，龙灯一节一节亮起，绕着三架飞机盘旋。',''),
('a09_0034','11','30–32s','天边还有最后一盏、也是最大的一盏灯，从灯芯开始烧亮。',''),
('a09_0070','12','32–34s','原来它就是太阳。黑夜一下变成朱红色的清晨。','天，亮了。'),
('a10_0116','13','34–40s','打铁花迸开，红灯笼一起升空，祝福写在太阳上。','新春快乐')]
ff=''.join(f"@font-face{{font-family:{n};src:url(file://{F}/{f})}}" for n,f in(('SerifB','SerifSC-Black.ttf'),('Sans','NotoSansSC.ttf'),('SansB','SansSC-Bold.ttf'),('NS','NotoSans.ttf')))
def card(p,big=False):
    k,n,t,d,c=p; cap=f'<div class=cap>{c}</div>' if c and k!='a10_0116' else ''
    return f'<figure class="{"big" if big else ""}"><div class=im style="background-image:url(file://{src}/{k}.jpg)">{cap}</div><figcaption><b>{n}</b><i>{t}</i><span>{d}</span></figcaption></figure>'
html=f"""<meta charset=utf8><style>{ff}
*{{box-sizing:border-box;margin:0}}body{{width:2400px;background:#0b0d14;color:#f2e6d2;font-family:Sans;padding:84px 72px 72px}}
header{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:56px}}h1{{font:normal 132px/1 SerifB;letter-spacing:.06em;color:#ffd9a0;text-shadow:0 0 60px rgba(255,120,20,.55)}}
h1 small{{font:500 40px/1 NS;letter-spacing:.02em;color:#ff8a3c;margin-left:28px;text-shadow:none}}header p{{font-size:32px;line-height:1.62;width:1240px;color:#d8cbb6}}
main{{display:grid;grid-template-columns:repeat(3,1fr);gap:44px 36px}}figure.big{{grid-column:span 3}}.im{{aspect-ratio:16/9;background-size:cover;background-position:center;position:relative;border-radius:6px;overflow:hidden}}
.cap{{position:absolute;left:6.5%;bottom:9%;font:normal 50px/1 SerifB;color:#fff1d8;letter-spacing:.08em;text-shadow:0 0 26px rgba(255,120,30,.9),0 1px 8px rgba(0,0,0,.6)}}.big .cap{{font-size:120px}}
figcaption{{display:grid;grid-template-columns:auto auto 1fr;gap:16px;align-items:baseline;margin-top:16px;font-size:27px;line-height:1.45;color:#cfc3b0}}figcaption b{{font:normal 34px/1 SansB;color:#ff7a1f}}figcaption i{{font:500 24px/1 NS;color:#8f8a86;font-style:normal}}
</style><header><h1>点亮<small>First Light</small></h1><p>整部片只讲一件事：一盏灯，把整个新年一个一个叫醒。世界里没有一样东西是“布景”，羊、河、鱼、山、龙，全都是没点亮的花灯；最后一盏，是太阳。</p></header>
<main>{''.join(card(p,p[0]=='a10_0116') for p in P)}</main>"""
h=os.path.splitext(out)[0]+'.html'; open(h,'w').write(html)
js=f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:2400,height:1000}}}});await p.goto('file://{h}');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({{path:'{out}',fullPage:true,type:'jpeg',quality:90}});await b.close()}})()"""
subprocess.run(['node','-e',js],check=True); os.remove(h); print(out,os.path.getsize(out)//1024,'KB')
