"""Paper world: gilded-edge papercut sheets, blue-green mountains, clouds, pines, lanterns, window flower, the goat puppet."""
import sys; sys.path[:0]=['/home/user/productvideo/cg2027/lib','/home/user/productvideo/cg2027/spring','/home/user/productvideo/cg2027/ces']
from scenes import *
from cut import *
from shapely.geometry import Polygon,MultiPolygon,Point,box
from shapely.ops import unary_union
import shapely,mapbox_earcut as earcut
A=np.array
def poly(p): q=Polygon(p); return q if q.is_valid else q.buffer(0)
def U(*L): return unary_union([poly(p) if not hasattr(p,'geom_type') else p for p in L])
def cutout(outer,holes): return U(outer).difference(U(*holes)) if holes else U(outer)
# ------------------------------------------------------------------ sheets
def sheet(geo,mt,edge,th=.012,name='sheet',simp=.0008,z0=0):
    """shapely geometry (x,z plane) -> paper sheet with thickness; front faces -Y. face mats: 0 paper, 1 cut edge"""
    geo=shapely.simplify(geo,simp); gs=[g for g in (geo.geoms if hasattr(geo,'geoms') else [geo]) if g.geom_type=='Polygon' and g.area>1e-5]; V=[];F=[];M=[]
    for g in gs:
        rings=[A(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]]+[A(r.coords)[:-1] for r in shapely.geometry.polygon.orient(g).interiors]; P=np.concatenate(rings); ends=np.cumsum([len(r) for r in rings]).astype('u4'); tri=earcut.triangulate_float64(P[:,:2].astype('f8'),ends).reshape(-1,3); b=len(V); n=len(P)
        V+=[(x,-th/2,z) for x,z in P[:,:2]]+[(x,th/2,z) for x,z in P[:,:2]]; F+=[(b+a,b+c,b+d) for a,d,c in tri][:0]
        for a,c,d in tri: F.append((b+a,b+c,b+d)); M.append(0); F.append((b+n+d,b+n+c,b+n+a)); M.append(0)
        s=0
        for r in rings:
            k=len(r)
            for i in range(k): j=(i+1)%k; F.append((b+s+i,b+n+s+i,b+n+s+j,b+s+j)); M.append(1)
            s+=k
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(mt); me.materials.append(edge); me.polygons.foreach_set('material_index',M); me.update(); o=link(bpy.data.objects.new(name,me)); return o
def paper(name,col,col2=None,z=(0,1),trans=.22,rough=.72,fib=1.0,space='Object',sheen=.15):
    """fibrous handmade paper; optional vertical gradient col (top) -> col2 (bottom) in object z"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=.25; tc=N.new('ShaderNodeTexCoord')
    if col2:
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs[space],sp.inputs[0]); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.35; nz.inputs['Detail'].default_value=4; L.new(tc.outputs[space],nz.inputs['Vector']); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=(z[1]-z[0])*.5; L.new(nz.outputs[0],ad.inputs[0]); L.new(sp.outputs[2],ad.inputs[2]); mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=z[0]+(z[1]-z[0])*.25; mr.inputs['From Max'].default_value=z[1]+(z[1]-z[0])*.25; L.new(ad.outputs[0],mr.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*col2,1); mx.inputs[7].default_value=(*col,1); L.new(mr.outputs[0],mx.inputs[0]); C=mx.outputs[2]
    else: rgb=N.new('ShaderNodeRGB'); rgb.outputs[0].default_value=(*col,1); C=rgb.outputs[0]
    # mottling + fibres
    n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=9*fib; n1.inputs['Detail'].default_value=6; L.new(tc.outputs[space],n1.inputs['Vector']); v=N.new('ShaderNodeMapRange'); v.inputs['To Min'].default_value=.80; v.inputs['To Max'].default_value=1.20; L.new(n1.outputs[0],v.inputs[0]); hv=N.new('ShaderNodeHueSaturation'); L.new(C,hv.inputs['Color']); L.new(v.outputs[0],hv.inputs['Value']); L.new(hv.outputs[0],b.inputs['Base Color'])
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(38*fib,38*fib,190*fib); mp.inputs['Rotation'].default_value=(0,.5,0); L.new(tc.outputs[space],mp.inputs[0]); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Detail'].default_value=3; n2.inputs['Scale'].default_value=1; n2.inputs['Distortion'].default_value=1.4; L.new(mp.outputs[0],n2.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.30; bp.inputs['Distance'].default_value=.004/fib; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    if trans: t=N.new('ShaderNodeBsdfTranslucent'); L.new(hv.outputs[0],t.inputs[0]); mx2=N.new('ShaderNodeMixShader'); mx2.inputs[0].default_value=trans; o=[n for n in N if n.type=='OUTPUT_MATERIAL'][0]; L.new(b.outputs[0],mx2.inputs[1]); L.new(t.outputs[0],mx2.inputs[2]); L.new(mx2.outputs[0],o.inputs[0])
    return m
def gold(name='gold',e=.0): m=mat(name,(1.0,.62,.24),1.0,.26); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.5,.14,1); b.inputs['Emission Strength'].default_value=e; return m
def goldleaf(name='leaf'):
    m=mat(name,(1.0,.60,.21),1.0,.34); nt=m.node_tree; N=nt.nodes; L=nt.links; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=26; n.inputs['Detail'].default_value=5; L.new(tc.outputs['Object'],n.inputs['Vector']); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.004; L.new(n.outputs[0],b.inputs['Height']); L.new(b.outputs[0],N['Principled BSDF'].inputs['Normal']); return m
# ------------------------------------------------------------------ landscape
def peakline(x,peaks,seed=0,rough=1.0):
    """stacked rounded pinnacles as in blue-green landscape scrolls"""
    h=np.full_like(x,-1e9)
    for px,H,w in peaks: u=np.abs(x-px)/w; h=np.maximum(h,H-w*(1.75*u**1.7+2.4*np.maximum(u-1,0)))
    n=fbm(x*.9+seed*3.1,x*0+seed,seed+1,5)-.5; n2=np.abs(fbm(x*2.6+seed,x*0+7+seed,seed+2,3)-.5); return h+rough*(n*.55-n2*.5)
def mountain(x0,x1,base,peaks,seed=0,rough=1.0,cuts=True,cw=.05,n=700):
    """returns (geometry, ridge function)"""
    x=np.linspace(x0,x1,n); h=np.maximum(peakline(x,peaks,seed,rough),base+.05); out=np.concatenate([np.stack([x,h],1),[[x1,base-6],[x0,base-6]]]); H=[]
    if cuts:
        r=random.Random(seed+5); f=lambda q:float(np.interp(q,x,h))
        for px,Hh,w in peaks:
            for sgn in(-1,1):
                for k in range(4 if w>1.2 else 3):
                    off=(.13+.17*k)*w*.8; L_=w*(.85-.13*k); pts=[]
                    for u in np.linspace(.04+.05*k,1,16):
                        q=px+sgn*L_*u*.95; pts.append((q,min(f(q),Hh+.2)-off*(1+.35*u)-.02))
                    pts=A(pts); 
                    if pts[:,1].min()<base-1: pts=pts[pts[:,1]>base-1]
                    if len(pts)>6: H.append(stroke(cr([tuple(p) for p in pts[::2]],0,8),taper(cw*(1.25-.16*k)*min(1.6,w**.5),.55)))
    return cutout(out,H).buffer(.012).buffer(-.012),(lambda q:float(np.interp(q,x,h)))
def cloud(w=3.0,seed=0,cw=.05):
    """auspicious cloud: scalloped lobes with scroll cuts and long tails"""
    r=random.Random(seed); L=[];C=[]; n=r.choice([4,5]); xs=np.linspace(-.5,.5,n)*w*.62; R=[]
    for i,x in enumerate(xs): q=w*(.12+.085*math.sin(math.pi*(i+.5)/n))*(1+r.uniform(-.12,.12)); R.append(q); L.append(Point(x,q*.72).buffer(q,48))
    L.append(box(-w*.42,-w*.05,w*.42,w*.12).buffer(w*.045)); tl=[poly(stroke(cr([(-w*.34,.0),(-w*.60,-w*.015),(-w*.86,w*.03)],0),fade(w*.13,.004))),poly(stroke(cr([(w*.34,.0),(w*.58,-w*.03),(w*.80,-w*.005)],0),fade(w*.13,.004)))]; g=unary_union(L+tl).buffer(w*.02).buffer(-w*.02)
    for i,(x,q) in enumerate(zip(xs,R)): s=1 if i%2 else -1; C.append(stroke(spiral((x,q*.72),q*.74,q*.13,90-s*30,90+s*400,60),taper(cw*w/3,.45)))
    C.append(stroke(cr([(-w*.62,.004),(-w*.3,w*.0),(w*.1,-w*.012),(w*.52,-w*.012)],0),taper(cw*w/3*.8,.5))); return g.difference(U(*C))
def pine(h=1.6,seed=0):
    """wind-bent pine with fan-shaped needle clusters"""
    r=random.Random(seed); b=r.choice([-1,1]); T=cr([(0,-.15),(.05*b,h*.25),(-.04*b,h*.5),(.10*b,h*.78),(.20*b,h)],0); G=[poly(stroke(T,fade(.13*h,.03*h)))]; F=[];Hh=[]
    at=lambda u:T[int(u*(len(T)-1))]
    for u,s,l in((.42,-b,.42),(.60,b,.48),(.78,-b,.36),(1.0,b,.10)):
        p=at(u); e=p+A([s*l*h,.10*h]); G.append(poly(stroke(cr([tuple(p),tuple((p+e)/2+A([0,-.03*h])),tuple(e)],0),fade(.045*h,.018*h))))
        for k in range(3 if l>.2 else 2): c=p+(e-p)*(.45+.33*k)+A([0,.02*h*k]); R=h*(.20-.02*k); F.append((c,R))
    for c,R in F:
        a=np.radians(np.linspace(-14,194,60)); rr=R*(1+.055*np.cos(np.linspace(0,13*2*np.pi,60))); G.append(poly(np.concatenate([np.stack([c[0]+rr*np.cos(a),c[1]+rr*np.sin(a)*.72],1),[[c[0],c[1]-R*.12]]])))
        for q in np.linspace(12,168,8): Hh.append(drop(c+A([math.cos(math.radians(q)),math.sin(math.radians(q))*.72])*R*.30,math.degrees(math.atan2(math.sin(math.radians(q))*.72,math.cos(math.radians(q)))),R*.56,R*.075))
    return unary_union(G).difference(U(*Hh))
def window(R=5.0,ri=.60):
    """round window flower: goats' horns scrolls, plum blossoms, saw-tooth rim. ri = clear opening (fraction)"""
    n=12; H=[]; g=Point(0,0).buffer(R,180)
    add=lambda p,k:H.extend(xf([p],1,k*360/n)); r1=R*ri
    for k in range(n):
        c=(0,R*(ri+.185)); add(flower(c,R*.030),k)
        for j in range(5): a=math.radians(90+72*j); add(drop((c[0]+R*.042*math.cos(a),c[1]+R*.042*math.sin(a)),90+72*j,R*.052,R*.040),k)
        for s in(-1,1):
            add(stroke(spiral((s*R*.155,R*(ri+.125)),R*.060,R*.012,90+s*70,90-s*430,60),taper(R*.017,.45)),k); add(stroke(cr([(s*R*.045,R*(ri+.075)),(s*R*.075,R*(ri+.040)),(s*R*.17,R*(ri+.028))],0),taper(R*.016,.55)),k)
            add(drop((s*R*.098,R*(ri+.265)),90-s*38,R*.060,R*.022,s*.25),k); add(drop((s*R*.055,R*(ri+.285)),90-s*14,R*.045,R*.018,0),k)
    m=n*6
    for k in range(m): H.extend(xf([drop((0,R*.925),90,R*.050,R*.026)],1,(k+.5)*360/m))
    m=n*4
    for k in range(m): H.extend(xf([stroke(cr([(-R*.028,R*(ri+.337-.02)),(0,R*(ri+.337)),(R*.028,R*(ri+.337-.02))],0),taper(R*.010,.6))],1,(k+.5)*360/m)) if ri+.337<.915 else None
    g=g.difference(U(*H)); pet=unary_union([Point(0,r1*1.0).buffer(R*.05,24) for _ in(0,)]); sc=[shapely.affinity.rotate(Point(0,r1+R*.012).buffer(r1*math.pi/n/2*1.08,24),k*360/(n*2),origin=(0,0)) for k in range(n*2)]
    return g.difference(Point(0,0).buffer(r1,160).difference(unary_union(sc)))
def burst(R=1.0,n=24,rings=3,seed=0):
    """papercut firework: radiating drops in rings plus sparks"""
    G=[flower((0,0),R*.10,8,depth=.4)]
    for j in range(rings):
        r0=R*(.16+.27*j); L=R*(.20+.035*j); 
        for k in range(n): a=360*(k+.5*(j%2))/n; G.append(drop((r0*math.cos(math.radians(a)),r0*math.sin(math.radians(a))),a,L,R*(.030+.010*j)))
    for k in range(n): a=math.radians(360*(k+.25)/n); G.append(circle((R*math.cos(a),R*math.sin(a)),R*.020,12))
    return U(*G)
def disc(R,seg=160): return Point(0,0).buffer(R,seg//4)
# ------------------------------------------------------------------ goat puppet
class Goat:
    ORDER=[('Fu','fu','fu',-.050),('Fl','fl','Fu',-.045),('Hu','hu','hu',-.050),('Hl','hl','Hu',-.045)]
    def __init__(s,mats,scale=1.0,th=.014):
        """mats: red, dark, leaf, edge. far legs sit behind, near legs and horn in front; gilded paper behind every cut"""
        red,dark,leaf,edge=mats; G=goat(); s.root=link(bpy.data.objects.new('goat',None)); s.root.scale=(scale,)*3; s.j={}
        def part(k,key,parent,loc,y,m,under=None,lift=.55):
            e=link(bpy.data.objects.new('gj_'+k,None)); e.parent=parent; e.location=(loc[0],y,loc[1]); g=cutout(G[key][0],G[key][1:]); o=sheet(g,m,edge,th,'g_'+k,.0004); o.parent=e
            if under and len(G[key])>1: u=sheet(U(G[key][0]).buffer(-.012),leaf,leaf,th*.6,'gu_'+k,.001); u.parent=e; u.location.y=th*1.5
            s.j[k]=e; return e
        r=s.root; b=part('body','body',r,(0,0),0,red,True)
        for K,dy,m in(('F',.075,dark),('f',.040,red)):
            up=part(K+'u','fu',r,(GJ['fu'][0]+(.05 if K=='F' else 0),GJ['fu'][1]),dy,m,True); part(K+'l','fl',up,GJ['fl'],.008,m)
        for K,dy,m in(('H',.075,dark),('h',.040,red)):
            up=part(K+'u','hu',r,(GJ['hu'][0]+(.06 if K=='H' else 0),GJ['hu'][1]),dy,m,True); part(K+'l','hl',up,GJ['hl'],.008,m)
        part('tail','tail',r,(-.60,.30),.02,red,True); hd=part('head','head',r,GJ['head'],-.045,red,True); part('beard','beard',hd,(0,0),.016,red); part('horn2','horn',hd,(.035,.03),.040,leaf); part('ear','ear',hd,(0,0),-.022,red,True); part('horn','horn',hd,(0,0),-.034,leaf)
        s.objs=[s.root]+list(s.j.values())
    def pose(s,P,x=None,z=None,y=None,pitch=0):
        """angles in degrees, counter-clockwise seen from the front"""
        for k,e in s.j.items(): e.rotation_mode='XYZ'; e.rotation_euler=(0,-math.radians(P.get(k,0)),0)
        if x is not None: s.root.location=(x,s.root.location.y if y is None else y,z); s.root.rotation_mode='XYZ'; s.root.rotation_euler=(0,-math.radians(pitch),0)
STAND={}
CROUCH=dict(fu=26,fl=-52,Fu=22,Fl=-46,hu=30,hl=-44,Hu=26,Hl=-40,head=-10,tail=10)
PUSH=dict(fu=66,fl=-92,Fu=52,Fl=-76,hu=-44,hl=26,Hu=-34,Hl=18,head=8,tail=30)
AIR=dict(fu=74,fl=-64,Fu=60,Fl=-58,hu=-52,hl=16,Hu=-42,Hl=8,head=4,tail=36)
REACH=dict(fu=44,fl=-14,Fu=34,Fl=-10,hu=-22,hl=-16,Hu=-12,Hl=-22,head=-8,tail=22)
def mixp(a,b,u): return {k:a.get(k,0)+(b.get(k,0)-a.get(k,0))*u for k in set(a)|set(b)}
def hop(u):
    """0..1 through one hop: crouch, push, air, reach, land -> (pose, travel 0..1, height 0..1, pitch)"""
    if u<.16: return mixp(STAND,CROUCH,smooth(u/.16)),0,0,0
    if u<.30: k=smooth((u-.16)/.14); return mixp(CROUCH,PUSH,k),.10*k,.0+.16*k,16*k
    if u<.80:
        v=(u-.30)/.50; k=.10+.90*v; h=.16*(1-v)+4*v*(1-v)*.92; P=mixp(PUSH,AIR,smooth(v/.35)) if v<.35 else mixp(AIR,REACH,smooth((v-.35)/.65)); return P,k,h,lerp(16,-15,smooth(v))
    k=(u-.80)/.20; return mixp(mixp(REACH,CROUCH,smooth(min(1,k*2.2))),STAND,smooth(clamp(k*1.7-.7))),1,0,-15*(1-smooth(min(1,k*2)))
HOOF=.565
