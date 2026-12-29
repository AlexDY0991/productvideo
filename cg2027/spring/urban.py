"""Urban as a painted miniature, rebuilt after the official picture: four octagonal ducts with a white rim and black louvres, a deck in the middle,
a backrest that flows into two armrests, a stick with a display at the end of each. Nose -Y, deck at DECK. The pilot stands on the deck, back on the backrest, facing -Y."""
DECK=.45
def umat():
    g=lambda n,*a,**k:bpy.data.materials.get(n) or mat(n,*a,**k)
    return dict(w=g('u_white',(.86,.83,.78),0,.30,.5,.06),k=g('u_black',(.030,.024,.038),0,.38,.25,.1),s=g('u_soft',(.022,.018,.028),0,.75),m=g('u_metal',(.62,.58,.56),1,.32),o=g('u_orange',(1,.105,.0),0,.35,.4,.05))
def bevel(o,w=.012,seg=3,ang=32):
    b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(ang); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); n=o.modifiers.new('n','WEIGHTED_NORMAL'); n.keep_sharp=True; return o
def raw_(name,V_,F,m,par=None): me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_],[],F); me.materials.append(m); me.update(); o=link(bpy.data.objects.new(name,me)); o.parent=par; return o
def rbox(name,c,s,m,par,w=.012,rot=(0,0,0)):
    x,y,z=[q/2 for q in s]; V_=[(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; o=raw_(name,V_,F,m,par); o.location=c; o.rotation_euler=[math.radians(q) for q in rot]; return bevel(o,w)
def loft(name,rings,m,par,closed=True,cap=True):
    n=len(rings[0]); V_=[p for r in rings for p in r]; F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(rings)-1) for k in range(n if closed else n-1)]
    if cap: F+=[tuple(range(n))[::-1],tuple((len(rings)-1)*n+k for k in range(n))]
    o=raw_(name,V_,F,m,par); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(40)); return o
def octa(R,z,rot=22.5): return [(R*math.cos(math.radians(rot+45*k)),R*math.sin(math.radians(rot+45*k)),z) for k in range(8)]
def logo_parts():
    from svgpathtools import svg2paths; ps,_=svg2paths('/home/user/productvideo/cg2027/lib/coolfly-logo.svg'); G=[]
    for p in ps:
        subs=[A([(s.point(t).real,-s.point(t).imag) for s in sp for t in ((0,) if s.__class__.__name__=='Line' else np.linspace(0,1,10,endpoint=False))]) for sp in p.continuous_subpaths()]; g=Point(0,0).buffer(0)
        for q in sorted(subs,key=lambda q:-poly(q).area): g=g.symmetric_difference(poly(q))
        G.append(g)
    return G
def logo_on(par,c,w,m1,m2,yaw=0,tilt=0):
    """CoolFly word mark with its orange F, on a face that looks towards -Y"""
    G=logo_parts(); a,b,x,d=unary_union(G).bounds; k=w/(x-a); e=link(bpy.data.objects.new('logo',None)); e.parent=par; e.location=c; e.rotation_euler=(math.radians(tilt),0,math.radians(yaw))
    for i,g in enumerate(G): g=shapely.affinity.scale(shapely.affinity.translate(g,-(a+x)/2,-(b+d)/2),k,k,origin=(0,0)); o=sheet(g,m2 if i==len(G)-1 and m2 else m1,m2 if i==len(G)-1 and m2 else m1,.004,'lg',.0002); o.parent=e
    return e
class UrbanToy(Craft):
    def __init__(s,led_=True):
        M=umat(); s.root=link(bpy.data.objects.new('URBAN2',None)); s.root.rotation_mode='XYZ'; s.smear=[]; s.props=[]; r=s.root; D=.685; R=.715; Z0,Z1=.145,.315
        for sx,sy in((1,-1),(-1,-1),(1,1),(-1,1)):
            d=link(bpy.data.objects.new('duct',None)); d.parent=r; d.location=(sx*D,sy*D,0); 
            rim=loft('u_rim',[octa(R-.035,Z0+.01),octa(R-.010,Z0),octa(R,Z0+.012),octa(R,Z1-.010),octa(R-.008,Z1),octa(R-.030,Z1),octa(R-.036,Z1-.012),octa(R-.036,Z0+.01)],M['w'],d,cap=False); bevel(rim,.016,3,20)
            # roof: a low faceted hip under parallel louvres that follow it
            yaw=math.radians(45 if sx*sy<0 else -45); u=V((math.cos(yaw),math.sin(yaw),0)); w=V((-u.y,u.x,0)); O=Polygon([p[:2] for p in octa(R-.034,0)])
            def roof(x,y): a=max(abs(x*math.cos(math.radians(k*45))+y*math.sin(math.radians(k*45))) for k in range(4))/((R-.034)*math.cos(math.pi/8)); inw=-(x*sx+y*sy)/(math.sqrt(2)*R); return Z1-.012+.105*min(1,(1-a)*2.1)*(.80+.30*inw)
            loft('roof',[[(x*k,y*k,roof(x*k,y*k)-.022) for x,y,_ in octa(R-.034,0)] for k in(1,.85,.7,.52,.3,.02)],M['s'],d,cap=False); n=21; V_=[];F=[]
            for i in range(n):
                t=-1+2*(i+.5)/n; c0=w*t*(R-.05); from shapely.geometry import LineString; L_=LineString([(c0+u*q)[:2] for q in(-1.2,1.2)]).intersection(O.buffer(-.006))
                if L_.is_empty: continue
                P_=[L_.interpolate(q,normalized=True) for q in np.linspace(0,1,15)]; b=len(V_); hw=.027
                for p in P_:
                    z=roof(p.x,p.y); a_,b_=(p.x-w.x*hw,p.y-w.y*hw),(p.x+w.x*hw,p.y+w.y*hw); V_+=[(*a_,z-.014),(*b_,z+.020),(*b_,z+.028),(*a_,z-.006)]
                for q in range(14):
                    for k in range(4): F.append((b+q*4+k,b+q*4+(k+1)%4,b+q*4+4+(k+1)%4,b+q*4+4+k))
                F+=[(b,b+1,b+2,b+3),(b+59,b+58,b+57,b+56)]
            o=raw_('louvre',V_,F,M['k'],d); o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
            e=link(bpy.data.objects.new('prop_u',None)); e.parent=r; e.location=(sx*D,sy*D,.20); s.smear.append(s._smear(e)); s.smear[-1].scale=(s.smear[-1].scale[0]*.84,s.smear[-1].scale[1]*.84,1); hub=loft('hub',[[(.055*math.cos(a),.055*math.sin(a),z) for a in np.linspace(0,2*math.pi,24,endpoint=False)] for z in(.15,.27)],M['k'],d)
            for a in(0,90): b_=rbox('strut',(0,0,.165),(1.24,.030,.020),M['k'],d,.004,(0,0,a+45))
            f_=-90 ; g=R*math.cos(math.pi/8)+.0035
            if sy<0: logo_on(d,(0,-g,(Z0+Z1)/2),.36,M['k'],M['o'])
            if led_: x_=(R*math.cos(math.pi/8)+.001); q=rbox('led',(sx*x_*math.cos(math.radians(45)),sy*x_*math.sin(math.radians(45)),Z1-.028),(.12,.006,.014),led_mat((.05,1,.12) if sy>0 else (1,.42,.10)),d,.002,(0,0,45 if sx*sy<0 else -45))
        # deck, belly, skids
        bevel(loft('belly',[[(x*k,y*k2,z) for x,y in((-.24,-.24),(.24,-.24),(.24,.24),(-.24,.24))] for k,k2,z in((.7,.7,.09),(1,1,.15),(1.05,1.05,.36),(1.12,1.12,DECK-.030))],M['k'],r),.012); rbox('deck',(0,-.02,DECK-.014),(.60,.56,.026),M['m'],r,.008); rbox('grip',(0,-.05,DECK+.001),(.46,.42,.008),M['s'],r,.003)
        for sx in(-1,1):
            o=loft('skid',[[(sx*.20+a,y,z+b) for a,b in((-.014,-.012),(.014,-.012),(.014,.012),(-.014,.012))] for y,z in((-.52,.045),(-.44,.016),(.44,.016),(.52,.045))],M['k'],r); 
            for y in(-.22,.22): rbox('leg',(sx*.20,y,.055),(.026,.05,.10),M['k'],r,.006)
            for y in(-.10,.02): rbox('bind',(sx*.15,y,DECK+.020),(.15,.030,.030),M['k'],r,.010)
        # backrest: white shell behind, soft black face in front, widening into the armrests
        n=40; sup=lambda a,p=.42:(math.copysign(abs(math.cos(a))**p,math.cos(a)),math.copysign(abs(math.sin(a))**p,math.sin(a))); AN=np.linspace(0,2*math.pi,n,endpoint=False)
        prof=((DECK-.02,.205,.058,.350),(DECK+.05,.200,.056,.350),(.85,.198,.054,.350),(1.08,.205,.055,.352),(1.20,.232,.060,.352),(1.29,.262,.062,.350),(1.345,.262,.050,.350),(1.36,.235,.030,.350)); loft('shell',[[(hw*sup(a)[0],cy+hd*sup(a,.6)[1],z) for a in AN] for z,hw,hd,cy in prof],M['w'],r)
        prof=((DECK,.172,.030,.306),(.60,.176,.034,.302),(.85,.176,.036,.298),(1.08,.182,.038,.296),(1.20,.200,.040,.292),(1.28,.205,.036,.294),(1.30,.180,.018,.300)); loft('cushion',[[(hw*sup(a)[0],cy+hd*sup(a,.6)[1],z) for a in AN] for z,hw,hd,cy in prof],M['s'],r)
        for sx in(-1,1):
            C_=cr3([(sx*.13,.375,1.285),(sx*.255,.325,1.270),(sx*.325,.18,1.225),(sx*.335,.00,1.205),(sx*.322,-.16,1.205),(sx*.300,-.275,1.210)],40); T_=np.gradient(C_,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); q=np.linspace(0,1,40); K=np.minimum(1,np.sqrt(np.clip((1-q)/.05,0,1))*.35+.65); RG=[]; RK=[]
            for c,t,h_,k in zip(C_,T_,.078-.020*q,K): side=np.cross(t,[0,0,1.]); side/=np.linalg.norm(side); up_=A([0,0,1.]); RG.append([tuple(c+side*.052*k*sup(a,.55)[0]+up_*h_*k*sup(a,.55)[1]) for a in np.linspace(0,2*math.pi,28,endpoint=False)]); RK.append([tuple(c+up_*(h_*k*1.02)+side*.036*k*sup(a,.6)[0]+up_*.010*sup(a,.6)[1]) for a in np.linspace(0,2*math.pi,20,endpoint=False)])
            loft('arm',RG,M['w'],r); loft('pad',RK[4:-3],M['s'],r)
            top=V((sx*.298,-.235,1.265)); add=lambda P_,rr,m,nm='stick':loft(nm,[[tuple(p) for p in ring_] for ring_ in _tube(P_,rr)],m,r)
            add([top+V((0,0,-.02)),top+V((0,-.008,.05)),top+V((0,-.020,.115))],[.021,.019,.024],M['s']); rbox('grip2',tuple(top+V((0,-.026,.145))),(.034,.034,.050),M['k'],r,.010)
            s_=rbox('disp',tuple(top+V((0,-.045,.215))),(.150,.020,.092),M['k'],r,.009,(-14,0,0)); logo_on(r,tuple(top+V((0,-.0575,.2145))),.085,M['w'],None,0,-14)
        for sx in(-1,1): o=link(bpy.data.objects.new('knee',bpy.data.meshes.new_from_object(ico(.045)))); o.data.materials.clear(); o.data.materials.append(M['s']); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.parent=r; o.location=(sx*.042,.150,.70); o.scale=(1.15,.8,.8)
        rbox('kneebar',(0,.225,.70),(.030,.14,.030),M['s'],r,.008)
def ico(R):
    if 'ico_' not in bpy.data.objects: V_,F=ball((0,0,0),R,24,16); me=bpy.data.meshes.new('ico_'); me.from_pydata(V_,[],F); bpy.data.objects.new('ico_',me)
    return bpy.data.objects['ico_']
def led_mat(c): n=f'uled{c}'; return bpy.data.materials.get(n) or emission(n,c,7)
def _tube(P_,rr,n=18):
    C_=cr3(P_,12); r_=np.interp(np.linspace(0,1,12),np.linspace(0,1,len(rr)),rr); V_,F=tube(C_,r_,n); return [V_[i*n:(i+1)*n] for i in range(12)]
def ON_URBAN(**k):
    """standing in the middle of the deck: back flat on the backrest, front hooves on the two sticks, looking ahead (-Y)"""
    P=dict(hip=(0,.075,.975),pit=91,bend=-3,nk=-72,head=(0,0,0),fL=(.285,-.245,1.375),fR=(-.285,-.245,1.375),ff=(-8,-8),fk=(1.0,.25,-.7),hL=(.150,-.045,DECK+.006),hR=(-.150,-.045,DECK+.006),hf=0,hk=(.25,-1,0),tail=(-35,0),sc=wave(0,.3,lift=2.2)); P.update(k); return P
