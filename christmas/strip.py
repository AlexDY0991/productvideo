import sys,os
from PIL import Image,ImageDraw
# python3 strip.py dir out f0 f1 step cols w
d,o,a,b,st,c,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]);fs=[i for i in range(a,b,st) if os.path.exists(f'{d}/f_{i:04d}.jpg')];h=w*9//16
s=Image.new('RGB',(c*w,-(-len(fs)//c)*h));D=ImageDraw.Draw(s)
for k,i in enumerate(fs):s.paste(Image.open(f'{d}/f_{i:04d}.jpg').resize((w,h)),(k%c*w,k//c*h));D.text((k%c*w+4,k//c*h+3),f'{i} {i/24:.2f}',fill=(255,255,0))
s.save(o,quality=88)
