"""The cast: three palace lanterns. No faces: they act with tilt, squash, brightness and two silk ribbons, which are also what holds the sticks."""
RED_=[(0,(.050,.0012,.0008)),(.15,(.36,.008,.0035)),(.40,(.96,.052,.010)),(.68,(1,.23,.040)),(1,(1,.64,.25))]
JADE_=[(0,(.0015,.022,.017)),(.15,(.008,.13,.090)),(.42,(.075,.56,.33)),(.70,(.46,.90,.50)),(1,(1,.93,.62))]
GOLD_=[(0,(.055,.014,.0015)),(.15,(.40,.105,.010)),(.42,(1,.36,.040)),(.70,(1,.63,.18)),(1,(1,.86,.52))]
def lathe(prof,n=72,sq=None):
    """[(r,z)...] turned on Z. sq: number of flats, for square and hexagonal work"""
    V_=[];F=[]; k=len(prof)
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; q=r if not sq else r*math.cos(math.pi/sq)/math.cos((a+math.pi/sq)%(2*math.pi/sq)-math.pi/sq); V_.append((q*math.cos(a),q*math.sin(a),z))
    for j in range(k-1): F+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    return V_,F
def lamp_tex(kind):
    """gold-leaf ornament for one quarter of the lantern: u across, v up. blossom and cloud scrolls between two cloud collars"""
    p=f'{SP}/tex/lamp_{kind}.png'
    if os.path.exists(p): return p
    from PIL import Image,ImageDraw; W,H=1000,1300; im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); G_=[]; T=lambda P:[(x*W*2,(1.3-z)*W*2) for x,z in P]
    def add(g,mir=True): g=g if hasattr(g,'geom_type') else poly(g); G_.append(g); mir and G_.append(shapely.affinity.scale(g,-1,1,origin=(.5,0)))
    def sp(x,z,r,sg,a0,w=.017,n=460): add(stroke(spiral((x,z),r,r*.12,a0,a0+sg*n,90),taper(w,.35)))
    def flower(x,z,r,rot=0,mir=True):
        for k in range(5):
            a=math.radians(rot+72*k); e=lambda q,w=0: (x+r*q*math.cos(a+w),z+r*q*math.sin(a+w)); add(U(Point(e(.60)).buffer(r*.345,24),shapely.affinity.rotate(shapely.affinity.scale(Point(e(.42)).buffer(r*.20,16),1.5,.8),math.degrees(a),origin=e(.42))).difference(U(stroke(A([e(.34),e(.60)]),A([r*.022,r*.008])),stroke(A([e(.36,.22),e(.56,.17)]),A([r*.018,r*.006])),stroke(A([e(.36,-.22),e(.56,-.17)]),A([r*.018,r*.006])))),mir)
        for k in range(10): a=math.radians(rot+36*k+18); add(Point(x+r*.215*math.cos(a),z+r*.215*math.sin(a)).buffer(r*.024),mir)
        add(Point(x,z).buffer(r*.10),mir)
    m=.65; flower(.5,m,.170,90,False)
    if kind=='round':
        sp(.245,m+.005,.088,1,-20,.020); sp(.155,m+.135,.058,-1,200,.014); sp(.300,m+.165,.066,1,-60,.015); sp(.155,m-.125,.058,1,160,.014); sp(.300,m-.165,.066,-1,60,.015); sp(.420,m+.265,.046,-1,250,.012); sp(.420,m-.265,.046,1,110,.012); flower(.0,m,.075,90); flower(1.,m,.075,90,False)
        for x,z in((.09,m+.25),(.09,m-.25),(.225,m+.275),(.225,m-.275)): add(drop((x,z),0,.050,.028,.2))
    else:
        for z_ in(m-.30,m+.30): sp(.30,z_,.080,1 if z_>m else -1,-20 if z_>m else 20,.018); sp(.16,z_+.03,.052,-1,200,.013); flower(.5,z_,.075,90,False)
    for sg in(1,-1):                 # cloud collar at both ends
        y=lambda q:m+sg*q
        for k in range(4):
            x=.125+.25*k; a=[(x-.115,y(.565)),(x-.095,y(.47)),(x-.055,y(.445)),(x-.030,y(.470)),(x,y(.415)),(x+.030,y(.470)),(x+.055,y(.445)),(x+.095,y(.47)),(x+.115,y(.565))]; c=cr(a,False,10); add(stroke(c,.010),False); add(Point(x,y(.515)).buffer(.019),False)
        add(box(0,min(y(.585),y(.597)),1,max(y(.585),y(.597))),False); add(box(0,min(y(.615),y(.635)),1,max(y(.615),y(.635))),False)
    for g in G_:
        for a in getattr(g,'geoms',[g]):
            if a.geom_type=='Polygon': d.polygon(T(a.exterior.coords),fill=255); [d.polygon(T(h.coords),fill=0) for h in a.interiors]
    os.makedirs(f'{SP}/tex',exist_ok=True); im.resize((W,H),3).save(p); return p
from shapely.geometry import box
def silkskin(name,ramp,core,r,R,kind='round',gores=28,reps=4,gain=2.7,pat=(1,.60,.20),base=(.30,.010,.007),hoops=0,H=1.,amt=.85):
    """silk stretched on wire, leaf ornament on top, the flame behind it"""
    g=G(name); P=g.P(); I=g.I(); h,w=bulb(g,P,I,core,r,R); L=g.attr('lit','OBJECT'); v=g.attr('v'); x,y,z=P.xyz(); a=g.m('ARCTAN2',x,g.m('MULTIPLY',y,-1.))*(1/6.28318)+1.; q=a*reps+.5; fu=q-g.m('FLOOR',q)
    q2=a*gores; gr=q2-g.m('FLOOR',q2)-.5; edge=g.abs(gr)*2.; rib=g.step(edge,.80,1.); weave=g.noise(P*g.vec(1.,1.,.10),120,2,.5)*.14+g.noise(P*g.vec(.10,.10,1.),150,2,.5)*.14+g.noise(P,9,4,.55)*.24+.74
    if hoops: hz=v*hoops; hh=g.abs(hz-g.m('FLOOR',hz)-.5)*2.; rib=g.step(hh,.72,1.)
    e=(h*.80+w*.62)*weave*(g.facing()**1.15*.74+.30)*(1-rib*.34); pt=g.img(lamp_tex(kind),fu,v).xyz()[0]*g.step(v,.0,.01)*g.step(v,1.,.99) if pat else g.val('np',0.)
    X=e*L; C=g.mix(pt*amt,g.ramp(g.clamp(X*.95),ramp),g.ramp(g.clamp(X*1.25+.12),[(0,(.20,.05,.004)),(.4,(1,.42,.06)),(1,(1,.88,.60))])); g.set(Base_Color=g.mix(pt*amt,g.vec(*base),pat or base),Metallic=pt*amt*.8,Roughness=g.mix(pt,(.52,)*3,(.30,)*3).xyz()[0],Specular_IOR_Level=.35,Sheen_Weight=.35,Emission_Color=C,Emission_Strength=X*gain*(1+pt*.25)); g.bump(weave,.16,.002); return g.done()
class Ribbon:
    """a flat silk ribbon through keyed points"""
    def __init__(s,par,n=22,w=.030,m=None):
        cu=bpy.data.curves.new('ribbon','CURVE'); cu.dimensions='3D'; cu.twist_mode='MINIMUM'; cu.twist_smooth=4; cu.extrude=w/2; cu.bevel_depth=.0007; cu.bevel_resolution=1; cu.resolution_u=5; sp=cu.splines.new('NURBS'); sp.points.add(n-1); sp.order_u=4; sp.use_endpoint_u=True; cu.materials.append(m); s.sp=sp; s.n=n; s.o=link(bpy.data.objects.new('ribbon',cu)); s.o.parent=par; s.cu=cu; s.o.visible_shadow=False
    def key(s,f,P_):
        P_=cr3(P_,s.n) if len(P_)!=s.n else P_
        for p,q in zip(s.sp.points,P_): p.co=(*q,1); p.keyframe_insert('co',frame=f)
class Lamp:
    """origin on the ground under the foot. kind: round | hex | tall"""
    SZ=dict(round=(.285,.93),hex=(.225,.60),tall=(.165,.80))
    def __init__(s,kind='round',scale=1.0,power=60,arms=True):
        s.kind=kind; R,H=s.SZ[kind]; s.R=R; s.root=grp(); s.root.scale=(scale,)*3; s.piv=grp(par=s.root); s.glow=[]; s._tas=[]; s.power=power; s.rb=[]; k=kind+str(len([m for m in bpy.data.materials if m.name.startswith('lp_')])); gold=bpy.data.materials.get('lp_gold') or mat('lp_gold',(.98,.56,.18),1,.24,.3,emit=(1,.40,.08),e=.05); lac=bpy.data.materials.get('lp_lac') or mat('lp_lac',(.10,.006,.004),0,.16,1.,.04); gd=[];lq=[]; s.gold=gold
        ramp={'round':RED_,'hex':JADE_,'tall':GOLD_}[kind]; tas=dict(round=(.80,.018,.010),hex=(.85,.42,.08),tall=(.80,.018,.010))[kind]; tm=mat('lp_tas_'+k,tas,0,.42,emit=tas,e=.10); s.tm=tm
        if kind=='round':
            foot=.075; hh=R*H*math.sin(1.16); s.c=foot+hh; nu,nv=28*8,64; P_=[];Vv=[]
            for j in range(nv):
                t=-1.16+2.32*j/(nv-1)
                for i in range(nu): a=2*math.pi*i/nu-math.pi/2; e=abs(math.sin(14*(a+math.pi/2))); q=R*math.cos(t)**.88*(1-.030*(1-e)**2.2*math.cos(t)**.3); P_.append((q*math.cos(a),q*math.sin(a),R*H*math.sin(t))); Vv.append(j/(nv-1))
            sk=silkskin('lp_'+k,ramp,(0,0,0),R*.46,R*1.02,'round'); o=grid('lp_body',P_,nu,nv,sk,True,attrs=dict(v=Vv)); o.location=(0,0,s.c); s.glow.append(o)
            for i in range(28): a=2*math.pi*i/28-math.pi/2; t=np.linspace(-1.16,1.16,34); q=R*np.cos(t)**.88*.972+.0012; gd.append(tube(np.stack([q*np.cos(a),q*np.sin(a),R*H*np.sin(t)+s.c],1),np.full(34,.0017),6))
            rc=R*math.cos(1.16)**.88; zt=s.c+hh
            for z0,sg in((zt,1),(foot,-1)): lq.append(lathe([(rc*.2,z0-sg*.004),(rc*1.06,z0-sg*.004),(rc*1.16,z0+sg*.006),(rc*1.16,z0+sg*.022),(rc*.96,z0+sg*.030),(rc*.96,z0+sg*.044),(rc*.70,z0+sg*.050),(rc*.2,z0+sg*.050)])); gd+=[tube([(rc*1.168*math.cos(a),rc*1.168*math.sin(a),z0+sg*q) for a in np.linspace(0,2*math.pi,73)],np.full(73,.0034),8) for q in(.004,.024)]
            for i in range(24): a=2*math.pi*i/24; gd.append(ball((rc*1.05*math.cos(a),rc*1.05*math.sin(a),zt+.030),(.0062,)*3,10,8))
            s.top=zt+.050; s.neck=(rc*.99,zt+.037)
        elif kind=='hex':
            foot=.05; hh=H/2; s.c=foot+hh; hx=lambda r,z:[(r*math.cos(math.radians(60*i-90)),r*math.sin(math.radians(60*i-90)),z) for i in range(6)]
            nv=30; nu=6*18; P_=[];Vv=[]
            for j in range(nv):
                z=-hh+.075+(H-.15)*j/(nv-1)
                for i in range(nu): a=i/18; k0=int(a); u=a-k0; c=hx(R*.955,z); p=V(c[k0]).lerp(V(c[(k0+1)%6]),u); P_.append(tuple(p)); Vv.append(j/(nv-1))
            sk=silkskin('lp_'+k,ramp,(0,0,0),R*.55,R*1.15,'hex',gores=6,reps=6,pat=(.95,.55,.16),base=(.03,.16,.11),amt=.75); o=grid('lp_body',P_,nu,nv,sk,True,attrs=dict(v=Vv)); o.location=(0,0,s.c); s.glow.append(o); wd=lac
            for i in range(6):
                a,b=V(hx(R,0)[i]),V(hx(R,0)[(i+1)%6]); lq.append(tube([tuple(a+V((0,0,foot))),tuple(a+V((0,0,foot+H)))],[.0105]*2,8)); gd+=[ball(tuple(a+V((0,0,z))),(.0135,)*3,12,8) for z in(foot+.062,foot+H-.062)]
                for z in(foot+.010,foot+.066,foot+H-.066,foot+H-.010): lq.append(tube([tuple(a+V((0,0,z))),tuple(b+V((0,0,z)))],[.0085]*2,8))
                for z in(foot+.038,foot+H-.038):      # fretwork between the rails
                    for q in range(5): u=(q+.5)/5; c=a.lerp(b,u); gd.append(tube([tuple(c+V((0,0,z+.018*math.sin(w)))+(b-a).normalized()*.015*math.cos(w)) for w in np.linspace(0,2*math.pi,17)],np.full(17,.0021),5))
                e=V((a.x,a.y,0)).normalized(); C_=cr3([tuple(e*(R*.42)+V((0,0,foot+H+.085))),tuple(e*(R*.80)+V((0,0,foot+H+.034))),tuple(e*(R*1.20)+V((0,0,foot+H+.030))),tuple(e*(R*1.46)+V((0,0,foot+H+.082)))],16); gd.append(tube(C_,np.linspace(.010,.0065,16),8)); tip=C_[-1]; gd.append(ball(tuple(tip),(.0115,)*3,12,8))
                for q in range(14): w=2*math.pi*q/14; rr=.0072*(1 if q%2 else .5); s._tas.append(tube([(tip[0]+rr*.4*math.cos(w),tip[1]+rr*.4*math.sin(w),tip[2]-.012),(tip[0]+rr*math.cos(w),tip[1]+rr*math.sin(w),tip[2]-.055),(tip[0]+rr*1.15*math.cos(w),tip[1]+rr*1.15*math.sin(w),tip[2]-.125)],[.0021,.0020,.0012],4))
            lq.append(lathe([(R*1.02,foot+H),(R*1.12,foot+H+.018),(R*.80,foot+H+.040),(R*.44,foot+H+.088),(R*.30,foot+H+.094),(R*.1,foot+H+.094)],72,6)); lq.append(lathe([(R*.98,foot),(R*.86,foot-.022),(R*.94,foot-.042),(R*.70,foot-.050),(.01,foot-.050)],72,6)); s.top=foot+H+.094; s.neck=(R*.34,foot+H+.085)
        else:
            foot=.045; hh=H/2; s.c=foot+hh; nu,nv=96,220; hoops=17; P_=[];Vv=[]
            prof=lambda u:R*(1-.30*abs(2*u-1)**5.)*(1+.028*abs(math.sin(math.pi*u*hoops))**.7)
            for j in range(nv):
                u=j/(nv-1); q=prof(u)
                for i in range(nu): a=2*math.pi*i/nu-math.pi/2; P_.append((q*math.cos(a),q*math.sin(a),-hh+H*u)); Vv.append(u)
            sk=silkskin('lp_'+k,ramp,(0,0,-.02),R*.70,R*2.3,'tall',reps=3,hoops=hoops,pat=(.86,.05,.02),base=(.45,.17,.035),amt=.0); o=grid('lp_body',P_,nu,nv,sk,True,attrs=dict(v=Vv)); o.location=(0,0,s.c); s.glow.append(o)
            for i in range(1,hoops): u=i/hoops; q=prof(u)*1.002; gd.append(tube([(q*math.cos(a),q*math.sin(a),foot+H*u) for a in np.linspace(0,2*math.pi,65)],np.full(65,.0022),6))
            rc=R*.70
            for z0,sg in((foot+H,1),(foot,-1)): lq.append(lathe([(.01,z0-sg*.006),(rc*1.08,z0-sg*.006),(rc*1.16,z0+sg*.004),(rc*1.16,z0+sg*.026),(rc*.94,z0+sg*.036),(.01,z0+sg*.036)])); gd+=[tube([(rc*1.168*math.cos(a),rc*1.168*math.sin(a),z0+sg*q) for a in np.linspace(0,2*math.pi,73)],np.full(73,.0032),8) for q in(.004,.026)]
            s.top=foot+H+.036; s.neck=(rc*.98,foot+H+.030)
        z=s.top; gd+=[lathe([(.034,z),(.036,z+.008),(.020,z+.016),(.013,z+.026),(.019,z+.034),(.010,z+.044),(.004,z+.046)],28),tube([(.030*math.cos(a),0,z+.074+.030*math.sin(a)) for a in np.linspace(0,2*math.pi,33)],np.full(33,.0042),8)]; s.H=z+.10
        for nm,L_,m in(('lp_gild',gd,gold),('lp_lacq',lq,lac)): o=raw(nm,*join_arrays(L_),m); o.parent=s.piv; o.visible_shadow=False
        if s._tas: o=raw('lp_tas',*join_arrays(s._tas),tm); o.parent=s.piv
        for o in s.glow: o.parent=s.piv; o.visible_shadow=False
        # the scarf of silk under the cap; its two ends are the arms
        r_,z_=s.neck; rm=mat('lp_rib_'+k,dict(round=(.86,.030,.012),hex=(.90,.46,.09),tall=(.82,.022,.012))[kind],0,.38,emit=dict(round=(1,.045,.012),hex=(1,.40,.06),tall=(1,.035,.010))[kind],e=.10); s.rm=rm; nt=rm.node_tree.nodes['Principled BSDF']; nt.inputs['Sheen Weight'].default_value=.6; s.rmE=nt.inputs['Emission Strength']
        ro=raw('lp_scarf',*join_arrays([tube([(r_*1.04*math.cos(a),r_*1.04*math.sin(a),z_+.006*math.sin(a*3+q)-.004*q) for a in np.linspace(0,2*math.pi,61)],.0085+.0022*np.sin(np.linspace(0,2*math.pi,61)*7+q*2),10) for q in range(3)]+[ball((0,-r_*1.12,z_-.004),(.026,.018,.020),18,12)]),rm); ro.parent=s.piv
        if arms: s.rb=[Ribbon(s.root,24,.030,rm) for _ in(1,-1)]
        s.sh=V((r_*1.02,-r_*.45,z_-.004)); s.light=link(bpy.data.objects.new('lamp',bpy.data.lights.new('lamp','POINT'))); l=s.light; l.parent=s.piv; l.location=(0,0,s.c); l.data.color=dict(round=(1,.36,.13),hex=(.72,1,.62),tall=(1,.58,.22))[kind]; l.data.shadow_soft_size=.15*scale
    def tail(s,path,n=70,r=.020,L=.0):
        """long tassel from the foot, laid along path (piv space)"""
        C=cr3(path,16); t=np.gradient(C,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); rng_=np.random.default_rng(4); T_=[]
        for i in range(n):
            a=rng_.uniform(0,6.28); q=rng_.uniform(.2,1)**.6; W=np.linspace(.25,1.25,16)*r*q; e1=np.cross(t,[1.,.2,.1]); e1/=np.linalg.norm(e1,axis=1,keepdims=True); e2=np.cross(t,e1); w=rng_.normal(0,.12,16).cumsum()*.12; m=int(rng_.integers(13,17)); T_.append(tube((C+e1*(np.cos(a+w)*W)[:,None]+e2*(np.sin(a+w)*W)[:,None])[:m],np.full(m,.0018),4))
        k0=C[1]; T_.append(tube(C[:3],[r*.55,r*.75,r*.6],14)); o=raw('lp_tail',*join_arrays(T_),s.tm); o.parent=s.piv; s.tl=o; return o
    def act(s,N,fn,step=1):
        """fn(f) -> dict(at, yaw, tilt=(fwd,side) deg, sq, lit, arms=[pts,pts] in root space or None, wv)"""
        for f in list(range(0,N+2,step)):
            P=fn(f); s.root.location=P.get('at',(0,0,0)); s.root.rotation_euler=(0,0,math.radians(P.get('yaw',0))); s.root.keyframe_insert('location',frame=f); s.root.keyframe_insert('rotation_euler',frame=f)
            a,b=P.get('tilt',(0,0)); q=P.get('sq',1.); s.piv.rotation_euler=(math.radians(a),math.radians(b),math.radians(P.get('spin',0))); s.piv.scale=(1/math.sqrt(q),1/math.sqrt(q),q); s.piv.location=(0,0,P.get('up',0)); [s.piv.keyframe_insert(k,frame=f) for k in('rotation_euler','scale','location')]
            L=P.get('lit',1.)*(1+.025*math.sin(f*1.9+1)+.02*math.sin(f*3.1)); s.light.data.energy=s.power*L; s.light.data.keyframe_insert('energy',frame=f); s.rmE.default_value=.01+.09*L; s.rmE.keyframe_insert('default_value',frame=f)
            for o in s.glow: o['lit']=float(L); o.keyframe_insert('["lit"]',frame=f)
            if s.rb:
                M_=Euler(s.piv.rotation_euler).to_matrix(); g=P.get('arms') or (None,None)
                for i,(rb,sg) in enumerate(zip(s.rb,(1,-1))): S_=M_@V((s.sh.x*sg/math.sqrt(q),s.sh.y/math.sqrt(q),s.sh.z*q))+V((0,0,P.get('up',0))); rb.key(f,arm(S_,sg,f+i*5,g[i],P.get('wv',1.),P.get('wind',(0,0,0)),s.kind,P.get('limp',0.),s.R))
        linear(s.root); linear(s.piv)
from mathutils import Euler
def arm(S_,sg,f,grip=None,wv=1.,wind=(0,0,0),kind='round',limp=0.,Rb=.285):
    """points of one ribbon. free: it floats beside the lantern; grip=(point,t): it reaches for the stick, winds round it and lets the end fly"""
    n=24; u=np.linspace(0,1,n); W_=A(wind,'f8'); S_=A(S_[:],'f8')
    R_=.36; out=A([sg*.95,-.18,0.]); C=S_+out*(R_*np.sin(u*1.75)*(1+.10*np.sin(u*9)))[:,None]*.95+A([0,0,-1.])*(-.10*np.sin(u*math.pi)*(u<.5)*0+.02*u+.40*u**2.1)[:,None]+W_*(u**1.6)[:,None]; C+=np.stack([.040*np.sin(f*.23-u*8)*u,.075*np.sin(f*.26-u*9+sg)*u,.030*np.sin(f*.31-u*8)*u],1)*wv
    if limp>0:       # asleep: silk hangs down the side and lies on the snow
        k=8; v=np.linspace(0,1,k+1)[1:]; Z=S_[2]; dn=np.stack([sg*(abs(S_[0])+(Rb*1.05-abs(S_[0]))*np.sin(v*1.45)),S_[1]-.05*v,Z*(1-v**1.35)+.030],1); w=np.linspace(0,1,n-k)[1:]; e=dn[-1]; fl=np.stack([e[0]+sg*.34*w,e[1]-.16*w+.07*np.sin(w*7+sg),0*w+.032+.010*np.sin(w*11)**2],1); C=C*(1-limp)+np.concatenate([S_[None],dn,fl])*limp
    if grip is None or grip[1]<=0: return C
    G_,t=A(grip[0],'f8'),grip[1]; m=13; q=np.linspace(0,1,m)[:,None]; mid=(S_+G_)/2+A([sg*.055,0,.055]); a0=math.radians(0 if sg>0 else 180); r=.026; st=G_+A([r*math.cos(a0),r*math.sin(a0),0]); K=(1-q)**2*S_+2*q*(1-q)*mid+q**2*st; K[:,2]+=.006*np.sin(f*.3+q[:,0]*6)*np.sin(np.pi*q[:,0]); k=6; w=a0+sg*np.linspace(0,1,k+1)[1:]*math.radians(520); HX=np.stack([G_[0]+r*np.cos(w),G_[1]+r*np.sin(w),G_[2]-.045*np.linspace(0,1,k+1)[1:]],1); e=HX[-1]; e_=n-m-k; v=np.linspace(0,1,e_+1)[1:]; back_=W_+A([sg*.05,.10,-.02]); FL=e+back_*v[:,None]*1.3+np.stack([.03*np.sin(f*.55-v*4)*v*sg,0*v,.050*np.sin(f*.62-v*4.5+1)*v],1)*wv+A([sg*.02,0,-.03])*v[:,None]; X=np.concatenate([K,HX,FL]); return C*(1-t)+X*t

def cushion(par,at,r=.215,h=.115,m=None):
    """a round brocade cushion: the lantern sits up straight and can see out"""
    m=m or bpy.data.materials.get('lp_cush') or mat('lp_cush',(.42,.012,.010),0,.55,emit=(1,.05,.012),e=.02); g_=bpy.data.materials.get('lp_gold') or mat('lp_gold',(.98,.56,.18),1,.24,.3,emit=(1,.40,.08),e=.05); n=96; V_,F=lathe([(.004,0),(r*.80,0),(r*.97,h*.22),(r*1.0,h*.5),(r*.97,h*.78),(r*.80,h*.98),(.004,h*.93)],n); V_=[(x*(1+.035*math.cos(8*math.atan2(y,x))),y*(1+.035*math.cos(8*math.atan2(y,x))),z) for x,y,z in V_]
    o=raw('lp_cushion',V_,F,m,True,par); o.location=at; q=raw('lp_piping',*tube([(r*1.0*(1+.035*math.cos(8*a))*math.cos(a),r*1.0*(1+.035*math.cos(8*a))*math.sin(a),h*.5) for a in np.linspace(0,2*math.pi,97)],np.full(97,.0055),8),g_,True,par); q.location=at; return o
SEATS=dict(round=((0,.115,.385),((.270,-.205,.645),(-.270,-.205,.645)),.96),hex=((0,.215,.655),((.270,-.205,.815),(-.270,-.205,.815)),1.0),tall=((0,.115,DECK+.004),((.298,-.258,1.405),(-.298,-.258,1.405)),1.0))
def ride(f,ph=0,**k):
    """at the sticks: it leans with the craft, never quite still"""
    P=dict(tilt=(4+2.6*math.sin(f*.17+ph),3.4*math.sin(f*.126+ph)),yaw=5*math.sin(f*.083+ph),sq=1+.018*math.sin(f*.36+ph),lit=1.,grab=1.,wind=(0,.30,.10),wv=1.35); P.update(k); return P
def pilot(c,kind,N,fn=ride,power=46,grips=None):
    at,G_,sc_=SEATS[kind]; l=Lamp(kind,sc_,power); l.root.parent=c.root; kind!='tall' and cushion(c.root,(at[0],at[1],at[2]-(.108 if kind=='round' else .20)),h=.115 if kind=='round' else .205)
    def g(f):
        P=fn(f); a=V(at)+V(P.pop('off',(0,0,0))); y=math.radians(P.get('yaw',0)); M_=Matrix.Rotation(-y,3,'Z'); t=P.pop('grab',1.); return dict(at=tuple(a),arms=[(tuple(M_@(V(q)-a)/sc_),t) for q in G_],**P)
    l.act(N,g); return l
