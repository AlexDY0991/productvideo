import sys,glob
from PIL import Image,ImageDraw
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);fs=sorted(glob.glob(d+'/*.jpg'));fs=[f for f in fs if len(sys.argv)<6 or any(f.endswith(x+'.jpg') for x in sys.argv[5].split(','))]
h=w*9//16;r=-(-len(fs)//cols);s=Image.new('RGB',(cols*w,r*h));D=ImageDraw.Draw(s)
for i,f in enumerate(fs):
    s.paste(Image.open(f).resize((w,h)),(i%cols*w,i//cols*h));D.text((i%cols*w+6,i//cols*h+4),f.split('/')[-1][:-4],fill=(255,255,0))
s.save(out,quality=90)
