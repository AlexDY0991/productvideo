"""Spring film, second cut: "let's go and pay a New Year call". 144 BPM, one beat = 10 frames. A seat without a goat = parked, rotors still."""
FEST=dict(sky=((.50,.006,.008),(.98,.11,.030)))
def flat(geo,m,e,th,x=0,y=0,z=0,name='flat'): o=sheet(geo,m,e,th,name,.002); o.rotation_euler.x=-math.pi/2; o.location=(x,y,z); return o
def sky_(mm,sun=(0,24,9.0,3.9),e=2.5,col=(1,.47,.105),amb=.34):
    w=bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value=(1,.86,.76,1); w.inputs[1].default_value=amb
    bg=sheet(box(-80,-20,80,50),paper('skyf',*FEST['sky'],(0,17),trans=0,fib=.4),mm['gold'],.02,'sky',.01); bg.location.y=36; x,y,z,R=sun; n0=set(bpy.data.objects); l=glow('skyl',(x,y+4,z-2),(x,36,z+4),20,4600,(1,.72,.46)); s=sun_disc(mm,x,y,z,R,e,col); c=bpy.data.collections.new('nosun')
    for o in set(bpy.data.objects)-n0:
        if o.type=='MESH': c.objects.link(o)
    for k in c.collection_objects: k.light_linking.link_state='EXCLUDE'
    l.light_linking.receiver_collection=c; return s
CREAM=((.98,.90,.74),(.96,.62,.32)); HILL=[((.06,.46,.36),(.030,.24,.20)),((.86,.30,.10),(.80,.12,.04)),((.80,.10,.030),(.72,.05,.02)),((.66,.028,.014),(.60,.02,.010))]
def hills(mm,x0=-16,x1=16,H=-1.2,seed=5,ys=(12,15,18,21),hs=(2.4,3.8,5.0,5.8)):
    """plain layered silhouettes with a gilded crest, so nothing competes with the goats"""
    for i,(y,h) in enumerate(zip(ys,hs)):
        g,f=mountain(x0-8-y,x1+8+y,H-4-.1*y,rand_peaks(seed+i*11,x0-6-y*.8,x1+6+y*.8,3.6+.30*y,H+h,0,2.1+.13*y),seed+i*7,rough=.45,cuts=False); top,bot=HILL[i%4]; o=sheet(g,paper(f'hl{i}',top,bot,(H-1,H+h+1.5),trans=.1,fib=.6),mm['gold'],.05,f'hl{i}',.006); o.location.y=y
        glow(f'hb{i}',((x0+x1)/2,y+1.5,H+h-1.6),((x0+x1)/2,y+3.0,H+h+2.4),x1-x0+16+y,(x1-x0+14+y)*(8+2.2*y)*.8,(1,.72,.42),sy=.9)
def ground(mm,carpet=None,ring=True,z=0):
    P=paper('stone',(.93,.70,.44),trans=0,fib=.6); L=[]
    for k in range(-14,15): L.append(box(-16,k*1.1-.010,16,k*1.1+.010)); L+=[box(j*2.2+(1.1 if k%2 else 0)-.010,k*1.1,j*2.2+(1.1 if k%2 else 0)+.010,(k+1)*1.1) for j in range(-7,8)]
    flat(box(-60,-20,60,24),paper('stoned',(.62,.34,.16),trans=0),mm['gold'],.01,z=z-.030); flat(box(-16,-15,16,15).difference(unary_union(L)),P,mm['gold'],.02,z=z-.012)
    if ring:
        g=[Point(0,0).buffer(3.05,48).difference(Point(0,0).buffer(2.86,48)),Point(0,0).buffer(2.70,48).difference(unary_union([Point(0,0).buffer(1.05,32)]+[poly(p) for k in range(12) for p in xf([drop((0,1.25),90,1.25,.52)],1,30*k)]))]; flat(unary_union(g),mm['fu'],mm['gold'],.02,z=z+.002)
    if carpet: x0,x1,y0,y1=carpet; b=box(x0,y0,x1,y1); flat(b,mm['fu'],mm['gold'],.02,z=z+.004); flat(b.buffer(-.10).difference(b.buffer(-.15)),mm['leaf'],mm['leaf'],.006,z=z+.017); flat(b.buffer(-.20).difference(b.buffer(-.22)),mm['leaf'],mm['leaf'],.006,z=z+.017)
def yard(mm,N,dark=False,garl=True,wide=1.0,far=True):
    """a courtyard on New Year's Day: houses on three sides, lantern strings, hills and a big sun"""
    house(mm,4.2,2.1,1.15,(-5.0*wide,6.2,0),14,1.25,signs=('三羊开泰春来早','一路高飞喜事多')); house(mm,4.2,2.1,1.15,(5.0*wide,6.2,0),-14,1.25,signs=('瑞雪丰年人长久','春风得意福满门')); house(mm,3.2,1.8,1.0,(-7.7*wide,2.0,0),48,1.2,'cream'); house(mm,3.2,1.8,1.0,(7.7*wide,2.0,0),-48,1.2,'cream')
    if garl:
        garland(mm,(-6.2*wide,3.4,5.0),(6.2*wide,3.8,5.2),9,1.0,.24,N,1); garland(mm,(-6.6*wide,.6,4.6),(-.6,4.4,5.2),6,.6,.20,N,5); garland(mm,(6.6*wide,.6,4.6),(.6,4.4,5.2),6,.6,.20,N,9)
    if far: hills(mm)
def puff():
    b=bpy.data.materials['cloud'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.82,.60,1); b.inputs['Emission Strength'].default_value=.30
def sunny(x=0,z=0,k=1.0,y=0):
    daylights(x,z,k)
    for o in bpy.data.objects:
        n=o.name.split('.')[0]
        if o.type=='LIGHT' and n in('key','rim','cool','top','und'): o.location+=V((0,y,0)); o.data.color=dict(key=(1,.94,.86),rim=(1,.74,.44),cool=(.80,.90,1),top=(1,.97,.94),und=(1,.66,.42))[n]; o.data.energy*=dict(key=1.05,rim=1.7,cool=.9,top=.8,und=.55)[n]
def boom(mm,L,N,life=70):
    if 'fwj' not in mm: mm['fwj']=shine('fwj',.55,(.06,.85,.50)); mm['fwp']=shine('fwp',.9,(1,.10,.16)); [setattr(mm[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'],'default_value',.15) for k in('fwj','fwp')]; mm['fwj'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.05,.55,.36,1); mm['fwp'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.08,.12,1)
    C=[('fw1','fwp','fw2'),('fw2','fwj','fw1'),('fwp','fw1','fw2'),('fw1','fw3','fwj')]
    for i,(x,y,z,R,t) in enumerate(L): firework(x,y,z,R,t,[mm[c] for c in C[i%4]],N,int(t)+i,life=life)
def cannon(mm,N,p,n=60,t0=0,vel=(0,-3,6),spr=1.6,seed=0,size=(.03,.08),g=2.6,floor=None,cols=('fu','leaf','leaf','pink','goldp')):
    """confetti gun: a burst with air drag, then a slow fall"""
    r=random.Random(seed); 
    for i in range(n):
        o=inst(mesh_('cf'+(c:=r.choice(cols)),lambda:([(-.5,0,-.32),(.5,0,-.32),(.5,.16,.32),(-.5,.16,.32)],[(0,1,2,3)],mm[c])),None,(0,0,0),s=.001); v=V([vel[k]+r.gauss(0,spr) for k in range(3)]); s=r.uniform(*size); w=[r.uniform(-8,8) for _ in range(3)]; q=V(p)+V([r.gauss(0,.08) for _ in range(3)]); td=t0+r.uniform(0,2.5); dr=r.uniform(1.6,2.8)
        for f in sorted(set([max(0,int(td)-1),int(td)]+list(range(int(td)+1,N+3,3))+[N+1])):
            if f<int(td)-1: continue
            t=max(0,(f-td)/24); e=(1-math.exp(-dr*t))/dr; z=q.z+v.z*e-g/dr*(t-e)*.62; o.location=(q.x+v.x*e+.05*math.sin(t*5+i),q.y+v.y*e,z if floor is None else max(z,floor+.012)); o.rotation_euler=[a*t for a in w]; o.scale=(s if f>=td else .001,)*3
            for ch in('location','rotation_euler','scale'): o.keyframe_insert(ch,frame=f)
        linear(o)
def park(c):
    """rotors at rest"""
    for o in c.smear: o.hide_render=True
    if c.props:
        for i,o in enumerate(c.props): o.hide_render=False; o.rotation_euler.z=math.radians(i*37+15)
    return c
def pro_parked():
    p=Fleet('pro'); ref=[o for o in bpy.data.objects if o.name.startswith('prop_') and o.type=='MESH' and o.data]
    if not ref:
        with bpy.data.libraries.load(f'{LIB}/st_lite.blend') as (a,b): b.objects=[n for n in a.objects if n.startswith('prop_')][:1]
        ref=b.objects
    toy(ref); 
    for i,s in enumerate(p.smear): s.hide_render=True; o=link(bpy.data.objects.new('pp',ref[0].data)); o.parent=p.root; o.location=s.location; o.rotation_euler.z=math.radians(i*41+20)
    return p
def GOAT(coat,hair,mm): g=Goat3D(coat,hair,1.0); bib(g,mm); return g
def dancer(coat,par,N,fn,hair=.6): g=GOAT(coat,hair,fmats.last); g.act(N,fn); g.o.parent=par; return g
def joybeat(b): return 1 if (int(b)%4)>1 else 0
# ---------------------------------------------------------------- 1. drums on the door, the door flies open, three goats are already dancing
@shot('p01',160)
def p01(sc,N):
    mm=fmats(); GY=-7.2; sky_(mm); ground(mm,(-1.5,1.5,-15,-3.2)); yard(mm,N); OPEN=31
    X=2.25; H=4.55; wl=box(-16,0,16,5.4).difference(box(-X-.05,-1,X+.05,H)); w=sheet(wl,mm['cream'],mm['gold'],.16,'wall'); w.location.y=GY+.1
    for q in(-1,1):
        put(box(-.21,0,.21,5.2),mm['pillar'],mm['gold'],.40,None,(q*(X+.26),GY-.02,0)); lathe('base',[(.0,.0),(.36,.0),(.38,.10),(.30,.22),(.27,.30),(0,.30)],[mm['ivory']],None,(q*(X+.26),GY-.12,0),40); couplet(mm,None,(q*(X+.26),GY-.26,4.36),'三羊开泰春来早' if q<0 else '一路高飞喜事多',.40,.50); o=lantern(.50); o.location=(q*4.05,GY-.75,3.55); o2=lantern(.50); o2.location=(q*5.55,GY-.9,3.35)
        for l_,z_ in((o,3.55),(o2,3.35)): animate(1,N,lambda f,l_=l_,q=q,z_=z_:setattr(l_,'rotation_euler',(math.radians(4*math.sin(f*.5)*math.exp(-((f-1)%10)/6) if f<60 else 3*math.sin(f*.2)*.02),math.radians(q*3*math.sin(f*.23+z_)),z_)),[l_])
        plum(mm,(q*5.5,GY-1.1,-.1),3.6,90+q*20,seed=11+q,dens=.85)
    put(box(-X-.5,H,X+.5,5.35),mm['verm'],mm['gold'],.30,None,(0,GY-.06,0)); couplet(mm,None,(0,GY-.26,H+.42),'新春大吉',.62,.80,False); R_,Wd,top=roofgeo(6.6,1.35,.42,.5); put(R_,mm['jade'],mm['gold'],.05,None,(0,GY-.55,5.30)); put(U(*[circle((-Wd*.96+Wd*1.92*i/46,.03+.42*abs(-.96+1.92*i/46)**4.2),.075,18) for i in range(47)]),mm['jaded'],mm['gold'],.05,None,(0,GY-.60,5.30))
    leaves=[]
    for q in(-1,1):
        h=grp((q*X,GY,0)); leaves.append((h,q)); g=grp((0,0,0),0,h); put(box(-X+.012 if q>0 else 0,.05,0 if q>0 else X-.012,H-.02),mm['verm'],mm['gold'],.11,g); fu(mm,g,(-q*X*.5,-.09,2.62),.72)
        S_=mesh_('studg',lambda:(*ball((0,0,0),(1,1,1),14,10),mm['gold']))
        for i in range(6):
            for z in(.32,.70,1.08,4.18,3.86): inst(S_,g,(-q*(.24+.355*i),-.07,z),s=.062)
        for a in range(2): lathe('ringp',[(0,.03),(.10,.03),(.17,.012),(.19,0)],[mm['gold']],g,(-q*(X-.30),-.06,1.72),36).rotation_euler.x=math.pi/2 if a==0 else math.pi/2
        V_,F=tube([(.125*math.sin(t),0,-.125*math.cos(t)) for t in np.linspace(0,2*math.pi,33)],np.full(33,.018),10); me=bpy.data.meshes.new('rg'); me.from_pydata([tuple(v) for v in V_],[],F); me.materials.append(mm['gold']); me.polygons.foreach_set('use_smooth',[True]*len(F)); inst(me,g,(-q*(X-.30),-.115,1.60))
    HIT=(1,11,21,26)
    def door(f):
        a=sum(9.0*(1+.35*i)*abs(math.sin((f-t)*.95))*math.exp(-(f-t)/3.2) for i,t in enumerate(HIT) if f>=t); v=f-OPEN
        if v>0: a=0 if v<0 else 112*(1-math.exp(-v/4.2)*math.cos(v*.33))
        for h,q in leaves: h.rotation_euler.z=math.radians(-q*a*1.0); h.location.y=GY+(.025*math.sin(f*2.6)*sum(math.exp(-(f-t)/2.5) for t in HIT if f>=t) if v<=0 else 0)
    animate(1,N,door,[h for h,_ in leaves])
    fl=glow('flood',(0,GY+2.6,2.4),(0,GY-6,1.6),4.2,0,(1,.78,.44)); power(fl,[(1,3400),(OPEN,3400),(OPEN+3,3000),(OPEN+12,1500),(66,500),(84,0)])
    for t in HIT: cannon(mm,N,(0,GY-.1,2.3),16,t,(0,-1.4,1.2),1.1,int(t),(.02,.05))
    for q in(-1,1): cannon(mm,N,(q*1.0,GY+.4,.8),110,OPEN+1,(q*-.3,-7.5,6.4),2.1,31+q,(.035,.085)); cannon(mm,N,(q*3.0,-1.6,.2),90,92,(q*-.8,-.6,7.2),1.4,41+q,floor=0); cannon(mm,N,(q*3.0,-1.6,.2),80,132,(q*-.8,-.6,7.2),1.4,51+q,floor=0)
    for i,(c,x,h,st) in enumerate((('gold',-1.85,.62,0),('white',0,.98,1),('brown',1.85,.62,2))): drum(mm,(x,.25*abs(x),0),.66,h); dancer(c,grp((x,.25*abs(x),h)),N,lambda f,st=st:PARTY(f,0,(st+max(0,int((f-1)//40)))%3,at=(0,0,0),joy=joybeat(bt(f)+st)),.5)
    garland(mm,(-5.4,-3.0,4.5),(5.4,-3.0,4.7),8,1.0,.23,N,3); boom(mm,[(-6.6,17,8.7,2.7,68),(7.0,17,8.9,2.8,78),(-9.6,17,9.4,2.6,92),(9.8,17,9.6,2.6,106),(-5.4,18,9.8,2.5,122),(6.0,18,10.0,2.6,136)],N,72); confetti(mm,120,N,(-5,5,-4.5,3,0,8),7,fall=1.0)
    sunny(0,.6,1.0,-.4); glow('gk',(-4,GY-7,6),(0,GY,2.4),3.0,980,(1,.92,.82)); glow('gk2',(6,GY-6,2.5),(0,GY,2.6),2.0,420,(1,.70,.45)); cam=camera(34,.5)
    def cf(f):
        k=sum(.16*(1-math.exp(-(f-t)/2.2)) for t in HIT if f>=t); u=smoother(prog(f,OPEN-3,92)); v=smooth(prog(f,86,N+14)); y=lerp(-17.3+k*1.5,-5.75,u)+.75*v; return V((lerp(0,1.15,v),y,lerp(2.86,1.62,u)+.10*v+.020*math.sin(f*2.7)*sum(math.exp(-(f-t)/2.2) for t in HIT if f>=t)*(1-u))),V((lerp(0,.10,v),0,lerp(2.80,1.93,u))),lerp(0,-1.6*math.sin(math.pi*prog(f,OPEN,92)),1),lerp(34,33,u)
    cam_path(cam,N,cf,focus=lambda f:(0,lerp(GY-.2,0,smooth(prog(f,OPEN,60))),1.8))
# ---------------------------------------------------------------- 2. firecrackers
def COVER(f,seed=0,**k):
    """hooves over the ears, eyes shut, laughing, bouncing"""
    b=bt(f); u=hop_(b*2,.8); sh=math.sin(f*1.9+seed); P=PARTY(f,0,0,amp=.35); P.update(fL=(.245,-.31,1.36+.03*u),fR=(-.245,-.31,1.36+.03*u),ff=(30,30),fk=(1,.1,-.5),joy=1,laugh=.75+.25*u,head=(6+5*sh*.6,8*math.sin(f*.31+seed),5*sh),ear=(44,0)); P['hip']=(P['hip'][0],P['hip'][1],P['hip'][2]-.02+.03*u); P.update(k); return P
@shot('p03',40)
def p03(sc,N):
    mm=fmats(); sky_(mm,(1.6,24,6.6,4.0)); ground(mm); yard(mm,N,garl=False); scatter(mm,240,-3.5,3.5,-2.6,2.5,0,3)
    for q in(-1,1): crackers(mm,N,q*1.12,-.42+.30*(q>0),2.62,56,t0=-7+3*(q>0),rate=.80,seed=4+q,floor=0,R=.050,sh=6); l=glow('fl',(q*1.0,-.6,1.5),(0,0,1.2),.5,0,(1,.62,.26)); r=random.Random(q); power(l,[(f,r.choice((15,60,110,30))) for f in range(1,N+2,2)])
    smoke(mm,N,[(-1.5,.5,.10,.95,-8),(1.55,.6,.02,1.0,-14),(-2.1,.9,.0,1.1,4),(2.2,.9,.1,1.0,10)]); dancer('white',grp((0,-.1,0)),N,lambda f:COVER(f,at=(0,0,0)),1.0)
    for c,x,y,st in(('gold',-1.15,1.9,1),('brown',1.25,2.0,2)): dancer(c,grp((x,y,0),12 if x<0 else -12),N,lambda f,st=st:PARTY(f,0,st,at=(0,0,0),joy=1),.5)
    boom(mm,[(-7.5,17,8.4,3.0,-18),(8.2,17,9.2,3.2,-6),(-3.8,18,11.6,2.4,8),(4.4,18,11.6,2.5,22)],N,80); sunny(0,.5,.70); cam=camera(44,.32); cam_path(cam,N,lambda f:((lerp(.55,.15,prog(f,1,N))+.012*math.sin(f*2.3),lerp(-4.3,-3.55,smooth(prog(f,1,N))),1.28+.010*math.sin(f*2.9)),(0,0,lerp(1.18,1.20,prog(f,1,N))),lerp(-2,1.5,prog(f,1,N)),44),focus=lambda f:(0,-.45,1.25))
# ---------------------------------------------------------------- 3. three drummers
@shot('p04',40)
def p04(sc,N):
    mm=fmats(); sky_(mm,(3.4,24,6.6,4.0)); ground(mm); yard(mm,N,far=True); H=.78; r=random.Random(9)
    for c,x,y,yaw,off in(('gold',0,0,8,0),('white',-2.05,1.5,20,0),('brown',2.15,1.5,-14,0)):
        drum(mm,(x,y,0),.72,H); g=dancer(c,grp((x+.10*math.sin(math.radians(yaw)),y+.80,.24),yaw),N,lambda f:BEATDRUM(f,at=(0,0,0)),1.0 if c=='gold' else .5); sticks(g,mm); put(box(-.6,-.35,.6,.35),mm['lac'],mm['gold'],.23,None,(x,y+1.0,.115)).rotation_euler.x=math.pi/2
        for i in range(26 if x==0 else 12):
            o=inst(mesh_('cf'+(k:=r.choice(('fu','leaf','goldp'))),lambda:([(-.5,0,-.32),(.5,0,-.32),(.5,.16,.32),(-.5,.16,.32)],[(0,1,2,3)],mm[k])),None,s=r.uniform(.025,.055)); a=r.uniform(0,6.28); q=.55*math.sqrt(r.random()); h=r.uniform(.12,.55); w=[r.uniform(-2,2) for _ in range(3)]; 
            def fn(f,o=o,a=a,q=q,h=h,w=w,x=x,y=y): b=((f-1)/5)%1; n=int((f-1)//5); o.location=(x+q*math.cos(a)+.03*math.sin(n*2.1+a),y+q*math.sin(a),H+.02+h*(.55+.45*math.sin(n*1.7+a*3))*4*b*(1-b)); o.rotation_euler=[c_*(n+b)*1.5 for c_ in w]
            animate(1,N,fn,[o])
    boom(mm,[(-8,17,9.6,3.2,-16),(9.5,17,10.4,3.2,-4),(-3.4,18,12.8,2.5,10),(5.5,18,13.4,2.4,24)],N,80); confetti(mm,90,N,(-4,4,-2.5,3,0,6),5,fall=1.0); sunny(0,.6,.95); cam=camera(38,.36); cam_path(cam,N,lambda f:((lerp(1.30,.45,smooth(prog(f,-6,N+4))),lerp(-3.05,-2.62,prog(f,1,N)),lerp(1.10,1.52,smooth(prog(f,-4,N+4)))+.008*math.sin(f*2.5)),(.04,.2,lerp(1.24,1.28,prog(f,1,N))),lerp(3,-1.5,prog(f,1,N)),38),focus=lambda f:(0,.35,1.2))
# ---------------------------------------------------------------- 4. three seats, three goats
FL3=(('st',(0,1.7,0),-10),('pro',(-3.55,2.5,0),28),('urban',(3.45,2.4,0),-24))
def fleet3(parked=True):
    c=craft_toy(lite=True,smear=not parked); p=pro_parked() if parked else Fleet('pro'); u=UrbanToy(); O=[c,p,u]
    if parked: park(c); park(u)
    for o,(k,l,y) in zip(O,FL3): o.root.location=l; o.root.rotation_euler=(0,0,math.radians(y))
    return O
@shot('p05',50)
def p05(sc,N):
    mm=fmats(); sky_(mm); ground(mm,(-5.6,5.6,-.1,4.6),ring=False); yard(mm,N,wide=1.12); fleet3(); scatter(mm,160,-5,5,-6,0,0,8)
    for c,(x,y),(x1,y1),z1,t0 in(('white',(-.25,-4.9),(-.05,1.75),.55,0),('gold',(-2.6,-4.5),(-3.5,2.4),.75,5),('brown',(2.5,-4.6),(3.4,2.45),.50,9)):
        L_=math.hypot(x1-x,y1-y); g=grp((x,y,0),math.degrees(math.atan2(y1-y,x1-x))); go=GOAT(c,.7,mm); go.o.parent=g; mid=(L_*.40,0)
        def fn(f,t0=t0,L_=L_,z1=z1,mid=mid):
            f0=4+t0; 
            if f<f0: b=bt(f); return idle(f,at=(0,0,0),face=90,hip=(0,.30,.57+.03*hop_(b*2)),head=(8,0,6*math.sin(f*.8)),laugh=.6,tail=(20,30*math.sin(f*1.3)))
            if f<f0+22: return hop3((f-f0)/22,(0,0),mid,1.0,1.0,f)
            return hop3((f-f0-22)/27,mid,(L_,z1),1.0,1.35,f)
        go.act(N,fn)
    boom(mm,[(-9,17,10.0,3.2,-20),(9.4,17,10.6,3.4,-6),(-4.6,18,13.2,2.6,10),(5.0,18,13.4,2.6,26),(0,18,15.0,2.2,38)],N,80); confetti(mm,140,N,(-6,6,-6,3,0,7),17,fall=1.0); sunny(0,.6,.95,-1.0); glow('kl',(-7,-4,5),(-3.4,2.4,1),2.4,420,(1,.88,.72)); glow('kr',(7,-4,5),(3.4,2.4,1),2.4,420,(1,.88,.72)); glow('fg',(-3,-9.5,4.5),(0,-3.5,.8),2.4,240,(1,.92,.84))
    cam=camera(33,.5); cam_path(cam,N,lambda f:((lerp(.9,.2,smooth(prog(f,1,N))),lerp(-9.6,-7.45,smooth(prog(f,4,N+2))),lerp(1.5,1.9,smooth(prog(f,1,N)))),(0,0,lerp(1.35,1.55,smooth(prog(f,1,N)))),lerp(-1.5,0,prog(f,1,N)),33),focus=lambda f:(0,lerp(-4.2,1.2,smooth(prog(f,6,40))),1.1))
# ---------------------------------------------------------------- 5. Urban: stands in the middle, back on the backrest
def rotor(c,N,t0,p=2.3):
    """real blades (or louvre-hidden smears) that start from rest at t0"""
    if c.props:
        def spin(f):
            for i,o in enumerate(c.props): o.rotation_euler.z=math.radians((1 if i%2 else -1)*(i*37+15+1.5*max(0,f-t0)**p))
        animate(1,N,spin,c.props)
    else:
        for o in c.smear: keyval(o,'hide_render',[(0,True),(t0+6,False)]); const(o)
        c.spin(1,N,97)
@shot('p06',50)
def p06(sc,N):
    mm=fmats(); sky_(mm,(3.6,24,6.4,4.2)); ground(mm); yard(mm,N); u=UrbanToy(); LAND=8; ON=24; rotor(u,N,ON); dip=lambda f:-.05*math.sin(clamp((f-LAND)/9)*math.pi)*math.exp(-max(0,f-LAND)/7) if f>LAND else 0
    animate(1,N,lambda f:(setattr(u.root,'location',(0,0,.02+dip(f)+.007*math.sin(f*2.1)*prog(f,ON,N))),setattr(u.root,'rotation_euler',(math.radians(-30*dip(f)),0,math.radians(20)))),[u.root]); g=GOAT('brown',1.0,mm); g.o.parent=u.root
    def fn(f):
        S_=ON_URBAN(); up=lambda q,l:(q*lerp(.40,.285,l),lerp(-.34,-.245,l),lerp(1.62,1.375,l))
        if f<=LAND:
            v=prog(f,-3,LAND); h=1.05*(1-v**1.7); t=lambda p:(p[0],p[1],p[2]+h); return {**S_,'hip':t((0,.035,.975)),'fL':t(up(1,0)),'fR':t(up(-1,0)),'hL':t((.19,-.10,DECK+.05*(1-v))),'hR':t((-.19,-.02,DECK+.10*(1-v))),'head':(-12,-6,0),'ear':(-46*(1-.3*v),0),'laugh':.9,'joy':0,'sc':wave(f,1,.9,5.0),'at':(0,0,0)}
        v=f-LAND; k=math.exp(-v/3.6); q=.10*math.sin(min(math.pi,v*.45))*math.exp(-v/7); back_=smooth(prog(v,3,9)); a=smooth(prog(v,5,10)); b=smooth(prog(v,9,14)); c_=look_at_cam(f,26,90,6); nod=6*math.sin(math.pi*2*prog(f,30,46)); bb=bt(f)
        return {**S_,'hip':(0,lerp(.035,.075,back_),.975-q),'pit':91-8*k,'fL':up(1,a),'fR':up(-1,b),'hL':(lerp(.19,.150,back_),lerp(-.10,-.045,back_),DECK+.006),'hR':(lerp(-.19,-.150,back_),lerp(-.02,-.045,back_),DECK+.006),'head':(-4-12*k*math.cos(v*.9)+10*c_-nod,lerp(lerp(0,(16 if v<9 else -16),smooth(prog(v,3,6))*(1-smooth(prog(v,13,17)))),-14,c_),4*math.sin(bb*math.pi)*c_),'ear':(30*k*math.cos(v*.95)+4,0),'laugh':lerp(.35,1,smooth(prog(f,25,30))),'joy':1 if 30<=f<46 else 0,'lid':blink(f,LAND+1,22),'sc':wave(f,1,.7,1.4+3*k),'tail':(-35,24*math.sin(f*.9)),'at':(0,0,0)}
    g.act(N,fn); boom(mm,[(-8,17,8.6,3.0,-14),(8.8,17,10.4,3.2,2),(-3.6,18,12.0,2.4,18),(5.4,18,13.2,2.4,32)],N,80); confetti(mm,90,N,(-3.4,3.4,-2.6,3,0,5.5),27,fall=1.0,wind=.5); scatter(mm,120,-3,3,-2.4,2,0,8); sunny(-.2,.5,.9); glow('hero',(-1.6,-4.4,2.6),(0,0,1.2),1.6,130,(1,.90,.80))
    cam=camera(40,.62); cam_path(cam,N,lambda f:((lerp(-.55,.10,smooth(prog(f,1,N))),lerp(-5.0,-3.75,smooth(prog(f,4,N))),lerp(1.65,1.55,smooth(prog(f,1,N)))),(0,0,lerp(1.18,1.20,smooth(prog(f,1,N)))),lerp(-1.5,1,prog(f,1,N)),40),focus=lambda f:(0,-.25,1.3))
# ---------------------------------------------------------------- 6. Dream ST: into the seat
@shot('p07',40)
def p07(sc,N):
    mm=fmats(); sky_(mm,(-3.4,24,5.4,3.9)); ground(mm); yard(mm,N); c=craft_toy(lite=False,smear=False); g=GOAT('white',1.0,mm); g.o.parent=c.root; LAND=8; ON=19; rotor(c,N,ON); dip=lambda f:-.055*math.sin(clamp((f-LAND)/8)*math.pi)*math.exp(-max(0,f-LAND)/7) if f>LAND else 0
    animate(1,N,lambda f:(setattr(c.root,'location',(0,0,.03+dip(f)+.006*math.sin(f*2.1)*prog(f,ON,N))),setattr(c.root,'rotation_euler',(math.radians(-60*dip(f)*.25),0,math.radians(38)))),[c.root])
    def fn(f):
        S_=SEATED()
        if f<=LAND:
            u=prog(f,-2,LAND); h=1.15*(1-u**1.6); w=smooth(prog(u,.45,1)); up=lambda k,z,o:mx(tuple(p+q for p,q in zip(S_[k],o)),S_[k],w); t=lambda p:(p[0],p[1],p[2]+h)
            return {**S_,'hip':t(S_['hip']),'pit':lerp(88,120,w),'fL':t(up('fL',0,(.05,-.10,.42))),'fR':t(up('fR',0,(-.05,-.10,.42))),'hL':t(up('hL',0,(.06,.02,-.10))),'hR':t(up('hR',0,(-.06,.02,-.10))),'head':(lerp(-16,-6,w),-6,0),'ear':(-46*(1-.3*u),0),'laugh':1,'sq':lerp(1,S_['sq'],smooth(prog(f,LAND-2.5,LAND+.2))),'sc':wave(f,1,.9,5.5),'at':(0,0,0)}
        v=f-LAND; k=math.exp(-v/4.5); q=.045*math.sin(min(math.pi,v*.55))*math.exp(-v/9); wr=6*math.sin(v*1.3)*math.exp(-abs(v-6)/3.5); grab=smooth(prog(v,5,10)); lift=lambda s_:(S_['f'+('L' if s_>0 else 'R')][0]*(1-.12*(1-grab)),S_['fL'][1]+.03*(1-grab),S_['fL'][2]+.10*(1-grab)*abs(math.sin(v*.8+s_))); c_=look_at_cam(f,15,70,ease=5); bb=bt(f)
        return {**S_,'hip':(S_['hip'][0]+.012*math.sin(v*1.3)*math.exp(-abs(v-6)/3.5),S_['hip'][1],S_['hip'][2]-q),'roll':wr*.6,'fL':lift(1),'fR':lift(-1),'head':(-2-14*k*math.cos(v*.9)+5*c_,-21*c_,wr-3*c_+5*math.sin(bb*math.pi)*c_),'ear':(34*k*math.cos(v*.95)+3,0),'lid':max(blink(f,LAND+1),.55*k if v<6 else 0),'laugh':lerp(.45,1,smooth(prog(f,16,21))),'joy':1 if f>=22 else 0,'sc':wave(f,1,.7,1.6+3*k),'at':(0,0,0)}
    g.act(N,fn); boom(mm,[(-9,17,8.2,3.0,-14),(7.4,17,9.0,3.2,-2),(-2.8,18,11.0,2.4,14),(3.6,18,12.4,2.4,26)],N,80); confetti(mm,80,N,(-3.2,3.2,-2.4,3,0,5),33,fall=1.0,wind=.5); sunny(-.2,.4,.62); glow('hero',(-1.8,-4.2,2.4),(0,0,.95),1.6,120,(1,.90,.80))
    cam=camera(48,.60); cam_path(cam,N,lambda f:((lerp(.10,-.02,smooth(prog(f,1,N))),lerp(-4.0,-3.55,smooth(prog(f,1,N))),lerp(1.12,.90,smooth(prog(f,4,N)))),(.02,0,lerp(1.02,.96,smooth(prog(f,1,10)))),lerp(1.5,-1,prog(f,1,N)),lerp(44,52,smooth(prog(f,6,N)))),focus=lambda f:(-.05,-.35,1.0))
# ---------------------------------------------------------------- 7. off we go
def crew(N,smear=True,hair=(.6,.45,.45)):
    mm=fmats.last
    c=craft_toy(); p=Fleet('pro'); u=UrbanToy(); A_=[(c,GOAT('white',hair[0],mm),SEATED),(p,GOAT('gold',hair[1],mm),PRO),(u,GOAT('brown',hair[2],mm),ON_URBAN)]
    for c_,g_,_ in A_: g_.o.parent=c_.root; c_.spin(1,N,97)
    return A_
def cheer(f,i,pose,yaw=0,**k):
    """in the air, laughing, heads swinging on the beat"""
    b=bt(f); return pose(at=(0,0,0),head=(4+5*math.cos(2*math.pi*b+i),yaw+7*math.sin(math.pi*b+i),8*math.sin(math.pi*b+i)),ear=(-10+10*math.sin(f*1.0+i),-16),laugh=.65+.35*math.sin(f*.5+i),joy=1 if (int(b)+i)%4>1 else 0,lid=blink(f,18+7*i),sc=wave(f+i*7,1.2,.95,3.8),**k)
@shot('p08',80)
def p08(sc,N):
    mm=fmats(); sky_(mm,(0,24,8.6,6.4)); ground(mm,(-5.6,5.6,-2.4,3.2),ring=False); yard(mm,N,garl=False,wide=1.25); garland(mm,(-8.2,3.4,5.0),(8.2,3.8,5.2),11,1.0,.24,N,1); A_=crew(N); O_=((0,-.4,0),(-2.95,1.0,0),(2.85,1.1,0)); YW=(20,34,-20); Z=lambda f,i:7.4*smoother(prog(f,-10+i*3,N+16+i*3))+.05*math.sin(f*.2+i)*prog(f,4,14)
    def fn(f):
        for i,(c_,g_,_) in enumerate(A_): t=prog(f,2+i*3,20+i*3); c_.root.location=V(O_[i])+V((0,0,.03+Z(f,i))); c_.root.rotation_euler=(math.radians(2.5*math.sin(f*.12+i)),math.radians(3*math.sin(f*.1+i*2)),math.radians(YW[i]+4*math.sin(f*.05+i)))
    animate(1,N,fn,[a[0].root for a in A_])
    for i,(c_,g_,p_) in enumerate(A_): g_.act(N,lambda f,i=i,p_=p_:cheer(f,i,p_,(-12,-22,16)[i]))
    L=[(-4.6,-1.6,1.2,.34),(4.5,-2.0,2.2,.36),(-5.2,1.6,3.8,.42),(5.4,1.8,4.8,.42),(-3.6,2.8,6.4,.46),(3.9,3.2,7.6,.44),(-6.6,4,7.8,.5),(6.8,4,2.0,.5),(1.2,4.6,8.6,.46),(-1.6,4.4,5.4,.42),(-4.4,-1.8,5.6,.34),(4.6,-1.4,7.0,.36)]; lanterns(L,N,1.0)
    for q in(-1,1): cannon(mm,N,(q*3.6,-2.0,.1),90,3,(q*-.6,.2,9.5),1.3,61+q); cannon(mm,N,(q*4.2,1.2,.1),80,34,(q*-.4,-.4,13.5),1.3,71+q)
    boom(mm,[(-9,17,9.0,3.2,-10),(9.4,17,10.4,3.4,2),(-5.4,18,14.4,3.0,14),(6.0,18,15.6,3.0,26),(-10.4,17,16.8,3.2,38),(10.8,17,17.8,3.2,48),(0,19,19.6,3.0,58)],N,76); confetti(mm,150,N,(-6,6,-4,4,0,12),37,fall=1.0); sunny(0,.6,1.0); glow('kl',(-6.4,-4,5),(-3.4,1.2,1.2),2.2,420,(1,.88,.72)); glow('kr',(6.4,-4,5),(3.2,1.2,1.2),2.2,420,(1,.88,.72)); follow_lights(lambda f:V((0,0,Z(f,0))),N,('key','rim','cool','top','und','kl','kr'))
    cam=camera(33,.5); cam_path(cam,N,lambda f:(V((lerp(-1.1,.7,smooth(prog(f,1,N))),lerp(-7.7,-7.0,prog(f,1,N)),lerp(.75,.95+7.4*smoother(prog(f,-10,N+16)),smooth(prog(f,4,46))))),V((0,0,lerp(1.25,1.45+7.4*smoother(prog(f,-10,N+16)),smooth(prog(f,1,36))))),lerp(2,-2,prog(f,1,N)),33),focus=lambda f:V((0,-.6,1+Z(f,0))))
# ---------------------------------------------------------------- 8. the dragon comes to play
@shot('p09',80)
def p09(sc,N):
    mm=fmats(); sky_(mm,(-1.0,26,8.6,4.6),amb=.40); hills(mm,-20,20,H=-4.6,seed=19,ys=(13,16,19,22),hs=(2.2,3.6,4.8,6.0)); A_=crew(N); F_=lambda f:V((lerp(-1.6,1.5,smooth(prog(f,-10,N+10))),0,1.2+.10*math.sin(f*.17))); O_=((.35,-.9,0),(-2.75,.9,.75),(3.05,1.0,.15)); YW=(FACE_R-62,FACE_R-50,FACE_R-60)
    def fn(f):
        for i,(c_,g_,_) in enumerate(A_): c_.root.location=F_(f)+V(O_[i])+V((.12*math.sin(f*.09+i*2),0,.12*math.sin(f*.14+i*1.7))); c_.root.rotation_euler=(math.radians(-5+3*math.sin(f*.13+i)),math.radians(5*math.sin(f*.11+i*2)),math.radians(YW[i]+4*math.sin(f*.06+i)))
    animate(1,N,fn,[a[0].root for a in A_])
    for i,(c_,g_,p_) in enumerate(A_): g_.act(N,lambda f,i=i,p_=p_:cheer(f,i,p_,(-10,-14,-12)[i]))
    d=Dragon(mm,n=58,R=.40,gap=.255); d.head.scale=(1.35,)*3; d.tail.scale=(1.2,)*3
    # it dives in from the left, sweeps past under the three, climbs on the right and closes the ring above them, face to camera
    K_=A(cr3([(-27,6,2.6),(-22,6,3.6),(-17.5,5.2,1.6),(-13,4.4,3.4),(-9.2,2.6,2.8),(-6.2,.4,3.0),(-4.2,-1.5,1.9),(-2.0,-2.7,.75),(.4,-2.9,.30),(2.9,-2.1,.85),(5.0,-.3,2.1),(4.9,2.2,3.4),(3.7,3.1,3.95),(1.9,2.6,3.95),(.65,.9,3.62),(.10,-1.1,3.25),(-.2,-3.8,3.0)],600)); K_=K_.reshape(-1,3); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K_,axis=0),axis=1))]; at=lambda x:float(s_[np.argmin(np.linalg.norm(K_-A(x),axis=1))]); a0,a1=at((-5.4,-.3,2.6)),at((.42,.2,3.48))
    path=lambda u:V([float(np.interp(a0+u,s_,K_[:,k])) for k in range(3)])
    d.follow(N,path,lambda f:(a1-a0)*prog(f,1,N+1),span=float(s_[-1]-a0))
    clouds(mm,[(-6.5,4.6,-1.6,6),(6.8,4.4,-1.2,6),(0,5.6,-1.8,7),(-11,10,2.2,9),(11,10,2.8,9),(-3,-3.0,-1.7,4.4),(4.6,-2.8,-1.5,4.2)],CREAM,drift=.9,N=N); puff(); lanterns([(-5.0,2.4,3.2,.4),(5.2,2.6,3.6,.42),(-3.4,4,-.6,.45),(3.0,4.4,4.6,.45),(-6.8,4.5,.6,.5),(7.0,5,.4,.5)],N,.6)
    boom(mm,[(-9.5,18,10.4,3.4,-12),(10,18,9.6,3.4,2),(-5.0,19,13.6,2.8,16),(6.6,19,13.8,2.8,30),(-11,18,6.6,3.0,44),(11.6,18,13.4,3.0,56)],N,76); confetti(mm,130,N,(-6,6,-3.5,4,-1,8),47,fall=.9,wind=-.9); sunny(0,1.6,1.15,-.5); glow('dk',(5,-7,6),(1,1,2),3.0,620,(1,.90,.78)); glow('du',(-3,-7,-1.5),(0,-1,1.6),3.0,260,(1,.70,.42)); cam=camera(34,.5); cam_path(cam,N,lambda f:((lerp(-.7,.9,smooth(prog(f,1,N))),lerp(-8.6,-7.8,smooth(prog(f,1,N))),lerp(1.5,2.3,smooth(prog(f,1,N)))),(lerp(-.2,.5,smooth(prog(f,1,N))),0,1.85),lerp(-2.5,2,prog(f,1,N)),34),focus=lambda f:F_(f)+V((.3,-1.0,1.0)))
# ---------------------------------------------------------------- 9. straight at us
@shot('p10',60)
def p10(sc,N):
    mm=fmats(); sky_(mm,(-3.6,24,7.2,4.0),amb=.40); hills(mm,-18,18,H=-4.4,seed=71); c=craft_toy(); c.spin(1,N,97); g=GOAT('white',.9,mm); g.o.parent=c.root; P=lambda f:V((lerp(-1.6,.12,smooth(prog(f,-6,N-8))),lerp(5.2,-4.55,smooth(prog(f,-14,N-6))),lerp(.1,.78,prog(f,1,N))+.07*math.sin(f*.2)))
    animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(8*(1-smooth(prog(f,30,N)))),math.radians(lerp(-10,4,smooth(prog(f,1,N)))),math.radians(lerp(22,38,smooth(prog(f,8,44))))))),[c.root])
    wink=lambda f:1 if 40<=f<54 else 0
    g.act(N,lambda f:SEATED(at=(0,0,0),head=(3+4*math.cos(2*math.pi*bt(f))*(1-wink(f)),lerp(-6,-24,smooth(prog(f,12,36))),lerp(6*math.sin(math.pi*bt(f)),-12,smooth(prog(f,36,41)))),ear=(-12+9*math.sin(f*1.05),-20),laugh=.65+.35*wink(f),joy=(0,1) if wink(f) else 0,lid=blink(f,15),sc=wave(f,1.2,1.0,4.2)))
    clouds(mm,[(-6,9.5,-1.4,6),(6,9.0,-1.0,6.4),(0,11,-2,8)],CREAM,drift=.4,N=N); puff(); sunny(0,.6,1.0); follow_lights(P,N,('key','rim','cool','top','und')); lanterns([(-4.4,-2.0,-1.2,.42),(4.2,-2.6,-.6,.46),(-3.2,1.6,1.7,.46),(3.6,2.4,-.6,.50),(-5.4,4.6,-.4,.55),(5.6,5.6,2.2,.55),(1.6,6.4,3.1,.5),(-1.8,8.6,3.6,.55),(-6.8,8.2,3.2,.6),(7.8,9.6,.4,.6),(-2.4,-4.9,-1.0,.26),(2.5,-4.8,1.0,.26)],N)
    boom(mm,[(-9,18,9.4,3.2,-10),(8.8,18,8.6,3.4,4),(3.6,19,12.6,2.8,18),(-5.0,19,13.0,2.6,32),(11,18,12.4,3.0,44)],N,76); confetti(mm,120,N,(-6,6,-6,5,-1,7),57,fall=.8,wind=.4); cam=camera(40,.75); cam_path(cam,N,lambda f:((lerp(1.0,.15,prog(f,1,N)),-7.9,lerp(1.1,1.42,prog(f,1,N))),(P(f).x*.8,P(f).y*.2,P(f).z+lerp(1.05,.98,prog(f,1,N))),lerp(1.5,-1.5,prog(f,1,N)),42),focus=lambda f:P(f)+V((0,-.7,1)))
# ---------------------------------------------------------------- 10. three goats wish you a happy New Year
def title2(mm,lang,C,y,s=1.0):
    ink=paper('ink',(.006,.006,.006),trans=0,rough=.8,sheen=0); ink.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.05; T=[]
    def pt(g,z,dy,m,e,th,t0): o=sheet(shapely.affinity.scale(g,s,s,origin=(0,0)),m,e,th,'ty',.0006); o.location=(0,y-dy,C+z*s); T.append((o,t0)); return o
    iv=mm['ivory']
    if lang=='zh': pt(glyphs('三羊开泰','SerifSC-Black',1.30,1.02),1.56,.16,iv,mm['gold'],.10,11); pt(glyphs('新春快乐','SerifSC-Black',.92,1.20),.30,.16,iv,mm['gold'],.08,21); pt(glyphs('丁未羊年  二〇二七','SansSC-Bold',.38,1.15),-.52,.12,ink,ink,.03,31)
    else: pt(glyphs('Happy','SerifSC-Black',1.30),1.76,.16,iv,mm['gold'],.10,11); pt(glyphs('Chinese New Year','SerifSC-Black',.665),.60,.16,iv,mm['gold'],.08,21); pt(glyphs('Year of the Goat 2027','NS-Bold',.42,1.02),-.34,.12,ink,ink,.03,31)
    pt(logo_geo(2.5),-1.22,.12,ink,ink,.03,41)
    def fn(f):
        for o,t0 in T: u=back(prog(f,t0,t0+9),1.8); q=max(u,.0005); o.scale=(q,1,q)
    animate(1,max(t for _,t in T)+12,fn,[o for o,_ in T])
def finale(sc,N,lang):
    mm=fmats(); C=3.12; Y=4.2; sky_(mm,(0,24,6,.4),amb=.45); ground(mm,(-5.4,5.4,-1.2,3.4),ring=False); house(mm,4.2,2.1,1.15,(-6.6,6.6,0),14,1.3,signs=('三羊开泰春来早','一路高飞喜事多')); house(mm,4.2,2.1,1.15,(6.6,6.6,0),-14,1.3,signs=('瑞雪丰年人长久','春风得意福满门')); hills(mm)
    d=sheet(disc(3.45),emission('orange',(1,.106,.0),1.0),mm['gold'],.06,'disc',.002); d.location=(0,Y,C); ringg=disc(4.02).difference(U(*[drop((3.54*math.cos(2*math.pi*k/60),3.54*math.sin(2*math.pi*k/60)),6*k,.40,.13) for k in range(60)])).difference(disc(3.48)); r_=sheet(ringg,mm['leaf'],mm['gold'],.05,'ringg',.002); r_.location=(0,Y+.12,C); keyval(r_,'rotation_euler',[(0,(0,0,0)),(N+1,(0,math.radians(20),0))]); linear(r_)
    O=fleet3(); 
    for o,l,yw in zip(O,((-3.55,.55,.03),(0,2.0,.03),(3.6,.5,.03)),(32,0,-26)): o.root.location=l; o.root.rotation_euler=(0,0,math.radians(yw))
    title2(mm,lang,C,Y); scatter(mm,260,-5,5,-5,1,0,8)
    for i,(c,x,yw) in enumerate((('gold',-1.45,9),('white',0,0),('brown',1.45,-9))): dancer(c,grp((x,-3.0+.12*(x==0)*-1,0),yw),N,lambda f,i=i:BOW(f,5) if f<125 else PARTY(f,0,(i+1)%3,at=(0,0,0),amp=.8,joy=joybeat(bt(f)+i)),.9)
    for o in bpy.data.objects:
        if o.name.startswith('goat') and o.type=='ARMATURE': o.location=(0,0,0)
    for q in(-1,1): garland(mm,(q*7.2,-.6,5.0),(q*3.0,3.9,5.9),5,.5,.24,N,q+2); plum(mm,(q*5.6,-3.4,-.3),3.4,90+q*22,seed=21+q,dens=.9); cannon(mm,N,(q*4.0,-2.6,.1),110,2,(q*-1.0,.4,8.5),1.5,81+q,floor=0); cannon(mm,N,(q*4.0,-2.6,.1),100,122,(q*-1.0,.4,8.5),1.5,91+q,floor=0)
    boom(mm,[(-9.6,17,10.4,3.4,-4),(10,17,11.0,3.4,8),(-6.6,18,14.6,2.8,22),(7.0,18,14.8,2.8,38),(-11.6,17,7.4,3.0,60),(12,17,8.0,3.0,78),(-8.6,17,12.8,3.4,100),(9,17,13.4,3.4,120),(-12,17,9.6,3.2,140),(12,17,10.4,3.2,156)],N,80); confetti(mm,160,N,(-6,6,-6,3.4,0,14),67,fall=1.0); sunny(0,.5,1.0,-3.0); glow('tl',(-3.5,-1.5,7.5),(0,Y,C+.3),3.0,560,(1,.94,.86)); glow('kl',(-6.4,-4,5),(-3.6,1.9,1.2),2.2,380,(1,.88,.72)); glow('kr',(6.4,-4,5),(3.6,1.9,1.2),2.2,380,(1,.88,.72)); cam=camera(36,.7); cam_path(cam,N,lambda f:((0,lerp(-9.4,-10.6,outq(prog(f,-3,40),3))-.35*prog(f,40,N),1.95),(0,Y,2.42),0,34),focus=lambda f:(0,-1.4,1.6))
    me=bpy.data.meshes.new('pbox'); me.from_pydata([(-3.1,Y-.2,C-2.1),(3.1,Y-.2,C-2.1),(3.1,Y-.2,C+2.75),(-3.1,Y-.2,C+2.75)],[],[(0,1,2,3)]); b=link(bpy.data.objects.new('pbox',me)); b.hide_render=True
@shot('p11zh',180)
def p11zh(sc,N): finale(sc,N,'zh')
@shot('p11en',180)
def p11en(sc,N): finale(sc,N,'en')
