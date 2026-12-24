import sys; from cut import *; from PIL import Image,ImageDraw
def draw(layers,size=(1200,900),sc=700,o=(600,560),bg=(238,226,200),ss=2):
    im=Image.new('RGB',(size[0]*ss,size[1]*ss),bg)
    for L,col in layers:
        m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
        for i,p in enumerate(L): d.polygon([((o[0]+x*sc)*ss,(o[1]-y*sc)*ss) for x,y in p],fill=255 if i==0 else 0)
        im.paste(Image.new('RGB',im.size,col),(0,0),m)
    return im.resize(size,Image.LANCZOS)
def posed(P=None,head=0,tail=0):
    """P: joint angles deg for near/far legs: fu,fl,hu,hl,(far) Fu,Fl,Hu,Hl"""
    G=goat(); P=P or {}; g=lambda k:P.get(k,0); L=[]; R=(196,32,28); D=(150,20,22)
    def leg(u,l,jk,ju,jl,col,off):
        a=g(ju); up=xf(G[u],1,a,A(GJ[jk])+A(off)); r=math.radians(a); k=GJ[l]; kn=A(GJ[jk])+A(off)+A([k[0]*math.cos(r)-k[1]*math.sin(r),k[0]*math.sin(r)+k[1]*math.cos(r)]); L.append((xf(G[l],1,a+g(jl),kn),col)); L.append((up,col))
    leg('fu','fl','fu','Fu','Fl',D,(.05,.0)); leg('hu','hl','hu','Hu','Hl',D,(.06,.0)); L.append((xf(G['tail'],1,tail,(-.60,.30)),R)); L.append((G['body'],R)); leg('fu','fl','fu','fu','fl',R,(0,0)); leg('hu','hl','hu','hu','hl',R,(0,0))
    for k in('beard','head','ear','horn'): L.append((xf(G[k],1,head,GJ['head']),R if k!='horn' else (214,150,50)))
    return L
if __name__=='__main__':
    a=draw(posed(),(900,900),620,(420,560)); b=draw(posed(dict(fu=62,fl=-70,Fu=48,Fl=-52,hu=-48,hl=22,Hu=-40,Hl=16),head=6,tail=20),(900,900),620,(420,560)); im=Image.new('RGB',(1800,900)); im.paste(a,(0,0)); im.paste(b,(900,0)); im.save(sys.argv[1])
