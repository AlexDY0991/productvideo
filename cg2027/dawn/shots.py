"""「醒」 One light wakes the whole New Year. shots.py <shot> --f 1,20 --w 960 --spp 8 --out dir [--tag _x]"""
import sys; sys.path.insert(0,'/home/user/productvideo/cg2027/dawn'); exec(open('/home/user/productvideo/cg2027/dawn/land.py').read())
def cam_path(cam,N,fn,focus=None):
    """fn(f) -> (pos,target,roll deg,lens)"""
    def g(f): p,t,r,l=fn(f); cam.location=p; aim(cam,t,math.radians(r))
    animate(1,N,g,[cam])
    for f in range(0,N+2):
        p,t,r,l=fn(f); cam.data.lens=l; cam.data.keyframe_insert('lens',frame=f)
        if cam.data.dof.use_dof: q=focus(f) if focus else t; cam.data.dof.focus_distance=max(.3,(V(p)-V(q)).length); cam.data.dof.keyframe_insert('focus_distance',frame=f)
def scene_jetty(N,far=True):
    night(.12,(.040,.105,.26),(.055,.12,.22)); water(-.55); jetty(-3.2,3.2,-2.6,3.0,0,[(-3.1,-2.5,.85),(3.1,-2.5,.85),(-3.1,2.9,.85),(3.1,2.9,.85),(-3.1,.2,.85),(3.1,.2,.85)])
    if far:
        for i,(x,y,H,R,k) in enumerate([(-24,60,17,9,'azure'),(-9,72,24,10,'teal'),(9,66,19,9,'azure'),(25,58,22,10,'teal'),(40,70,18,10,'azure'),(-40,66,20,10,'teal')]): peak(x,y,-1.5,H,R,i+3,k,lit_=0.0)
    area('moon',(7,14,12),(0,0,.5),5,950,(.42,.62,1)); area('sky',(-6,-3,7),(0,0,.3),6,60,(.35,.55,1))
@shot('a02',72)
def a02(sc,N):
    """the goat has just lit up; its light finds the nose of a sleeping, snowed-in aircraft"""
    scene_jetty(N); c=Craft(lite=True); snowify(c.d.values(),1.0); g=LampGoat('ivory',1.0,60); g.act(N,lambda f:idle(f,at=(-1.55,-1.95,.05),face=78,head=(6,-6,5),lid=.10)); flakes_(5200,N,(-5,5,-6,6,-.4,4),3)
    cam=camera(42,1.8); cam_path(cam,N,lambda f:((-.35,-5.6,.95),(-.45,-1.2,.66),0,42),lambda f:(-1.5,-2.1,.8))
def pilot(c,skin,N,fn,scale=.9,power=22):
    g=LampGoat(skin,scale,power); g.o.parent=c.root; g.act(N,fn); return g
@shot('a05',96)
def a05(sc,N):
    """straight down: the aircraft writes a wave of light on black water"""
    night(.06); water(0,120,.7); c=Craft(lite=True,smear=True); c.spin(1,N); P=lambda f:V((0,lerp(9,-8.5,prog(f,1,N)),1.6)); animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(-7),0,0))),[c.root]); pilot(c,'ivory',N,lambda f:SEATED(head=(10,0,0),sc=wave(f,1.2,1.0,4.2)),.9,120)
    r=random.Random(4); L=[]
    from scipy.stats import qmc
    for q in qmc.PoissonDisk(2,radius=.0170,seed=2).random(4200):
        x,y=(q[0]-.5)*30,(q[1]-.5)*30
        if abs(x)<13 and abs(y)<11 : L.append((x,y))
    def on(p,i):
        d=abs(p[0]); t=1+(9-p[1])/17.5*(N-1)+d*2.6+r.uniform(-1.5,1.5); return [(max(0,t-1),0.),(t+5,1.5),(t+13,1.0)]
    g_halo(k=.075); float_lotus(L,0,on,(.85,1.35)); area('moon',(8,10,14),(0,0,0),6,900,(.40,.60,1)).visible_glossy=False; rig(c,90,40,gl=False); cam=camera(35); cam_path(cam,N,lambda f:((0,P(f).y*.9+1.0,13.0),(0,P(f).y*.9+1.01,0),180+lerp(-9,9,prog(f,1,N)),35))
@shot('a07',120)
def a07(sc,N):
    """the valley: silk mountains take the light one behind the other"""
    sky2(); FOG.update(z=(-.5,5.0),d=(34,170),col=(.022,.080,.125),k=.86); water(0,500,.8); c=Craft(lite=True,smear=True); c.spin(1,N); P=lambda f:V((lerp(-2.6,1.0,prog(f,1,N)),lerp(-2,14,prog(f,1,N)),lerp(2.2,3.6,smooth(prog(f,1,N)))))
    animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(-6),math.radians(5),math.radians(180-10)))),[c.root]); pilot(c,'ivory',N,lambda f:SEATED(head=(4,0,0),sc=wave(f,1.2,1.0,4.2)),.9,60)
    M=[(-13,26,15,6.0,'jade'),(14,30,18,6.5,'azure'),(-25,46,26,9,'azure'),(27,50,27,9.5,'jade'),(-10,62,30,10,'teal'),(10,78,38,12,'azure'),(-36,78,36,12,'jade'),(38,84,40,13,'teal'),(-14,108,50,16,'azure'),(26,120,56,18,'jade'),(-52,112,48,16,'teal'),(62,112,46,16,'azure')]
    for i,(x,y,H,R,k) in enumerate(M):
        t=lerp(-24,104,prog(y,20,120)); s_=lerp(.92,.60,prog(y,20,110))
        for o in peak(x,y,-.6,H,R,i+11,k): lit(o,[(0,0 if t>0 else s_),(max(0,t),0 if t>0 else s_),(t+16,1.25*s_),(t+30,s_)])
    r=random.Random(7); L=[]
    for i in range(1100):
        y=80*r.random()**1.35; x=7.5*math.sin(y*.085+.4)+r.gauss(0,1.3+y*.055); L.append((x,y-6))
    for i,(y,z,H,k,cl) in enumerate(((22,-.6,5.5,.55,(.07,.22,.27)),(38,-.6,9,.62,(.075,.26,.34)),(56,-.6,13,.70,(.07,.26,.38)),(72,-.6,17,.75,(.065,.24,.40)),(95,-.6,23,.80,(.040,.14,.27)))): mist(-90,90,y,z,H,cl,k,i,.8,N)
    float_lotus(L,0,None,(1.1,1.8)); rig(c,170,70); moon(1500,(14,30,24),(.45,.65,1),8,(0,8,3)); cam=camera(27); cam_path(cam,N,lambda f:((lerp(-3.4,-1.0,prog(f,1,N)),P(f).y-lerp(7.6,8.4,prog(f,1,N)),P(f).z+lerp(2.0,1.7,prog(f,1,N))),(lerp(.0,1.6,prog(f,1,N)),P(f).y+30,lerp(3.2,5.0,prog(f,1,N))),0,27))
FLY=lambda f,**k:{**SEATED(sc=wave(f,1.2,1.0,4.2)),**k}
def moon(e=700,loc=(8,14,14),col=(.42,.62,1),s=6,tgt=(0,0,.5)): return area('moon',loc,tgt,s,e,col)
def power(l,pts): keyval(l.data,'energy',pts)
def rig(c,rim=130,warm=36,z=0,s=1.0,gl=True):
    """lamps that travel with a craft: a cold rim from behind and above, a warm lift from the water"""
    a=area('rg1',(1.9*s,2.6*s,2.9+z),(0,0,.7+z),1.3,rim,(.50,.70,1)); b=area('rg2',(-2.4*s,1.6*s,2.0+z),(0,0,.7+z),1.0,rim*.6,(.50,.70,1)); d=area('rg3',(-.8*s,-2.8*s,-.5+z),(0,-.2,.6+z),1.6,warm,(1,.42,.16))
    for l in(a,b,d): l.parent=c.root; l.visible_glossy=gl
    return a,b,d
def follow(P,N,L):
    """keep lamps at a fixed offset from a moving craft"""
    for l in L:
        o0=l.location.copy()
        for f in range(0,N+2): l.location=o0+P(f); l.keyframe_insert('location',frame=f)
        linear(l)
@shot('a01',110)
def a01(sc,N):
    """dark, snow. one spark comes down and a paper goat wakes"""
    scene_jetty(N); ON=52; g=LampGoat('ivory',1.0,70); snowify([g.body],1.0); sn=g.nt.nodes['snow'].outputs[0]; keysock(sn,[(0,1.),(ON+20,1.),(ON+27,.0)])
    def fn(f):
        L=0 if f<ON else (1.35-.35*smooth(prog(f,ON+8,ON+26)))*smooth(prog(f,ON,ON+8)); up=smooth(prog(f,ON+8,ON+30)); sh=math.sin((f-ON-22)*1.5)*math.exp(-abs(f-ON-28)/4.); return idle(f,face=24,lit=L,lid=1-smooth(prog(f,ON+9,ON+16))+blink(f,ON+40),head=(lerp(-20,4,up),lerp(4,-14,up),16*sh+4*up),ear=(lerp(26,2,up)+22*sh,0),gaze=(lerp(0,-10,up),2))
    g.act(N,fn); q=raw('spark',*ball((0,0,0),(.012,.012,.012),12,8),emission('spark',(1,.72,.34),60)); l=link(bpy.data.objects.new('spl',bpy.data.lights.new('spl','POINT'))); l.data.color=(1,.55,.22); l.data.energy=2.2; l.data.shadow_soft_size=.03
    SP_=[(0,(-.95,-1.25,2.0)),(14,(-.35,-1.15,1.62)),(28,(-.62,-1.0,1.30)),(42,(-.10,-.95,1.02)),(ON,(-.06,-.36,.66))]
    for f in range(0,N+2):
        p=cat(SP_,f)
        for o in(q,l): o.location=p; o.keyframe_insert('location',frame=f)
        k=1 if f<ON else 0; q.scale=(max(k,.001),)*3; q.keyframe_insert('scale',frame=f); l.data.energy=2.2*k; l.data.keyframe_insert('energy',frame=f)
    flakes_(3600,N,(-3,3,-3.2,4,-.2,3),5,(.003,.008)); cam=camera(62,1.6); cam_path(cam,N,lambda f:((lerp(.42,.20,smooth(prog(f,1,N))),lerp(-2.75,-3.05,smooth(prog(f,1,N))),1.06),(lerp(-.05,-.06,prog(f,1,N)),-.35,.83),0,62),lambda f:(-.05,-.52,.92))
@shot('a03',70)
def a03(sc,N):
    """in the seat: hooves on the sticks, the snow lifts off the hull"""
    scene_jetty(N); c=Craft(lite=False,smear=False); Q_=snowify(c.d.values(),1.0); [keysock(q,[(0,.85),(26,.85),(46,.0)]) for q in Q_]; ON=20
    def spin(f):
        for i,o in enumerate(c.props): o.rotation_euler.z=math.radians((1 if i%2 else -1)*(i*37+15+1.5*max(0,f-ON)**2.3))
    animate(1,N,spin,c.props); g=pilot(c,'ivory',N,lambda f:SEATED(head=(-2+3*math.sin(f*.3),lerp(-4,-20,smooth(prog(f,8,20))),4*math.sin(f*.2)),lid=blink(f,14),joy=1 if 34<=f<60 else 0,laugh=.8*smooth(prog(f,30,36)),ear=(-6+8*math.sin(f*.7)*prog(f,ON,N),0),sc=wave(f,1,.8,1.6+3*prog(f,ON,N))),.9,34); c.root.rotation_euler=(0,0,math.radians(36))
    flakes_(3200,N,(-4,4,-5,4,0,4),3); r=np.random.default_rng(3); n=2600; a=r.uniform(0,6.28,n); q=r.uniform(.4,1.7,n); P0=np.stack([q*np.cos(a),q*np.sin(a),r.uniform(.1,1.0,n)],1); V0=np.stack([np.cos(a)*r.uniform(1.5,5,n),np.sin(a)*r.uniform(1.5,5,n),r.uniform(.2,2.2,n)],1); sparks(P0,V0,26+r.exponential(7,n),r.uniform(.5,1.3,n),N,.0065,.004,2.0,1.6,'puff',((.62,.72,.92),(.50,.62,.90),(.3,.4,.7)),.55)
    moon(900,(6,8,8)); area('kick',(-2.6,-3.2,1.6),(0,-.3,.8),1.2,60,(.55,.72,1)); cam=camera(50,1.8); cam_path(cam,N,lambda f:((lerp(-.55,-.30,prog(f,1,N)),lerp(-3.45,-3.1,prog(f,1,N)),1.32),(.10,-.15,.86),0,50),lambda f:(.05,-.25,1.0))
@shot('a04',60)
def a04(sc,N):
    """off the jetty, low over black glass"""
    sky2(); water(-.55,300,.7); jetty(-3.2,3.2,5.0,10.6,0,[(-3.1,5.1,.7),(3.1,5.1,.7),(-3.1,10.5,.7),(3.1,10.5,.7)],2); [lampost(x_,y_,0,2.0,.42,yw,[(0,0.),(t_,0.),(t_+4,1.25),(t_+10,1.)]) for x_,y_,yw,t_ in((-2.9,5.2,180,4),(2.9,5.2,0,9),(-2.9,10.3,180,14),(2.9,10.3,0,18))]; c=Craft(lite=True,smear=True); c.spin(1,N); P=lambda f:V((lerp(-.3,.6,prog(f,1,N)),lerp(4.8,-2.6,smooth(prog(f,-8,N+6))),lerp(.10,.34,smooth(prog(f,1,34))))); animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(9*math.sin(math.pi*prog(f,1,N))),math.radians(-3),math.radians(14)))),[c.root]); pilot(c,'ivory',N,lambda f:FLY(f,head=(6,14,0),joy=0,laugh=0),.9,90)
    for i,(x,y,H,R_,k) in enumerate([(-24,62,17,7,'azure'),(-6,80,26,9,'teal'),(14,70,20,8,'azure'),(34,66,24,8,'teal')]): peak(x,y,-1.,H,R_,i+40,k,0.0,3)
    flakes_(4200,N,(-6,6,-7,12,-.4,5),3); moon(1400,(9,16,12)); rig(c,120,90); cam=camera(33,2.4); cam_path(cam,N,lambda f:((-1.5,-7.6,lerp(.18,.40,prog(f,1,N))),(P(f).x*.7,P(f).y,lerp(-.28,-.22,prog(f,1,N))),0,33),lambda f:P(f)+V((0,-.6,.8)))
@shot('a06',84)
def a06(sc,N):
    """silk carp leap over the aircraft"""
    sky2(); water(0,300,1.2); c=Craft(lite=True,smear=True); c.spin(1,N); P=lambda f:V((lerp(-1.6,1.9,prog(f,1,N)),lerp(1.2,-.4,prog(f,1,N)),1.05+.10*math.sin(f*.12))); animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(-4),math.radians(-9),math.radians(62)))),[c.root]); pilot(c,'ivory',N,lambda f:FLY(f,head=(14,-26,-6),laugh=1,joy=1 if f>40 else 0),.9,120)
    for i,(nm,t,x0,y0,dx,dy,H,L_,t0,T) in enumerate((('cA',(1,.085,.02),-4.4,.9,8.0,1.0,3.75,2.5,2,72),('cB',(1,.36,.045),6.4,4.6,-5.0,-1.2,2.5,1.9,26,60),('cC',(1,.70,.50),-3.7,-2.6,1.3,.4,.62,1.15,24,44),('cD',(1,.12,.03),-10.5,9.5,5.2,-1.2,3.9,2.2,10,70))):
        e,pp=carp(nm,t,(1,.42,.10) if i!=2 else (1,.16,.06),L_); u=lambda f:(f-t0)/T; X=lambda f:V((x0+dx*u(f),y0+dy*u(f),-1.0+(H+1.0)*4*u(f)*(1-u(f))))
        for f in range(0,N+2):
            d=(X(f+.5)-X(f-.5)).normalized(); e.location=X(f); e.rotation_mode='QUATERNION'; e.rotation_quaternion=(-d).to_track_quat('Y','Z')@Quaternion((0,1,0),.35*math.sin(f*.16+i)); e.keyframe_insert('location',frame=f); e.keyframe_insert('rotation_quaternion',frame=f)
        linear(e)
        for o in pp:
            md=o.modifiers.new('b','SIMPLE_DEFORM'); md.deform_method='BEND'; md.deform_axis='X'
            for f in range(0,N+2,3): md.angle=.75*math.sin(f*.13+i*1.3)-.35*(1-2*u(f)); md.keyframe_insert('angle',frame=f)
        l=link(bpy.data.objects.new('cl',bpy.data.lights.new('cl','POINT'))); l.parent=e; l.location=(0,-.1,0); l.data.color=(1,.36,.12); l.data.energy=70*L_; l.data.shadow_soft_size=.25; r=np.random.default_rng(i); n=700
        for k,(tt,sg) in enumerate(((t0+T*.5*(1-math.sqrt(1-1/(1+H))),1),(t0+T*.5*(1+math.sqrt(1-1/(1+H))),1))):
            p=X(tt); a=r.uniform(0,6.28,n); v=r.gamma(2.2,.62,n); sparks(np.tile([p.x,p.y,.02],(n,1))+np.stack([np.cos(a)*.16*L_,np.sin(a)*.10*L_,a*0],1),np.stack([np.cos(a)*v*.62+dx*.10,np.sin(a)*v*.62,v*r.uniform(1.0,2.5,n)],1),tt+r.exponential(1.6,n),r.uniform(.5,1.3,n),N,.012,.010,9.0,.3,f'spl{i}{k}',((1,.62,.32),(1,.50,.24),(.8,.35,.18)),1.6)
    r=random.Random(5); K_=[(r.uniform(-15,15),r.uniform(2,34),r.uniform(1.0,2.6)) for _ in range(26)]; L=[(cx+r.gauss(0,q*1.3),cy+r.gauss(0,q)) for cx,cy,q in K_ for _ in range(9)]; L=[(x,y) for x,y in L if not(-5.6<x<5.8 and -2.5<y<4.8)]+[(-3.0,-5.0),(-2.2,-4.5),(2.5,-4.6),(3.3,-3.9),(2.9,-3.3)]
    for i,(x,y,H,R_,k) in enumerate([(-24,60,17,7,'teal'),(-9,78,24,9,'azure'),(9,66,19,7,'jade'),(24,72,26,9,'azure'),(40,80,24,9,'teal'),(-42,76,25,9,'jade')]): peak(x,y,-1,H,R_,i+20,k,.05,4)
    float_lotus(L,0,None,(.8,2.2)); moon(900,(-6,14,10)); rig(c,150,80,gl=False); cam=camera(30,3.2); cam_path(cam,N,lambda f:((lerp(-.6,.5,prog(f,1,N)),-8.8,lerp(1.15,1.45,prog(f,1,N))),(lerp(-.2,.3,prog(f,1,N)),0,lerp(1.60,1.80,prog(f,1,N))),lerp(-2,2,prog(f,1,N)),30),lambda f:P(f)+V((0,-.3,.6)))
def trio(N,PP,YW,pw=(120,90,90),heads=None,rimk=1.0):
    c=Craft(lite=True,smear=True); p=Fleet('pro'); u=UrbanToy(); A_=[]
    for i,(o,sk,ps) in enumerate(((c,'ivory',SEATED),(p,'jade',PRO),(u,'rose',ON_URBAN))):
        o.spin(1,N,97); animate(1,N,lambda f:(setattr(o.root,'location',PP(f,i)),setattr(o.root,'rotation_euler',[math.radians(q) for q in YW(f,i)])),[o.root]); g=LampGoat(sk,.9 if i<2 else 1.0,pw[i]); g.o.parent=o.root; rig(o,rimk*140,rimk*40); g.act(N,lambda f:ps(**{**dict(sc=wave(f+i*7,1.2,1.0,4.2),head=(4+4*math.sin(f*.2+i),6*math.sin(f*.13+i*2),4*math.sin(f*.17+i)),laugh=.9,joy=1 if (f//26+i)%3==0 else 0,ear=(-10+8*math.sin(f*.9+i),-14)),**(heads(f,i) if heads else {})})); A_.append((o,g))
    return A_
@shot('a08',110)
def a08(sc,N):
    """a dragon wakes, hoop by hoop, round the three of them"""
    sky2(); cloudsea(-80,80,-6,170,-7.0,seed=3,night_=(.034,.075,.150)); d=LampDragon(160,.92,.60); CP=[(-60,86,-9),(-40,70,6),(-27,58,23),(-10,50,19),(3,44,6),(14,37,2.5),(23,31,9),(20,26,17.5),(8,22,17.2),(-4,19,13.0),(-11.5,15,8.2),(-11.0,10.5,4.2),(-6.8,7.2,3.7),(-2.2,5.6,5.0),(2.6,5.2,6.6),(8,7,7.5)]; T_=[0.]
    for a,b in zip(CP,CP[1:]): T_.append(T_[-1]+(V(b)-V(a)).length)
    path=lambda u:cat(list(zip(T_,CP)),clamp(u+T_[12]-1.0,0,T_[-1])) if u+T_[12]-1.0<T_[-1] else V(CP[-1])
    ph=lambda f:lerp(-7.0,4.5,prog(f,1,N)); d.follow(N,path,ph,span=120); d.light(lambda i,n:[(0,0.),(max(1,2+i*.36),0.),(max(2,2+i*.36+6),1.35),(2+i*.36+14,1.)],N)
    gl=area('dgl',(-3,20,2.2),(0,20,-8),16,0,(1,.30,.09)); power(gl,[(0,0),(8,700),(60,3600)]); gl.visible_glossy=False
    PP=lambda f,i:V(((.4,-4.0,4.3)[i]+lerp(-.5,.5,prog(f,1,N)),(1.2,4.0,2.8)[i],(.15,-.55,.75)[i]+.10*math.sin(f*.1+i*2))); trio(N,PP,lambda f,i:(-5,4*math.sin(f*.06+i),(24,30,16)[i]))
    for i,(x,y,H,R_,k) in enumerate([(-34,60,30,9,'azure'),(33,64,34,10,'jade'),(-14,96,40,12,'teal'),(18,110,44,13,'azure')]): peak(x,y,-9,H,R_,i+60,k,.8,4)
    moon(2600,(30,4,28)); cam=camera(27,5); cam_path(cam,N,lambda f:((lerp(-.8,.6,prog(f,1,N)),-9.0,lerp(.5,.9,prog(f,1,N))),(0,8,lerp(4.0,4.5,prog(f,1,N))),0,27),lambda f:(0,2.5,1))
@shot('a07b',64)
def a07b(sc,N):
    """the light reaches two more sleepers"""
    sky2(); water(-.55); jetty(-4.2,3.0,-1.7,4.4,0,[(-4.1,-1.6,.6),(2.9,-1.6,.6),(-4.1,4.3,.6),(2.9,4.3,.6)],4); u=UrbanToy(); p=Fleet('pro'); u.root.location=(.35,.3,.07); u.root.rotation_euler=(0,0,math.radians(20)); p.root.location=(-2.4,2.5,.07); p.root.rotation_euler=(0,0,math.radians(30)); [o_.__setattr__('hide_render',True) for o_ in u.smear+p.smear]
    for o_,sk,ps,t0,ph,sz in((u,'rose',ON_URBAN,10,0,1.0),(p,'jade',PRO,20,3,.9)):
        g=LampGoat(sk,sz,55); g.o.parent=o_.root
        def fn(f,ps=ps,t0=t0,ph=ph): up=smooth(prog(f,t0+3,t0+16)); return ps(lit=(1.15-.30*smooth(prog(f,t0+7,t0+20)))*smooth(prog(f,t0,t0+7)),lid=1-smooth(prog(f,t0+7,t0+12))+blink(f,t0+22),head=(lerp(-24,3,up)+3*math.sin(f*.2+ph)*up,lerp(6,-12,up),lerp(10,2,up)),ear=(lerp(30,-4,up),0),laugh=smooth(prog(f,t0+15,t0+21)),joy=1 if f>t0+28 else 0,sc=wave(f+ph,.5,.5,2.2))
        g.act(N,fn)
    r=random.Random(9); L=[(r.uniform(-20,20),r.uniform(6,60)) for _ in range(520)]; float_lotus(L,-.55,lambda q,i:[(max(0,(lambda t:t-1)(max(1,-14+q[1]*.6))),0. if q[1]>24 else 1.),(max(2,-14+q[1]*.6+5),1.)],(1.0,1.7)); rig(u,110,30,gl=False); rig(p,130,30)
    for i,(x,y,H,R_,k) in enumerate([(-26,64,20,8,'teal'),(-4,84,28,10,'azure'),(18,70,22,8,'jade'),(38,80,28,9,'azure')]): peak(x,y,-1,H,R_,i+140,k,0.0,4)
    flakes_(3200,N,(-5,5,-5,8,0,4),6); moon(1000,(8,12,10)).visible_glossy=False; cam=camera(40,2.4); cam_path(cam,N,lambda f:((lerp(1.9,1.3,prog(f,1,N)),lerp(-5.6,-5.1,prog(f,1,N)),1.45),(-.55,.6,.98),0,40),lambda f:(.35,.2,1.3))
@shot('a09',90)
def a09(sc,N):
    """the last lantern is the sun"""
    dv=sky2(); cs=cloudsea(-110,110,-4,230,-6.5,(0,1,.10),5,amp=2.6); o,wv=sunlamp(0,150,17,30); T=26; keysock(wv,[(0,0.),(T,0.)]+[(T+3*k,1.05*outq(k/12,2)) for k in range(1,13)]); keysock(dv,[(0,0.),(T+4,0.),(T+44,1.)])
    for n,q in SUNV: keysock(q,[(0,0.),(T+2,0.),(T+44,1.)])
    PP=lambda f,i:V(((0,-4.4,4.3)[i],(8,11,10.4)[i]+lerp(0,3.0,prog(f,1,N)),(1.0,2.2,1.7)[i]+lerp(0,1.2,prog(f,1,N))+.10*math.sin(f*.1+i*2))); trio(N,PP,lambda f,i:(-6,(0,-4,4)[i],180+(0,6,-6)[i]),(60,50,50)); l=area('sunl',(0,60,12),(0,0,2),22,1,(1,.42,.14)); power(l,[(0,0),(T+2,0),(T+40,26000)]); moon(700,(10,20,16))
    for i,(x,y,H,R_,k) in enumerate([(-50,90,26,9,'azure'),(48,96,28,10,'jade'),(-78,130,38,13,'teal'),(80,140,40,13,'azure')]): peak(x,y,-8,H,R_,i+80,k,.75,4)
    cam=camera(32); cam_path(cam,N,lambda f:((0,lerp(-4,-1.5,prog(f,1,N)),lerp(1.6,2.2,prog(f,1,N))),(0,60,lerp(7.0,7.8,prog(f,1,N))),0,32))
@shot('a10en',150)
def a10en(sc,N): a10(sc,N,'en')
@shot('a10',150)
def a10(sc,N,lang='zh'):
    """morning. the words go on the sun"""
    dv=sky2(1.); cs=cloudsea(-60,60,-6,200,-4.6,(0,1,.12),9,amp=2.2); [setattr(q,'default_value',1.) for n,q in SUNV]; o,wv=sunlamp(0,60,9.2,14.4); wv.default_value=1.3; title3(lang,0,54.4,9.6,3.75)
    PP=lambda f,i:V(((0,-4.75,4.7)[i],(-.2,4.6,4.2)[i],(-.22,.12,-.30)[i]+.10*math.sin(f*.1+i*2))); trio(N,PP,lambda f,i:(2*math.sin(f*.07),3*math.sin(f*.06+i),(28,30,-26)[i]),(50,40,40),None,.5); area('key',(-6,-9,7),(0,2,.4),6,1700,(1,.80,.62)); area('rimL',(-9,16,7),(0,2,0),8,4200,(1,.40,.13)); area('rimR',(9,16,7),(0,2,0),8,4200,(1,.40,.13))
    for q in(-1,1):
        for k_,(x_,t_) in enumerate(((13,4),(9.6,30),(15.5,62),(11.5,96))): ironflower(q*x_,26,-4.5,1500,t_,N,20+q*5+k_*40,15,.30,(q*-.05,0,1),(1.4,3.4),.034,gain=7)
    for i,(x,y,H,R_,k) in enumerate([(-26,46,15,6,'jade'),(27,50,17,6.5,'azure'),(-40,70,24,9,'teal'),(42,74,25,9,'jade')]): peak(x,y,-5,H,R_,i+80,k,.42,4)
    r=random.Random(3)
    for k_ in range(34):
        q=r.choice((-1,1)); y_=r.uniform(20,50); x_=q*r.uniform(.24*y_+3.0,.50*y_+4); o_=oval('red',r.uniform(.28,.46)*(1+y_/60),.92); z_=r.uniform(1,.30*y_+2); lit(o_,.95); v_=r.uniform(.25,.6); [(setattr(o_,'location',(x_+.2*math.sin(f_*.05+k_),y_,z_+v_*f_/24)),o_.keyframe_insert('location',frame=f_)) for f_ in range(0,N+2,10)]
    cam=camera(35,6); cam_path(cam,N,lambda f:((0,lerp(-9.0,-9.7,prog(f,1,N)),1.5),(0,20,lerp(3.3,3.5,prog(f,1,N))),0,35),lambda f:(0,0,.5))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('--f',default=''); ap.add_argument('--w',type=int,default=960); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--out',default=f'{SP}/prev/dawn'); ap.add_argument('--tag',default=''); a=ap.parse_args()
    fn,N=S[a.shot]; t0=time.time(); sc=reset(a.w,round(a.w*9/16),spp=a.spp,bounces=4); sc.cycles.diffuse_bounces=1; sc.cycles.glossy_bounces=2; sc.cycles.adaptive_min_samples=4; sc.cycles.transparent_max_bounces=32; sc.render.motion_blur_shutter=.40; fn(sc,N); print('build',round(time.time()-t0,1),flush=True)
    d=f'{a.out}/{a.shot}{a.tag}'; os.makedirs(d,exist_ok=True)
    for f in ([int(q) for q in a.f.split(',')] if a.f else range(1,N+1)):
        p=f'{d}/{f:04d}.exr'
        if os.path.exists(p) and not a.tag: continue
        t0=time.time(); sc.frame_set(f); sc.render.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('F',a.shot,f,round(time.time()-t0,1),flush=True)
