"""New Year props for the second Spring film: gate, couplets, paper houses, garlands, drums, firecrackers, plum blossom, a paper dragon, and how a goat behaves when it is happy."""
Q=lambda n,f:bpy.data.materials.get(n) or f()
def fmats():
    mm=more_mats(mats()); P=lambda n,*a,**k:mm.__setitem__(n,Q('f_'+n,lambda:paper('f_'+n,*a,**k)))
    P('verm',(.74,.028,.012),(.46,.010,.010),(-1,2),trans=.12); P('cream',(.95,.84,.66),(.88,.62,.36),(0,2.4),trans=.12); P('jade',(.10,.56,.40),(.025,.27,.23),(-.2,1.0),trans=.10); P('jaded',(.022,.21,.18),(.012,.12,.11),(-.2,1),trans=.1); P('pillar',(.66,.020,.012),trans=0,rough=.45); P('fu',(.80,.022,.010),trans=.05); P('pink',(.95,.24,.25),trans=.25); P('rose',(.86,.06,.075),trans=.2); P('bark',(.085,.028,.022),trans=0); P('snow',(.96,.92,.90),(.90,.66,.52),(-.3,.3),trans=.1)
    mm['lac']=Q('f_lac',lambda:mat('f_lac',(.62,.012,.008),0,.22,.6,.05)); mm['skin']=Q('f_skin',lambda:paper('f_skin',(.93,.80,.58),trans=0,rough=.6,fib=.5)); mm['silk']=Q('f_silk',lambda:mat('f_silk',(.80,.012,.010),0,.42,0)); mm['wood']=Q('f_wood',lambda:mat('f_wood',(.62,.30,.10),0,.5)); mm['lit']=Q('f_lit',lambda:emission('f_lit',(1,.50,.13),3.0)); mm['flash']=Q('f_flash',lambda:emission('f_flash',(1,.66,.26),9.0)); fmats.last=mm; return mm
def grp(loc=(0,0,0),yaw=0,par=None,s=1): e=link(bpy.data.objects.new('grp',None)); e.location=loc; e.rotation_euler=(0,0,math.radians(yaw)); e.scale=(s,)*3; e.parent=par; return e
def put(g,m,e,th,par,loc=(0,0,0),name='sh',simp=.0008): o=sheet(g,m,e,th,name,simp); o.parent=par; o.location=loc; return o
def lathe(name,prof,mats_,par,loc=(0,0,0),n=64,idx=None):
    V_=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in prof for i in range(n)]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata(V_,[],F)
    for m in mats_: me.materials.append(m)
    if idx: me.polygons.foreach_set('material_index',[idx[j] for j in range(len(prof)-1) for _ in range(n)])
    me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); me.set_sharp_from_angle(angle=math.radians(35)); o=link(bpy.data.objects.new(name,me)); o.parent=par; o.location=loc; return o
def inst(me,par,loc=(0,0,0),rot=(0,0,0),s=1): o=link(bpy.data.objects.new(me.name,me)); o.parent=par; o.location=loc; o.rotation_euler=[math.radians(q) for q in rot]; o.scale=(s,)*3 if np.isscalar(s) else s; return o
def mesh_(name,make):
    if name not in bpy.data.meshes: V_,F,m=make(); me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_],[],F); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update()
    return bpy.data.meshes[name]
# ------------------------------------------------------------------ words on red paper
def fu(mm,par,loc,R=.7,rot=0,th=.02):
    """a red diamond with a gold edge and the character fu"""
    g=grp(loc,0,par); g.rotation_euler.y=math.radians(rot); d=lambda r:Polygon([(0,r),(r,0),(0,-r),(-r,0)]); put(d(R),mm['fu'],mm['gold'],th,g); put(d(R*.93).difference(d(R*.885)),mm['leaf'],mm['leaf'],.006,g,(0,-th/2-.004,0)); put(glyphs('福','MaShanZheng-Regular',R*1.05),mm['leaf'],mm['gold'],.014,g,(0,-th/2-.008,0)); return g
def couplet(mm,par,loc,txt,w=.42,ch=.40,rows=True):
    """one line of a couplet; rows=False sets the horizontal scroll above the door"""
    n=len(txt); L=n*ch+.26; g=grp(loc,0,par); b=box(-w/2,-L,w/2,0) if rows else box(-L/2,-w/2,L/2,w/2); put(b,mm['fu'],mm['gold'],.018,g); put(b.buffer(-.030).difference(b.buffer(-.045)),mm['leaf'],mm['leaf'],.005,g,(0,-.012,0))
    for i,c in enumerate(txt): put(glyphs(c,'MaShanZheng-Regular',ch*.86),mm['leaf'],mm['gold'],.010,g,(0,-.016,-(.13+ch*(i+.5))) if rows else ((i-(n-1)/2)*ch,-.016,0))
    return g
# ------------------------------------------------------------------ architecture
def roofgeo(w,h,lift=.30,over=.30,n=70):
    """front view of a tiled roof: concave slope, eaves that turn up at the corners"""
    W=w/2+over; u=np.linspace(-1,1,n); top=.60*W; eave=lift*np.abs(u)**4.2; low=np.stack([u*W*(1+.03*np.abs(u)**6),eave],1); up=[(top+(W-top)*(1-t)**1.7*1.0 if t<1 else top,lift+(h-lift)*t) for t in np.linspace(.0,1,24)]; up=[(x,lift*(1-t)**3+(h)*t**1.15) for (x,_),t in zip(up,np.linspace(0,1,24))]
    G=Polygon(np.concatenate([low,A(up),A([(-x,z) for x,z in up[::-1]])])).buffer(0); H=[]; m=int(W*2/.105)
    for i in range(m+1):
        t=-1+2*i/m; x0=t*W*.97; x1=t*top*.97; z0=lift*abs(t)**4.2+.075; H.append(stroke(A([(lerp(x1,x0,q**.62),lerp(h-.05,z0,q)) for q in np.linspace(0,1,14)]),taper(.026,.35)))
    return G.difference(U(*H)),W,top
def house(mm,w=3.2,h=1.7,rh=.85,loc=(0,0,0),yaw=0,s=1,wall='cream',lan=2,signs=None,seed=0):
    g=grp(loc,yaw,None,s); H=[]; n=3 if w>2.6 else 2; bw=(w-.36)/n; r=random.Random(seed)
    for i in range(n):      # lattice windows and one door
        cx=-w/2+.18+bw*(i+.5); door=i==n//2 and n==3; a,b,c,d=cx-bw*.36,(.05 if door else .52),cx+bw*.36,h-.26; k=4; F_=box(a,b,c,d); bars=[box(a,b+(d-b)*q/k-.012,c,b+(d-b)*q/k+.012) for q in range(1,k)]+[box(a+(c-a)*q/3-.012,b,a+(c-a)*q/3+.012,d) for q in(1,2)]+[Point(cx,(b+d)/2).buffer((c-a)*.27,24).difference(Point(cx,(b+d)/2).buffer((c-a)*.27-.026,24))]; H.append(F_.difference(unary_union(bars)))
    put(box(-w/2,0,w/2,h+.25).difference(unary_union(H)),mm[wall],mm['gold'],.03,g); put(box(-w/2+.05,.03,w/2-.05,h-.1),mm['lit'],mm['lit'],.01,g,(0,.10,0))
    for i in range(n+1): put(box(-.055,0,.055,h+.1),mm['pillar'],mm['pillar'],.10,g,(-w/2+.09+(w-.18)*i/n,-.07,0))
    put(box(-w/2-.05,h-.15,w/2+.05,h+.04),mm['pillar'],mm['gold'],.05,g,(0,-.12,0)); put(box(-w/2-.14,-.10,w/2+.14,.03),mm['snow'],mm['gold'],.44,g,(0,-.12,0))
    R_,W,top=roofgeo(w,rh); put(R_,mm['jade'],mm['gold'],.035,g,(0,-.36,h-.02)); put(U(*[circle((-W*.95+W*1.9*i/(int(W*2/.13)),.02+.30*abs(-.95+1.9*i/int(W*2/.13))**4.2),.050,16) for i in range(int(W*2/.13)+1)]),mm['jaded'],mm['gold'],.03,g,(0,-.39,h-.02))
    rg=box(-top*1.03,0,top*1.03,.12).buffer(.02); hk=[poly(stroke(spiral((sx*top*1.0,.20),.13,.02,-90 if sx>0 else 270,270 if sx>0 else -90,40),fade(.10,.03))) for sx in(-1,1)]; put(unary_union([rg]+hk),mm['jaded'],mm['gold'],.07,g,(0,-.36,h+rh-.06))
    for i in range(lan): o=lantern(.15); o.parent=g; o.location=((-1)**i*(w/2-.02),-.62,h-.24)
    if signs: couplet(mm,g,(-bw*.5-.02,-.135,h-.22),signs[0],.17,.165); couplet(mm,g,(bw*.5+.02,-.135,h-.22),signs[1],.17,.165)
    return g
def garland(mm,p0,p1,n=6,sag=.5,R=.20,N=0,seed=0,flags=False):
    """lanterns on a rope that sways"""
    p0,p1=V(p0),V(p1); at=lambda u:p0.lerp(p1,u)+V((0,0,-sag*4*u*(1-u))); V_,F=tube([tuple(at(u)) for u in np.linspace(0,1,40)],np.full(40,.012),8); me=bpy.data.meshes.new('rope'); me.from_pydata([tuple(v) for v in V_],[],F); me.materials.append(mm['gold']); link(bpy.data.objects.new('rope',me)); O=[]
    for i in range(n):
        o=lantern(R*(1+.12*math.sin(i*2.3+seed))); o.location=at((i+.5)/n)-V((0,0,R*1.12)); o.rotation_euler=(0,0,i*1.3); O.append(o)
    if N:
        def fn(f):
            for i,o in enumerate(O): o.rotation_euler=(math.radians(5*math.sin(f*.17+i+seed)),math.radians(7*math.sin(f*.20+i*1.4+seed)),i*1.3)
        animate(1,N,fn,O)
    return O
def plum(mm,loc,L=2.6,ang=30,seed=0,y=0,dens=1.0,R=.085):
    """a blossoming branch, pink and red"""
    r=random.Random(seed); g=grp(loc); T=[]; B=[]
    def br(p,a,l,w,d):
        q=[p]; 
        for k in range(7): a+=r.uniform(-15,15); p=(p[0]+l/7*math.cos(math.radians(a)),p[1]+l/7*math.sin(math.radians(a))); q.append(p); (B.append(p) if d>0 or k>3 else None)
        T.append(stroke(cr(q,False,5),fade(w,w*.42)))
        if d<3:
            for k in range(3 if d<2 else 2): i=r.randint(2,6); br(q[i],a+r.choice([-1,1])*r.uniform(28,58),l*r.uniform(.42,.62),w*.55,d+1)
    br((0,0),ang,L,.10*L/2.6,0); put(unary_union([poly(t) for t in T]),mm['bark'],mm['bark'],.05,g)
    def fl():
        V_=[(0,-.10,0)]; F=[]; n=60; P=[flower((0,0),k,5,depth=.34) for k in(.35,.75,1.0)]; d=(-.02,-.10,-.30); m=len(P[0])
        for q,z in zip(P,d): V_+=[(x,z,y_) for x,y_ in q]
        F=[(0,1+i,1+(i+1)%m) for i in range(m)]+[(1+j*m+i,1+(j+1)*m+i,1+(j+1)*m+(i+1)%m,1+j*m+(i+1)%m) for j in range(2) for i in range(m)]; return V_,F
    for c in('pink','rose'): mesh_('blos_'+c,lambda:(*fl(),mm[c]))
    ct=mesh_('blosc',lambda:(*ball((0,-.12,0),(.16,.10,.16),10,6),mm['goldp']))
    for p in B:
        if r.random()>dens*.8: continue
        s=R*r.uniform(.75,1.35); w=(r.uniform(-35,35),r.uniform(0,72),r.uniform(-40,40)); q=(p[0]+r.uniform(-.05,.05),r.uniform(-.10,.03),p[1]+r.uniform(-.05,.05)); o=inst(bpy.data.meshes['blos_'+r.choice(['pink','rose','rose'])],g,q,(w[0],w[1],w[2]),s); inst(ct,o)
    return g
# ------------------------------------------------------------------ drum
def drum(mm,loc,R=.62,H=.72,par=None):
    """red lacquer drum, skin up, two rows of gold studs, a cut-gold cloud band"""
    g=grp(loc,0,par); pr=[(0,H),(R*.90,H),(R*.955,H-.008),(R*.985,H-.035),(R*1.0,H-.085)]+[(R*(1.0+.16*math.sin(math.pi*t)),lerp(H-.09,.09,t)) for t in np.linspace(0,1,15)]+[(R*1.0,.085),(R*.95,.0),(0,0)]; lathe('drum',pr,[mm['skin'],mm['lac'],mm['gold']],g,idx=[0,0,0,2]+[1]*16+[2,2]); st=mesh_('stud',lambda:(*ball((0,0,0),(1,1,1),12,8),mm['gold']))
    for z in(H-.135,.135):
        for k in range(28): a=2*math.pi*k/28; rr=R*(1+.16*math.sin(math.pi*(H-.09-z)/(H-.18)))+.004; inst(st,g,(rr*math.cos(a),rr*math.sin(a),z),s=.020)
    for k in range(8):      # gilded cloud scrolls laid on the belly
        a=math.radians(22.5+45*k); geo=U(stroke(spiral((-.075,0),.085,.016,60,-330,44),taper(.026,.45)),stroke(spiral((.075,0),.085,.016,120,510,44),taper(.026,.45)),stroke(cr([(-.19,-.085),(-.05,-.105),(.06,-.095),(.19,-.080)],0),taper(.020,.6))); s_=R/.62; o=put(shapely.affinity.scale(geo,s_*1.05,s_*1.25,origin=(0,0)),mm['leaf'],mm['gold'],.014,g,(R*1.165*math.cos(a),R*1.165*math.sin(a),H*.5)); o.rotation_euler.z=a+math.pi/2
    return g
def sticks(goat,mm):
    """drum sticks with red silk, held in the front hooves"""
    for S_,q in(('L',1),('R',-1)):
        x=q*.115; V_,F=tube([(x,-.20+t*-.30,.030+t*.05) for t in np.linspace(-.25,1,8)],np.array([.014]*7+[.017]),10); o=skin_mesh('g_st',V_,F,{'ff'+S_:1},mm['ivory']); o2=skin_mesh('g_sb',*ball((x,-.505,.081),(.030,.034,.030),14,10),{'ff'+S_:1},mm['fu'])
        W_=[]; 
        for k in range(10): t=k/9; W_+=[(x+q*.02+.05*math.sin(t*4+q),-.13+.05*t,.02-.34*t),(x+q*.02+.05*math.sin(t*4+q)+.085*(1-.2*t),-.10+.09*t,.03-.34*t)]
        o3=skin_mesh('g_si',W_,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(9)],{'ff'+S_:1},mm['silk'])
        for o_ in(o,o2,o3): o_.parent=goat.o; md=o_.modifiers.new('a','ARMATURE'); md.object=goat.o
# ------------------------------------------------------------------ firecrackers
def crackers(mm,N,x,y,z,n=26,t0=0,rate=1.0,seed=0,sw=.05,floor=None,R=.045,sh=5):
    """a string of firecrackers that burns from the bottom up: each one flashes, bursts, throws red paper"""
    r=random.Random(seed); g=grp((x,y,z)); cm=mesh_('crk',lambda:(*[(lambda a:(a[0],a[1]))(tube([(0,0,-.5),(0,0,-.499),(0,0,.499),(0,0,.5)],np.array([.0,.20,.20,.0]),16))][0],mm['lac'])); cg=mesh_('crg',lambda:(*tube([(0,0,.36),(0,0,.361),(0,0,.44),(0,0,.441)],np.array([.0,.215,.215,.0]),16),mm['gold'])); st=mesh_('spk',lambda:(lambda P_:([(p,0,q) for p,q in P_]+[(0,-.12,0)],[(i,(i+1)%len(P_),len(P_)) for i in range(len(P_))],mm['flash']))([( (1 if i%2==0 else .34)*math.cos(math.pi*i/9),(1 if i%2==0 else .34)*math.sin(math.pi*i/9)) for i in range(18)])); fk=mesh_('shr',lambda:([(-.5,0,-.35),(.5,0,-.35),(.5,.25,.35),(-.5,.25,.35)],[(0,1,2,3)],mm['fu'])); step=R*1.35; LEN=n*step/2
    V_,F=tube([(0,0,0),(0,0,-LEN*.5),(0,0,-LEN-.02)],np.full(3,.007),6); me=bpy.data.meshes.new('fus'); me.from_pydata([tuple(v) for v in V_],[],F); me.materials.append(mm['gold']); inst(me,g); K=[]
    for i in range(n):
        lv=i//2; sd=1 if i%2 else -1; p=V((sd*R*1.45,(-1)**lv*.012,-(lv+.5)*step)); o=inst(cm,g,p,(0,sd*52,0),(R*2.0,R*2.0,R*4.2)); inst(cg,o); te=t0+(n-1-i)*rate+r.uniform(-.6,.6); K.append((o,p,te)); 
        if te>N+1: continue
        keyval(o,'hide_render',[(0,False),(max(1,int(te)),te<=1)]); const(o); fl=inst(st,None,(x+p.x+r.uniform(-.05,.05),y-.08,z+p.z),(0,r.uniform(0,40),0),.001)
        for c in bpy.data.objects: pass
        for a_,b_ in((-1,.001),(0,1),(1.6,1.25),(3.2,.001)): f_=te+a_; fl.scale=(max(.001,b_*R*r.uniform(3.4,5.2)),)*3; fl.keyframe_insert('scale',frame=f_)
        linear(fl)
        for k in range(sh):
            s=inst(fk,None,(0,0,0),s=.001); v=V((r.gauss(0,1.5),r.uniform(-2.0,.5),r.uniform(.3,2.7))); q=V((x,y,z))+p; rv=[r.uniform(-9,9) for _ in range(3)]; sz=R*r.uniform(.5,1.2); T_=int(te)+1
            for f in range(max(0,T_-1),N+2,2):
                t=max(0,(f-te)/24); dr=1-math.exp(-2.6*t); q_=q+V((v.x*dr/2.6,v.y*dr/2.6,v.z*dr/2.6-1.5*max(0,t-.10)**1.25)); 
                if floor is not None: q_.z=max(q_.z,floor+.01)
                s.location=q_; s.rotation_euler=[w*t for w in rv]; s.scale=(sz if f>=te else .001,)*3; s.keyframe_insert('location',frame=f); s.keyframe_insert('rotation_euler',frame=f); s.keyframe_insert('scale',frame=f)
            linear(s)
    def fn(f): g.rotation_euler=(math.radians(3*math.sin(f*.9+seed)),math.radians(5*sw/.05*math.sin(f*.31+seed)),0)
    animate(1,N,fn,[g])
    for o,p,te in K:      # children of a burnt cracker vanish with it
        for c in o.children: c.hide_render=False; keyval(c,'hide_render',[(0,False),(max(1,int(te)),te<=1)]) if te<=N+1 else None; const(c) if te<=N+1 else None
    return g
def smoke(mm,N,L,col=(1,.80,.62),seed=0):
    """paper puffs of smoke: small clouds that swell and drift"""
    m=Q('f_smoke',lambda:paper('f_smoke',(.99,.93,.86),(.97,.74,.60),(-.1,.5),trans=.35)); r=random.Random(seed)
    for i,(x,y,z,w,t0) in enumerate(L):
        o=sheet(cloud(w,seed+i),m,mm['gold'],.012,'smk',.002)
        def fn(f,o=o,x=x,y=y,z=z,t0=t0,k=r.uniform(-1,1)): t=(f-t0)/24; s=max(.001,back(prog(f,t0,t0+10),1.3)*(1+.18*max(0,t))) ; o.scale=(s,1,s); o.location=(x+.35*k*max(0,t),y,z+.40*max(0,t)); o.rotation_euler=(0,math.radians(6*k*t),0)
        animate(1,N,fn,[o])
def confetti(mm,n,N,box_,seed=0,size=(.035,.085),fall=.9,wind=.2,cols=('leaf','fu','leaf','pink','goldp')):
    for i,c in enumerate(cols): flakes(max(1,n//len(cols)),N,box_,mm[c],seed+i*13,size,fall,wind)
def scatter(mm,n,x0,x1,y0,y1,z,seed=0,s=(.03,.07)):
    """red paper on the ground"""
    r=random.Random(seed); fk=[mesh_('shr'+c,lambda:([(-.5,-.35,0),(.5,-.35,.10),(.5,.35,0),(-.5,.35,.08)],[(0,1,2,3)],mm[c])) for c in('fu','fu','leaf')]
    for i in range(n): inst(r.choice(fk),None,(r.uniform(x0,x1),r.uniform(y0,y1),z+.012),(r.uniform(-20,20),r.uniform(-20,20),r.uniform(0,360)),r.uniform(*s))
# ------------------------------------------------------------------ dragon
def dmesh(name,f,lo,hi,h,m):
    lo,hi=A(lo),A(hi); n=np.ceil((hi-lo)/h).astype(int); g=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1); d=f(g); v,t,_,_=measure.marching_cubes(d.astype('f4'),0,spacing=(h,)*3); v=v+lo; a_,b_,c_=v[t[:,0]],v[t[:,1]],v[t[:,2]]; n_=np.cross(b_-a_,c_-a_); n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-12; t=t if np.median(f(((a_+b_+c_)/3+n_*h)[::20]))>0 else t[:,::-1]
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],[tuple(int(i) for i in q) for q in t]); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.update(); return me
class Dragon:
    """papier-mache head, body of pleated silk hoops; the whole thing follows a path. head space: looks towards -Y, about 1.5 m long"""
    def __init__(s,mm,n=46,R=.34,gap=.235):
        s.n,s.R,s.gap=n,R,gap; s.head=grp(); H=s.head; q_=lambda q:(lambda o:o)(q); red=Q('d_red',lambda:paper('d_red',(.98,.50,.050),trans=.08,rough=.46,sheen=.4)); jd=Q('d_jade',lambda:paper('d_jade',(.05,.50,.36),trans=.08,rough=.5)); wht=Q('d_wht',lambda:mat('d_wht',(.95,.90,.80),0,.35)); fur=Q('d_fur',lambda:paper('d_fur',(.98,.86,.62),trans=.3)); hot=Q('d_hot',lambda:paper('d_hot',(.86,.020,.012),trans=.2)); s.jaw=grp(par=H,loc=(0,-.10,-.10)); sm=lambda a,b,k=.10:smin(a,b,k)
        up=lambda p:sm(sm(sm(sm(ell(p,(0,.02,.10),(.33,.36,.30)),cone(p,(0,-.10,.06),(0,-.72,.03),.235,.185),.16),ell(p,(0,-.80,.10),(.205,.135,.125)),.10),np.minimum(ell(p,(.155,-.12,.335),(.125,.150,.095)),ell(p,(-.155,-.12,.335),(.125,.150,.095))),.07),np.minimum(ell(p,(.115,-.86,.175),(.070,.075,.060)),ell(p,(-.115,-.86,.175),(.070,.075,.060))),.045)
        inst(dmesh('d_up',lambda p:np.maximum(up(p),-(p[...,2]+.105)),(-.45,-1.0,-.2),(.45,.45,.55),.017,red),H); lo=lambda p:sm(cone(p,(0,.05,-.06),(0,-.60,-.06),.200,.150),ell(p,(0,-.62,-.05),(.17,.13,.10)),.08); inst(dmesh('d_lo',lambda p:np.maximum(lo(p),p[...,2]+.045),(-.35,-.85,-.35),(.35,.35,.1),.017,red),s.jaw,(0,.10,.02))
        inst(mesh_('d_tong',lambda:(*ball((0,-.36,-.035),(.095,.30,.035),20,14),Q('g_tongue',lambda:mat('g_tongue',(.90,.26,.24),0,.42)))),s.jaw,(0,.06,.02))
        for q in(1,-1):
            for i in range(5): inst(mesh_('d_tooth',lambda:(*tube([(0,0,0),(0,0,-.5),(0,0,-1)],np.array([.30,.24,.02]),10),wht)),H,(q*(.165-.012*i),-.30-.115*i,-.100),(0,0,0),(.085 if i==4 else .055,)*2+(.13 if i==4 else .065,)); 
            for i in range(4): inst(bpy.data.meshes['d_tooth'],s.jaw,(q*(.145-.012*i),-.22-.115*i,-.020),(180,0,0),(.045,.045,.06))
            e=mesh_('d_eye',lambda:(*ball((0,0,0),1,28,20),eyemat()))
            if 'col' not in e.color_attributes:
                w=A([v.co[:] for v in e.vertices]); an=np.degrees(np.arccos(np.clip(-w[:,1],-1,1))); C_=np.where((an<24)[:,None],A([.004,.003,.003]),np.where((an<46)[:,None],A([.95,.42,.03]),np.where((an<51)[:,None],A([.03,.012,.006]),A([.95,.90,.84])))); t_=bpy.data.objects.new('t_',e); setcol(t_,C_)
            inst(e,H,(q*.165,-.215,.330),(6,0,q*16),.098); inst(mesh_('d_brow',lambda:(*tube([(0,0,0),(.09,.02,.075),(.20,.09,.10),(.30,.20,.17)],np.array([.032,.042,.034,.006]),12),mm['gold'])),H,(q*.07,-.27,.385),(0,0,0),(q,1,1)); 
            inst(mesh_('d_horn',lambda:(*tube(cr3([(0,0,0),(.06,.16,.16),(.10,.36,.24),(.20,.52,.40)],24),np.linspace(.050,.012,24)*(1+.10*np.abs(np.sin(np.linspace(0,30,24)))),14),mm['gold'])),H,(q*.12,.08,.36),(0,0,0),(q,1,1)); inst(mesh_('d_horn2',lambda:(*tube(cr3([(.075,.24,.19),(.17,.26,.27),(.26,.32,.33)],10),np.linspace(.030,.008,10),12),mm['gold'])),H,(q*.12,.08,.36),(0,0,0),(q,1,1))
            inst(mesh_('d_nos',lambda:(*ball((0,0,0),1,14,10),Q('g_dark',lambda:mat('g_dark',(.03,.014,.012),0,.45)))),H,(q*.105,-.925,.170),(0,0,0),(.026,.018,.022)); inst(mesh_('d_ear',lambda:([(0,0,0),(.16,.05,.07),(.36,.20,.05),(.18,.10,-.06)],[(0,1,2,3)],jd)),H,(q*.27,.10,.20),(0,0,0),(q,1,1))
            s.wh=getattr(s,'wh',[])+[inst(mesh_('d_whis',lambda:(*tube(cr3([(0,0,0),(.12,-.16,.10),(.34,-.10,.22),(.56,.08,.12),(.78,.20,.24)],40),np.linspace(.020,.005,40),10),mm['gold'])),H,(q*.17,-.82,.10),(0,0,0),(q,1,1))]
        fl=lambda L_,w:poly(stroke(cr([(0,0),(L_*.3,w*.55),(L_*.65,-w*.25),(L_,w*.5)],0),lambda u:w*(1-u)**.8+.004)); s.mane=[]
        for k in range(26):      # mane: flames of paper round the neck, two rows
            a=math.radians(-150+300*k/25); rr=.30 if k%2 else .25; o=put(fl(.50 if k%2 else .40,.13),hot if k%2 else fur,mm['gold'],.008,H,(rr*math.sin(a)*1.05,.20+.07*(k%2),.06+rr*math.cos(a))); o.rotation_euler=(0,-(math.pi/2-a),math.radians(0)); d=V((math.sin(a),0,math.cos(a))); X=(d*.55+V((0,1,0))*.84).normalized(); Z=V((0,1,0)).cross(X); Z=Z if Z.length>.01 else V((0,0,1)); Z.normalize(); Y=Z.cross(X); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Matrix((X,Y,Z)).transposed().to_quaternion(); s.mane.append(o)
        for k in range(7): a=(k-3)*.10; o=put(fl(.42,.09),fur,mm['gold'],.008,s.jaw,(a*.9,-.38+.55*abs(a),-.16)); o.rotation_euler=(0,math.radians(82+a*60),math.radians(90)) 
        # body
        def hoop(R1,L_):
            V_=[];F=[];M_=[]; nu=48; pr=[(R1*(1+.10*math.sin(math.pi*t)-.03*(k_%2)),(t-.5)*L_) for k_,t in enumerate(np.linspace(0,1,9))]
            for r_,y in pr: V_+=[(r_*math.cos(2*math.pi*i/nu)*(1+.03*math.cos(12*2*math.pi*i/nu)),y,r_*math.sin(2*math.pi*i/nu)*(1+.03*math.cos(12*2*math.pi*i/nu))) for i in range(nu)]
            for j in range(8):
                for i in range(nu): F.append((j*nu+i,(j+1)*nu+i,(j+1)*nu+(i+1)%nu,j*nu+(i+1)%nu)); M_.append(1 if j in(0,7) else 2 if 30<=i<=42 else 0)
            return V_,F,M_
        V_,F,M_=hoop(1,1); me=bpy.data.meshes.new('d_hoop'); me.from_pydata(V_,[],F); [me.materials.append(m) for m in(red,mm['fu'],mm['cream'])]; me.polygons.foreach_set('material_index',M_); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); s.seg=[]; sc_=U(*[Point(0,0).buffer(.17,20).difference(Point(0,0).buffer(.125,20))]); fin=poly(np.concatenate([cr([(-.5,0),(-.2,.42),(.55,.80)],0),cr([(.55,.80),(.42,.30),(.5,0)],0)]))
        scm=sheet(sc_,mm['fu'],mm['gold'],.02,'d_sc',.001); fnm=sheet(fin,jd,mm['gold'],.03,'d_fin',.001); scm.hide_render=fnm.hide_render=True
        for i in range(n):
            t=i/(n-1); w=R*(.80+.32*math.sin(math.pi*min(1,t*1.5+.12)))*(1-.72*max(0,(t-.62)/.38)**1.4); e=grp(); inst(me,e,s=(w,gap*1.12,w)); f_=inst(fnm.data,e,(0,0,w*.96),(0,0,-90),(w*.75,w*.8,w*.95)); s.seg.append((e,w))
            for q in(1,-1):
                for a in(18,62): c=math.radians(a); o=inst(scm.data,e,(q*w*1.09*math.cos(c),0,w*1.09*math.sin(c)),(0,0,0),w*1.25); o.rotation_euler=(0,q*(math.pi/2-c)*0,0); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V((q*math.cos(c),0,math.sin(c))).to_track_quat('-Y','Z')
        s.tail=grp(); 
        for k in range(7): o=put(fl(.95-.09*abs(k-3),.17),hot if k%2 else red,mm['gold'],.008,s.tail); o.rotation_euler=(0,math.radians((k-3)*17),math.radians(90))
    def follow(s,N,path,phase,chomp=lambda f:.5+.5*math.sin(f*.63),span=60):
        """path(u) -> point, u grows in the direction of travel, the head is at u=0 when phase is 0 and the body lies at u<0; phase(f) -> metres travelled"""
        us=np.linspace(-(s.n*s.gap+4),span,2600); P=A([path(u)[:] for u in us]); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; at=lambda l:V([float(np.interp(l,L_,P[:,k])) for k in range(3)]); l0=float(np.interp(0,us,L_)); objs=[s.head]+[e for e,_ in s.seg]+[s.tail]; prev={}
        def fr(o,p,d,roll=0):
            Y=-d.normalized(); Z=V((0,0,1)); Z=(Z-Y*Z.dot(Y)).normalized(); X=Y.cross(Z); q=Matrix((X,Y,Z)).transposed().to_quaternion()@Quaternion((0,1,0),roll); o.rotation_mode='QUATERNION'
            if o.name in prev and prev[o.name].dot(q)<0: q=-q
            prev[o.name]=q; o.location=p; o.rotation_quaternion=q
        def fn(f):
            h=phase(f)+l0; d=(at(h+.35)-at(h-.35)); fr(s.head,at(h)+d.normalized()*.10,d,math.radians(9*math.sin(f*.21)))
            for i,(e,w) in enumerate(s.seg): l=h-.22-i*s.gap; d=at(l+.12)-at(l-.12); fr(e,at(l),d,math.radians(7*math.sin(f*.21-i*.16)))
            l=h-.22-s.n*s.gap; fr(s.tail,at(l),at(l+.12)-at(l-.12))
        for f in range(-1,N+2):
            fn(f)
            for o in objs: o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
            s.jaw.rotation_euler.x=math.radians(-6+30*chomp(f)); s.jaw.keyframe_insert('rotation_euler',frame=f)
            for q,o in zip((1,-1),s.wh): o.rotation_euler=(math.radians(14*math.sin(f*.33)),math.radians(q*8*math.sin(f*.27)),math.radians(q*10*math.sin(f*.24))); o.keyframe_insert('rotation_euler',frame=f)
        linear(*objs,s.jaw,*s.wh); return at
# ------------------------------------------------------------------ happy goats
BEAT=10
def bt(f,off=0): return (f-1+off)/BEAT
def hop_(b,p=1.0): return abs(math.sin(math.pi*b))**p
def PARTY(f,off=0,style=0,z=0,amp=1.0,**k):
    """upright on the hind legs, dancing: down on the beat, up between beats; front hooves pump, hips and head swing"""
    b=bt(f,off); s=math.sin(math.pi*b); u=hop_(b,.8); sw=math.sin(math.pi*b+.0); L=lambda q:.5+.5*math.sin(math.pi*b*1.0+(0 if q>0 else math.pi)); j=.16*amp*max(0,u-.25)/.75
    P=dict(hip=(.055*sw*amp,.10,.505+.045*u+j+z),pit=90+3*math.cos(2*math.pi*b),bend=-5,nk=-72,roll=5*sw*amp,yaw=(9*sw if style!=1 else 16*sw)*amp,head=(4+7*math.cos(2*math.pi*b),-6*sw,-11*sw*amp),hf=lerp(0,-22,min(1,j*7)),hk=(.25,-1,0),tail=(-30,25*math.sin(2*math.pi*b)),ear=(8-34*(u-.5),0),laugh=.55+.45*u,joy=1 if (int(b)//2)%2 else 0,sc=wave(f,1.2,.8,2.2))
    for S_,q in(('L',1),('R',-1)):
        l=L(q); P['h'+S_]=(q*.150+.02*sw,.03,z+j*.92+.05*max(0,q*sw)*amp); P['f'+S_]=(q*lerp(.30,.27,l),lerp(-.44,-.30,l),lerp(.86,1.34,l)+j+z) if style==0 else (q*.33,-.30-.06*l,lerp(1.05,1.38,u)+j+z) if style==1 else (q*lerp(.36,.18,u),lerp(-.30,-.48,u),lerp(1.12,1.02,u)+j+z)
    P['ff']=(-20,-20); P['fk']=(1.0,.15,-.6); P.update(k); return P
def BOW(f,t0,z=0,cyc=20,**k):
    """New Year greeting: front hooves together in front of the chest, bow, shake them twice"""
    v=max(0,f-t0); c=(v%(cyc*2))/(cyc*2); d=smooth(prog(c,.0,.20))*(1-smooth(prog(c,.42,.70))); sh=.030*math.sin(v*1.15)*(1-d*.3); b=bt(f)
    P=dict(hip=(0,.10+.05*d,.520+.012*hop_(b)+z),pit=lerp(91,64,d),bend=lerp(-4,-2,d),nk=lerp(-70,-62,d),head=(lerp(4,-20,d),0,6*math.sin(v*.12)),fL=(.052,lerp(-.43,-.60,d),lerp(1.06,.86,d)+sh+z),fR=(-.052,lerp(-.43,-.60,d),lerp(1.06,.86,d)+sh+z),ff=(35,35),fk=(1.0,.1,-.55),hL=(.145,.03,z),hR=(-.145,.03,z),hk=(.25,-1,0),tail=(-30,18*math.sin(v*.5)),ear=(6+20*d,0),joy=smooth(prog(c,.03,.08))*(1-smooth(prog(c,.86,.91))),laugh=.35+.45*(1-d),sc=wave(f,.6,.4,1.8)); P.update(k); return P
def BEATDRUM(f,z=0,off=0,**k):
    """both sticks on a big drum, right-left on the half beats"""
    b=bt(f,off); P=PARTY(f,off,0,z,.55); H_=[]
    for S_,q in(('L',1),('R',-1)): t=(b+(0 if q>0 else .5))%1; h=(1-math.exp(-t*7))*(1-smooth(prog(t,.55,1.0))); H_.append(h); P['f'+S_]=(q*lerp(.17,.30,h),lerp(-.50,-.32,h),lerp(.74,1.36,h)+z)
    P['ff']=tuple(lerp(-14,62,h_) for h_ in H_); P.update(k); return P
_BIB={}
def bib(goat,mm,R=.185,y0=-.105):
    """a red New Year bib with a gold fu, laid on the chest"""
    if 'z' not in _BIB:
        P=[q for q in prims() if q[0] in('hips','chest','neck')]; xs=np.linspace(-.24,.24,33); ys=np.linspace(-.36,.16,36); zs=np.linspace(.25,.75,101); g=np.stack(np.meshgrid(xs,ys,zs,indexing='ij'),-1); d=field(g.reshape(-1,3),P).reshape(33,36,101); i=np.argmax(d<0,axis=2); _BIB['z']=(xs,ys,np.where(d.min(2)<0,zs[i],.60))
    xs,ys,Zg=_BIB['z']
    def zat(x,y):
        i=np.clip((x-xs[0])/(xs[1]-xs[0]),0,31.999); j=np.clip((y-ys[0])/(ys[1]-ys[0]),0,34.999); a=i.astype(int); b=j.astype(int); u,v=i-a,j-b; return Zg[a,b]*(1-u)*(1-v)+Zg[a+1,b]*u*(1-v)+Zg[a,b+1]*(1-u)*v+Zg[a+1,b+1]*u*v
    def put_(V_,F,m,name):
        o=skin_mesh(name,V_,F,{'chest':1},m); o.parent=goat.o; md=o.modifiers.new('a','ARMATURE'); md.object=goat.o; return o
    n=30; k=np.linspace(-1,1,n+1); a,b=np.meshgrid(k,k,indexing='ij'); sq=lambda q:q*(1-.10*(1-q*q)); x=(sq(a)+sq(b))/2*R*1.12; y=(sq(a)-sq(b))/2*R; f=lambda x,y,o:np.stack([x,y0+y,zat(x,y0+y)-o],-1); T=f(x,y,.020); F=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]
    nz=lambda V_,F:F if np.cross(A(V_[F[0][1]])-A(V_[F[0][0]]),A(V_[F[0][2]])-A(V_[F[0][0]]))[2]<0 else [q[::-1] for q in F]; V_=[tuple(p) for p in T.reshape(-1,3)]; put_(V_,nz(V_,F),mm['silk'],'g_bib')
    e=np.concatenate([T[:,0],T[-1,1:],T[::-1,-1][1:],T[0,::-1][1:-1]]); e=np.concatenate([e,e[:1]]); put_(*tube(e,np.full(len(e),.0062),8,False),mm['gold'],'g_bibe'); e2=np.concatenate([f(x*.86,y*.86,.023)[:,0],f(x*.86,y*.86,.023)[-1,1:],f(x*.86,y*.86,.023)[::-1,-1][1:],f(x*.86,y*.86,.023)[0,::-1][1:-1]]); e2=np.concatenate([e2,e2[:1]]); put_(*tube(e2,np.full(len(e2),.0026),6,False),mm['gold'],'g_bibf')
    if 'bib_fu' not in bpy.data.meshes: o=sheet(glyphs('福','MaShanZheng-Regular',R*1.02),mm['leaf'],mm['gold'],.006,'bib_fu',.0004); _BIB['fu']=([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); bpy.data.objects.remove(o)
    W_,F=_BIB['fu']; W_=A(W_); X,Y=W_[:,0],-W_[:,2]; put_([tuple(p) for p in np.stack([X,y0+Y,zat(X,y0+Y)-.026+W_[:,1]],1)],F,mm['gold'],'g_bibt').data.polygons.foreach_set('use_smooth',[False]*len(F))
    v=A([p.co[:] for p in goat.body.data.vertices]); m=(np.abs(v[:,0])/(1.12*R)+np.abs(v[:,1]-y0)/R<1.12)&(v[:,2]<.56)&(np.abs(v[:,2]-zat(v[:,0],v[:,1]))<.05); vg=goat.body.vertex_groups['len']; vg.add([int(i) for i in np.nonzero(m)[0]],.10,'REPLACE')
