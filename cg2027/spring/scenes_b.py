def climb_points(n,dx=2.05,dz=.80,x0=0,z0=0,seed=3):
    r=random.Random(seed); P=[(x0,z0)]
    for i in range(1,n): P.append((P[-1][0]+dx*r.uniform(.94,1.08),P[-1][1]+dz*r.uniform(.72,1.30)))
    return P
def pins(mm,P,pal=(GREEN,GREEN2),w=.70,pines=(),H=11):
    ms=[]
    for i,(x,z) in enumerate(P): m=paper(f'pin{i}',*pal[i%2],(-4.5,.2),trans=.22,fib=.8); pinnacle((x,z,m,mm['gold'],.04+.10*(i%2)),w,H,i+2)
    pm=paper('pine',(.045,.28,.18),(.010,.07,.07),(0,1.2),trans=.2)
    for i,h,dx in pines: x,z=P[i]; o=sheet(pine(h,i+3),pm,mm['gold'],.016,'pine',.001); o.location=(x+dx,.16,z-.06)
def goat_climb(g,N,P,f0,step,start=0,hold=None):
    """one hop per `step` frames along the shelves, landing on the beat"""
    n=len(P)
    def fn(f):
        q=(f-f0)/step; i=int(math.floor(q)); u=q-i
        if i<0: i,u=0,0
        if start+i>=n-1: x,z=P[-1]; g.pose(hold(f) if hold else STAND,x,z+HOOF,0,0); return
        a,b=P[start+i],P[start+i+1]; ps,k,h,pit=hop(u); g.pose(ps,lerp(a[0],b[0],k),lerp(a[1],b[1],smooth(k))+h*(.75+.35*abs(b[1]-a[1]))+HOOF,0,pit)
    animate(1,N,fn,g.objs); return fn
def gpos(P,f0,step,start=0):
    def p(f): q=max(0,(f-f0)/step); i=min(int(q),len(P)-1-start); u=q-i if start+i<len(P)-1 else 0; a=P[start+i]; b=P[min(len(P)-1,start+i+1)]; return V((lerp(a[0],b[0],u),0,lerp(a[1],b[1],u)))
    return p
def smoothed(p,k=10): return lambda f:sum((p(f+d) for d in range(-k,k+1)),V((0,0,0)))/(2*k+1)
def nightlights(x=0,z=0,k=1.0,rim=1.0):
    glow('key',(x-3.8,-6.5,z+5.5),(x,0,z+.9),2.4,430*k,(1,.82,.60)); glow('rim',(x+3.6,2.4,z+4.4),(x,0,z+1),1.4,260*rim,(1,.70,.38)); glow('cool',(x+5,-5,z+.5),(x,0,z+.5),3,90*k,(.45,.72,1))
def follow_lights(pf,N,names=('key','rim','cool')):
    L=[bpy.data.objects[n] for n in names]; h=[o.location.copy() for o in L]; p0=pf(1)
    def fn(f):
        for o,q in zip(L,h): o.location=q+pf(f)-p0
    animate(1,N,fn,L)
# ---------------------------------------------------------------- 1. through the window flower
@shot('n01',96)
def n01(sc,N):
    mm=mats(); C=(0,2.6); night_world(mm,(3.4,26,7.4,4.4))
    win=sheet(window(5.0,.60),mm['red'],mm['gold'],.035,'win',.0015); win.location=(0,-9,C[1]); w2=sheet(window(5.4,.62),paper('win2',(.30,.012,.012),trans=.25),mm['gold'],.03,'win2',.003); w2.location=(0,-8.1,C[1]); w2.rotation_euler=(0,math.radians(15),0)
    wall=sheet(box(-14,-10,14,10).difference(disc(4.93)),paper('wall',(.16,.008,.010),trans=.10),mm['gold'],.03,'wall',.002); wall.location=(0,-8.9,C[1])
    P=[(-4.4,.1),(-.6,.45),(2.8,1.0)]; pins(mm,P,w=.8,pines=((0,1.5,-.35),(2,1.2,.35))); back_range(mm,NIGHT,-9,9,seed=4,hs=(1.5,2.6,3.6,4.6))
    clouds(mm,[(-5.8,-3.6,.2,4.4),(5.9,-3.2,.3,4.6),(-3.0,2.0,1.0,4.6),(5.6,5.2,2.6,5.8),(-9,9.5,4.2,8),(6,15,6.0,10)],drift=.25,N=N)
    g=GOAT(mm); animate(1,N,lambda f:g.pose(mixp(STAND,dict(head=16,tail=14*math.sin(f*.3)),smooth(prog(f,60,84))),-.6,.45+HOOF,0),g.objs); nightlights(-.6,.4,.8)
    b=glow('back',(0,-6.4,C[1]),(0,-9,C[1]),7,0,(1,.62,.28)); power(b,[(1,0),(6,0),(14,900),(18,420),(24,1100),(96,1100)]); f_=glow('front',(-5,-19,8),(0,-9,C[1]),4,0,(1,.80,.62)); power(f_,[(1,25),(12,40),(30,640),(96,600)]); r_=glow('rake',(13,-12.5,9),(0,-9,C[1]),2.6,0,(1,.72,.45)); power(r_,[(1,90),(20,620)])
    cam=camera(35,.35); cam_path(cam,N,lambda f:((lerp(.0,.5,smoother(prog(f,20,N))),lerp(-26.6,-10.0,smoother(prog(f,4,N+10))),lerp(C[1],2.1,smoother(prog(f,20,N)))),(lerp(0,.4,smooth(prog(f,20,N))),0,lerp(C[1],2.35,smooth(prog(f,20,N)))),lerp(-3,0,smooth(prog(f,0,70))),lerp(35,33,prog(f,0,N))),focus=lambda f:(0,lerp(-9,0,smooth(prog(f,40,74))),C[1]))
# ---------------------------------------------------------------- 2. portrait
@shot('n02',48)
def n02(sc,N):
    mm=mats(); night_world(mm,(3.6,24,3.4,3.6)); P=[(-3.4,-.7),(0,0),(3.3,.75)]; pins(mm,P,w=.85,pines=((2,1.4,.2),(0,1.3,-.3))); back_range(mm,NIGHT,-7,7,seed=9,hs=(-.6,.1,.6,1.0))
    clouds(mm,[(-4.2,2.2,.3,4),(4.6,4.8,1.4,5)],drift=.2,N=N); g=GOAT(mm)
    def fn(f): u=smooth(prog(f,10,30)); g.pose(dict(head=lerp(-14,17,u),tail=16*math.sin(max(0,f-4)*.55)*math.exp(-max(0,f-4)/16),ear=14*math.sin(f*.9)*math.exp(-max(0,f-20)/8) if f>20 else 0,fu=lerp(0,-2,u),fl=lerp(0,2,u)),0,HOOF,0,lerp(0,1.5,u))
    animate(1,N,fn,g.objs); nightlights(.2,.3); flakes(26,N,(-3,3,-2.5,2,0,4),mm['leaf'],2,fall=.35)
    cam=camera(62,.30); cam_path(cam,N,lambda f:((lerp(.75,.45,smooth(prog(f,1,N))),lerp(-6.6,-5.7,smooth(prog(f,1,N))),1.10),(.30,0,1.02),0,62),focus=lambda f:(.3,0,1.2))
# ---------------------------------------------------------------- 3. the climb, one shelf per beat
CL=climb_points(16)
@shot('n03',96)
def n03(sc,N):
    mm=mats(); P=CL[:12]; x1,z1=P[-1]; night_world(mm,(11,27,12.5,4.6)); pins(mm,P,pines=((1,1.3,-.55),(4,1.5,.55),(7,1.2,-.6),(9,1.5,.5))); back_range(mm,NIGHT,-6,24,slope=.37,seed=21,step=1.15,hs=(-1.0,-.4,.4,1.2))
    clouds(mm,[(1,2.1,1.0,4),(7.5,2.2,3.0,4.6),(13,1.8,4.6,4.4),(18,2.4,6.6,4.6),(4,8,4.5,7),(16,9,8.5,8)],drift=.35,N=N); clouds(mm,[(3.2,-3.4,-.8,3.6),(11.6,-3.2,2.6,3.8)],((.05,.16,.22),(.01,.05,.09)),drift=.3,N=N,trans=.1)
    g=GOAT(mm); goat_climb(g,N,P,1,12); pf=smoothed(gpos(P,1,12),7); nightlights(0,.2,2.0,1.6); follow_lights(pf,N); flakes(70,N,(-2,22,-3,3,-1,11),mm['leaf'],5,fall=.35)
    cam=camera(40,.34); cam_path(cam,N,lambda f:(pf(f)+V((lerp(1.6,.2,prog(f,1,N)),lerp(-8.4,-7.4,prog(f,1,N)),lerp(1.1,.9,prog(f,1,N)))),pf(f)+V((lerp(1.1,.6,prog(f,1,N)),0,1.15)),lerp(-1.5,1.5,prog(f,1,N)),40),focus=lambda f:pf(f)+V((0,0,.8)))
# ---------------------------------------------------------------- 4. one leap, held
@shot('n04',48)
def n04(sc,N):
    mm=mats(); night_world(mm,(-.9,20,1.9,4.4)); P=[(-2.6,-1.1),(2.7,-.35)]; pins(mm,P,w=.8); back_range(mm,NIGHT,-8,8,seed=31,hs=(-2.6,-2.4,-1.8,-1.2)); clouds(mm,[(-4,3,-1.0,4.4),(4.4,5,-.6,5.4)],drift=.3,N=N); g=GOAT(mm)
    def fn(f): u=lerp(.24,.80,prog(f,-4,N+6)); ps,k,h,pit=hop(u); g.pose({**ps,'ear':10*math.sin(f*.5),'tail':ps.get('tail',0)+8*math.sin(f*.35)},lerp(-2.5,2.6,k),lerp(-1.1,-.35,smooth(k))+h*1.25+HOOF,0,pit)
    animate(1,N,fn,g.objs); nightlights(.3,.2,1.1,1.3); flakes(60,N,(-3.5,3.5,-2.6,2.5,-1,3.5),mm['leaf'],8,fall=.22,wind=-.35)
    X=lambda f:lerp(-1.1,1.35,prog(f,1,N)); cam=camera(58,.26); cam_path(cam,N,lambda f:((X(f)+.5,-5.9,1.05),(X(f)+.28,0,1.16),lerp(-3,2.5,prog(f,1,N)),54),focus=lambda f:(X(f),0,1.0))
# ---------------------------------------------------------------- 5. summit, silence
SUM=[(0,0),(1.75,1.15),(3.35,2.35),(4.9,3.75),(6.7,5.35)]
def summit(mm,table=False):
    pins(mm,SUM,w=.74,pines=((1,1.3,-.5),(3,1.2,-.55))); pr=paper('pr',*GREEN2,(-4.5,.2),trans=.22); pinnacle((9.9,2.2,pr,mm['gold'],.8),.8,11,17) if not table else pinnacle((X7,Z7-.05,pr,mm['gold'],-.35),2.1,11,17)
    if table: t=sheet(shapely.affinity.scale(disc(2.55),1,.55),paper('table',(.10,.60,.37),(.05,.42,.30),(-1.5,1.5),trans=.1),mm['gold'],.05,'table',.004); t.rotation_euler=(math.radians(90),0,0); t.location=(X7,-.10,Z7-.06)
    back_range(mm,NIGHT,-6,18,seed=41,hs=(3.2,3.6,3.9,4.0)); clouds(mm,[(2.6,1.6,1.2,4.2),(10.4,1.4,2.3,5.0),(5.8,2.6,3.0,5.4),(-1,5,2.2,6),(13.5,6,4.4,7),(4,11,5.0,9)],drift=.3,N=96)
@shot('n05',96)
def n05(sc,N):
    mm=mats(); night_world(mm,(5.7,20,8.0,4.6)); summit(mm); g=GOAT(mm)
    hold=lambda f:dict(head=lerp(0,22,smooth(prog(f,62,82))),tail=10*math.sin(f*.25)*(1-prog(f,60,90)),ear=12*math.sin(f*.8)*math.exp(-abs(f-74)/6))
    goat_climb(g,N,SUM,1,12,0,hold); pf=smoothed(gpos(SUM,1,12),9); nightlights(0,.2,2.2,2.0); follow_lights(pf,N); flakes(60,N,(2,12,-3,2.5,3,10),mm['leaf'],9,fall=.3)
    cam=camera(38,.30); 
    def cf(f): k=smoother(prog(f,2,58)); p=pf(f); return (V((lerp(1.6,7.5,k),lerp(-7.0,-9.6,k)+.5*smooth(prog(f,58,110)),lerp(-.5,5.75,k))),V((lerp(p.x+.4,6.85,k),0,lerp(p.z+1.0,6.55,k))),lerp(2.5,0,k),lerp(34,40,k))
    cam_path(cam,N,cf,focus=lambda f:pf(f)+V((0,0,.8)))
# ---------------------------------------------------------------- 6. the machine
K7=1.35; X7=10.25; Z7=3.88                        # the aircraft waits on the next summit; scaled to the goat of the climb
def gate_scene(mm,N,seed=0):
    night_world(mm,(2.4,22,8.1,4.5)); summit(mm,table=True); c=craft_st(mm); c.root.location=(X7,-.10,Z7); c.root.scale=(K7,)*3; c.root.rotation_euler=(0,0,math.radians(FACE_R))
    return c
def seat7(dz=0,pitch=36):
    """world position of the goat's root when it sits in the parked aircraft"""
    k=SEAT['st'][1]*K7; a=math.radians(pitch); hx,hz=GJ['hu']; p=SEAT['st'][0]; return X7-p[1]*K7-k*(hx*math.cos(a)-hz*math.sin(a)),-.10,Z7+dz+p[2]*K7-k*(hx*math.sin(a)+hz*math.cos(a))
def cloud_wake(mm,N,x0=9.6,z=4.4):
    """front bank of cloud that is pushed aside as the aircraft rises"""
    O=clouds(mm,[(x0-3.2,-1.9,z-2.3,4.0),(x0+2.5,-1.7,z-.8,4.2),(x0+.2,-2.6,z-1.9,5.0)],((.30,.38,.40),(.07,.18,.26)))
    H_=[o.location.copy() for o in O]
    def fn(f):
        u=outq(prog(f,4,40),2)
        for o,h,s in zip(O,H_,(-1,1,.0)): o.location=h+V((s*2.6*u,0,-.5*u-(1.3*u if s==0 else 0)+.05*math.sin(f*.7+s))); o.rotation_euler=(math.radians(-10*u*math.sin(f*.55+s*2)),math.radians(s*9*u),0)
    animate(1,N,fn,O)
def stage_lights(x,z,k=1.0): nightlights(x,z,k,1.2); glow('top',(x+.4,-2.4,z+5),(x,0,z),3.4,460*k,(1,.93,.84),sy=.8); glow('und',(x,-3.4,z-2.4),(x,0,z+.4),2.6,190*k,(1,.55,.25))
def hero(x,z): glow('hero',(x-2.2,-6.2,z+2.8),(x,0,z+.55),2.4,560,(1,.90,.80)); glow('hero2',(x+3.5,-4.5,z+1.2),(x,0,z+.5),1.2,170,(.62,.80,1))
@shot('n07',48)
def n07(sc,N):
    """the cloud draws back: Dream ST is parked on the next summit, rotors still, seat empty"""
    mm=mats(); c=gate_scene(mm,N); g=GOAT(mm); led=bpy.data.materials['st_led'].node_tree.nodes['Principled BSDF']; keyval(led,"inputs['Emission Strength']",[(1,0),(16,0),(18,14),(24,8)])
    animate(1,N,lambda f:g.pose(dict(head=lerp(18,-6,smooth(prog(f,6,22))),tail=12*math.sin(f*.5),ear=12*math.sin(f*.9)*math.exp(-abs(f-22)/7),fu=lerp(0,-6,prog(f,6,16)),fl=lerp(0,8,prog(f,6,16)),Fu=lerp(0,-6,prog(f,6,16)),Fl=lerp(0,8,prog(f,6,16))),*(lambda p:(p[0],p[1]+HOOF))(SUM[-1]),0,lerp(0,-2,prog(f,6,16))),g.objs)
    cloud_wake(mm,N,X7+.3,SUM[-1][1]); stage_lights(8.8,4.6,.42); hero(X7,Z7+.3); flakes(80,N,(4,14,-3,2.5,3,10),mm['leaf'],12,fall=.25,wind=.5)
    cam=camera(36,.40); cam_path(cam,N,lambda f:((lerp(9.7,9.2,smooth(prog(f,1,N))),lerp(-9.0,-10.0,smooth(prog(f,1,N))),lerp(4.9,5.5,smooth(prog(f,1,N)))),(lerp(9.6,9.2,prog(f,1,N)),0,lerp(4.9,5.25,smooth(prog(f,1,N)))),lerp(-2,0,prog(f,1,N)),35),focus=lambda f:(X7-1.0,-.6,5))
@shot('n08',48)
def n08(sc,N):
    """the goat takes the seat; only then do the rotors turn"""
    mm=mats(); c=gate_scene(mm,N); g=GOAT(mm); LAND=30; ON=36; a=V((SUM[-1][0],0,SUM[-1][1]+HOOF))
    dip=lambda f:-.07*math.sin(clamp((f-LAND)/9)*math.pi)*math.exp(-max(0,f-LAND)/8)
    animate(1,N,lambda f:setattr(c.root,'location',(X7,-.10,Z7+dip(f))),[c.root])
    def spin(f):
        for i,(o,w) in enumerate(zip(c.props,c.swirls)): o.rotation_euler.z=math.radians(12+i*41+o['dir']*.75*max(0,f-ON)**2.25); w.rotation_euler.z=math.radians(i*41+o['dir']*22*max(0,f-ON)); w.scale=(max(.001,back(prog(f,ON+2,N-1),1.2)),)*3
    animate(1,N,spin,c.props+c.swirls)
    def fn(f):
        if f<=LAND:
            u=prog(f,-2,LAND); b=V(seat7(0,36)); ps,k,h,pit=hop(min(u*.80,.795)); k=clamp(k/.99); w=smooth(prog(u,.70,1.0)); k2=1-(1-k)**1.35
            q=V((lerp(a.x,b.x,k2),lerp(a.y,b.y,smooth(k)),lerp(a.z,b.z,k)+h*1.15)); ps=mixp(ps,SIT,w); sc_=lerp(1,SEAT['st'][1]*K7,smooth(prog(u,.25,.95))); g.root.scale=(sc_,)*3; g.pose(ps,q.x,q.z,q.y,lerp(pit,36,w))
        else:
            v=f-LAND; pitch=36+5*math.exp(-v/4)*math.cos(v*.9); x,y,z=seat7(dip(f),pitch); g.root.scale=(SEAT['st'][1]*K7,)*3; g.pose({**SIT,'head':SIT['head']-10*math.exp(-v/5)*math.cos(v*.8)+8*smooth(prog(f,ON,N)),'ear':14*math.sin(v*.9)*math.exp(-v/8),'beard':8*math.exp(-v/6)*math.sin(v)},x,z,y,pitch)
    animate(1,N,fn,g.objs); clouds(mm,[(6.4,-2.2,2.3,3.4),(13.6,-2.0,2.7,4.0)],drift=.3,N=N); stage_lights(8.8,4.8,.42); hero(X7,Z7+.3); flakes(80,N,(4,14,-3,2.5,3,10),mm['leaf'],13,fall=.25,wind=.6)
    cam=camera(40,.40); cam_path(cam,N,lambda f:((lerp(8.9,10.4,smooth(prog(f,1,38))),lerp(-9.6,-7.0,smooth(prog(f,1,44))),lerp(6.0,5.5,prog(f,1,N))),(lerp(9.0,10.25,smooth(prog(f,1,36))),0,lerp(5.75,5.15,smooth(prog(f,1,36)))),lerp(-1,1.5,prog(f,1,N)),37),focus=lambda f:(lerp(7,9.8,prog(f,1,30)),-.2,5.4))
@shot('n09',48)
def n09(sc,N):
    mm=mats(); more_mats(mm); w=night_world(mm,(11.5,30,14.8,5)); c=craft_st(mm); c.spin(1,N); g=GOAT(mm); sit(g,c.root,'st',0,45)
    P=lambda f:V((lerp(0,15.5,(f-1)/47),0,lerp(0,9.2,smooth(.5*(f-1)/47+.25*(1+(f-1)/47)) if False else ((f-1)/47)**1.15 if f>1 else 0)))
    def fn(f): c.root.location=P(f); c.root.rotation_euler=(math.radians(-13+3*math.sin(f*.12)),math.radians(4*math.sin(f*.1)),math.radians(FACE_R-14)); seated(g,dict(head=3*math.sin(f*.3),fu=2*math.sin(f*.23),Fu=-2*math.sin(f*.23),ear=8*math.sin(f*.9),beard=-10+6*math.sin(f*.7)),1.5*math.sin(f*.17))
    animate(1,N,fn,[c.root]+g.objs); back_range(mm,NIGHT,-6,22,slope=.50,seed=51,hs=(-2.6,-2.0,-1.4,-1.0)); clouds(mm,[(2,2.4,1.2,4.6),(7.5,3,4.5,5),(13,2.6,7.8,5),(1,8,5,7),(12,10,12,9),(19,4,11,6)],drift=.3,N=N); clouds(mm,[(3.0,-3.2,-1.2,3.6),(13.4,-3.0,4.4,3.8)],((.05,.16,.22),(.01,.05,.09)),drift=.3,N=N,trans=.1); stage_lights(0,.5,.62); follow_lights(P,N,('key','rim','cool','top','und')); flakes(90,N,(-2,20,-3,3,-1,13),mm['leaf'],14,fall=.6,wind=-1.2)
    cam=camera(38,.42); cam_path(cam,N,lambda f:(P(f)+V((lerp(3.4,1.6,prog(f,1,N)),lerp(-6.6,-7.4,prog(f,1,N)),lerp(.1,.9,prog(f,1,N)))),P(f)+V((lerp(.5,.1,prog(f,1,N)),0,1.05)),lerp(3,-2,prog(f,1,N)),50),focus=lambda f:P(f)+V((0,-.4,1.2)))
# ---------------------------------------------------------------- 7. new year's morning
def dawn(mm,N,x0=-10,x1=10,H=-3.2,seed=61,sun=(0,26,6,5.5),e=2.0,ys=(4.5,8,13,19),hs=(3.0,3.8,4.4,5.0)):
    s=dawn_world(mm,sun,e); back_range(mm,DAWN,x0,x1,H=H,seed=seed,e=.55,col=(1,.62,.30),ys=ys,hs=hs); return s
DCL=((.92,.86,.72),(.90,.52,.28))
def daylights(x=0,z=0,k=.72): glow('key',(x-4,-7,z+5.5),(x,0,z+.9),2.8,640*k,(1,.88,.72)); glow('rim',(x+3.8,3,z+4.4),(x,0,z+1),1.8,480*k,(1,.62,.26)); glow('cool',(x+5,-5.5,z+1.0),(x,0,z+.6),3,150*k,(1,.80,.70)); glow('top',(x,-2,z+5.4),(x,0,z),3.4,430*k,(1,.95,.88),sy=.8); glow('und',(x,-3.4,z-2.4),(x,0,z+.4),2.6,260*k,(1,.50,.20))
@shot('n10',48)
def n10(sc,N):
    mm=more_mats(mats()); s=dawn(mm,N,sun=(6.4,24,9.0,5.6)); c=craft_st(mm); c.spin(1,N); g=GOAT(mm); sit(g,c.root,'st',0,45)
    P=lambda f:V((lerp(-5.6,5.4,prog(f,-4,N+6)),0,lerp(-.4,2.1,smooth(prog(f,-10,N+10)))+.08*math.sin(f*.2)))
    def fn(f): c.root.location=P(f); c.root.rotation_euler=(math.radians(-3+7*prog(f,0,N)),math.radians(5*math.sin(f*.09)),math.radians(FACE_R-lerp(8,18,prog(f,0,N)))); seated(g,dict(head=4*math.sin(f*.26),fu=2*math.sin(f*.23),Fu=-2*math.sin(f*.23),ear=7*math.sin(f*.8),beard=-10+6*math.sin(f*.7)),1.5*math.sin(f*.17))
    animate(1,N,fn,[c.root]+g.objs); clouds(mm,[(-5.5,2.6,-1.4,5),(5.6,2.4,-1.2,5.2),(-1,6,-.6,7),(9,9,1.4,8),(-9.5,9,1.6,8)],DCL,drift=.4,N=N); clouds(mm,[(-4.6,-3.0,-1.6,4),(5,-2.8,-1.9,4.2)],((.90,.80,.64),(.85,.40,.18)),drift=.4,N=N); daylights(0,.6,1.25); follow_lights(P,N,('key','rim','cool','top','und'))
    fm=[mm['fw1'],mm['fw2'],mm['fw3']]
    for x,y,z,R,t in((-7.6,15,7.6,2.8,1),(13.2,15,8.6,3.0,13),(-3.6,17,10.6,2.4,25),(.2,17,13.0,2.2,37)): firework(x,y,z,R,t,fm,N,int(t),life=60)
    flakes(110,N,(-7,7,-3.4,3,-1,7),mm['leaf'],15,fall=.7,wind=.5); cam=camera(36,.42); cam_path(cam,N,lambda f:((P(f).x*.45+.5,lerp(-9.0,-8.2,prog(f,1,N)),lerp(.7,1.2,prog(f,1,N))),(P(f).x*.62,0,lerp(1.2,2.9,smooth(prog(f,1,N)))),lerp(-2,2,prog(f,1,N)),45),focus=lambda f:P(f)+V((0,-.5,1)))
@shot('n11',48)
def n11(sc,N):
    mm=more_mats(mats()); dawn(mm,N,sun=(-2.6,24,5.6,4.6),seed=71); c=craft_st(mm); c.spin(1,N); g=GOAT(mm); sit(g,c.root,'st',8,45)
    P=lambda f:V((lerp(-1.6,.9,smooth(prog(f,-6,N+6))),lerp(7.0,-1.4,prog(f,-2,N+4)),lerp(.2,1.0,prog(f,1,N))+.08*math.sin(f*.2)))
    def fn(f): c.root.location=P(f); c.root.rotation_euler=(math.radians(8),math.radians(lerp(-9,7,smooth(prog(f,1,N)))),math.radians(lerp(60,74,prog(f,1,N)))); seated(g,dict(head=4*math.sin(f*.26),fu=2*math.sin(f*.23),Fu=-2*math.sin(f*.23),ear=7*math.sin(f*.8),beard=-10+6*math.sin(f*.7)),1.5*math.sin(f*.17))
    animate(1,N,fn,[c.root]+g.objs); clouds(mm,[(-6,9.5,-1.4,6),(6,9.0,-1.0,6.4)],DCL,drift=.4,N=N); daylights(0,.6,1.25); follow_lights(lambda f:P(f),N,('key','rim','cool','top','und'))
    r=random.Random(4); L=[(-4.4,-2.6,-1.4,.42),(4.0,-3.2,-.6,.46),(-3.0,1.6,1.6,.46),(3.6,2.4,-.6,.50),(-5.4,4.6,-.4,.55),(5.6,5.6,2.2,.55),(1.4,6.4,3.0,.5),(-1.8,8.6,3.6,.55),(-6.8,8.2,3.2,.6),(7.8,9.6,.4,.6),(2.6,-4.6,2.6,.36)]; lanterns(L,N); flakes(90,N,(-6,6,-5,5,-1,6),mm['leaf'],16,fall=.6,wind=.4)
    cam=camera(36,.45); cam_path(cam,N,lambda f:((lerp(1.0,.4,prog(f,1,N)),-7.8,lerp(1.0,.9,prog(f,1,N))),(P(f).x*.7,P(f).y*.2,P(f).z+lerp(1.0,.95,prog(f,1,N))),lerp(1.5,-1.5,prog(f,1,N)),44),focus=lambda f:P(f)+V((0,-1.0,1)))
@shot('n12',72)
def n12(sc,N):
    mm=more_mats(mats()); dawn(mm,N,-14,14,H=-4.2,sun=(0,26,6.4,6.4),seed=81,ys=(7,10.5,15,20)); A_=[]
    c=craft_st(mm); g=GOAT(mm); sit(g,c.root,'st',0,45); A_.append((c,g,V((0,0,.35)),FACE_R-16,0))
    p=PaperCraft('pro',mm); gp=GOAT(mm,1.0,'gold'); sit(gp,p.root,'pro',0,60); A_.append((p,gp,V((-3.95,2.4,.75)),FACE_R-20,1))
    u=PaperCraft('urban',mm); gu=GOAT(mm,1.0,'ivory'); sit(gu,u.root,'urban'); A_.append((u,gu,V((3.95,2.4,.80)),FACE_R-8,2))
    def fn(f):
        for c_,g_,o,yaw,i in A_:
            t=prog(f,-6+i*5,44+i*5); c_.root.location=o+V((0,0,lerp(-5.2,.15,outq(t,3))+.10*math.sin(f*.13+i*2))); c_.root.rotation_euler=(math.radians(lerp(-6,2,t)),math.radians(2.5*math.sin(f*.1+i*2)),math.radians(yaw+3*math.sin(f*.05+i))); k=prog(f,36+i*4,44+i*4); seated(g_,dict(head=10*smooth(k)*(1-.5*prog(f,52,66))+3*math.sin(f*.25+i),fu=2*math.sin(f*.23+i),Fu=-2*math.sin(f*.23+i),ear=7*math.sin(f*.8+i),beard=6*math.sin(f*.6+i)),1.5*math.sin(f*.15+i))
    animate(1,N,fn,[q for c_,g_,*_ in A_ for q in [c_.root]+g_.objs]); 
    for c_,*_ in A_: c_.spin(1,N)
    clouds(mm,[(-6.5,5.4,-1.8,6),(6.8,5.2,-1.5,6),(0,6.4,-2.0,7),(-11,12,1.2,9),(11,12,1.6,9)],DCL,drift=.4,N=N); clouds(mm,[(-4.8,-2.6,-2.3,4.6),(5,-2.4,-2.4,4.8),(0,-3,-2.75,4.4)],((.90,.80,.64),(.85,.40,.18)),drift=.4,N=N); daylights(0,.6,1.2); glow('kl',(-7,-3,6),(-4.9,3.6,1.6),2.4,520,(1,.88,.72)); glow('kr',(7,-3,6),(4.7,3.4,1.6),2.4,520,(1,.88,.72))
    fm=[mm['fw1'],mm['fw2'],mm['fw3']]
    for x,y,z,R,t in((-8.6,17,8.4,2.9,1),(8.8,17,9.0,3.0,13),(-4.6,18,12.0,2.4,25),(4.8,18,12.2,2.5,37),(-10.5,17,12.2,2.2,49),(10.6,17,12.6,2.3,49)): firework(x,y,z,R,t,fm,N,int(t),life=80)
    flakes(130,N,(-8,8,-4,4,-1,8),mm['leaf'],18,fall=.7,wind=.4); cam=camera(34,.45); cam_path(cam,N,lambda f:((lerp(.9,-.3,smooth(prog(f,1,N))),lerp(-8.6,-9.8,smooth(prog(f,1,N))),lerp(.4,1.0,smooth(prog(f,1,N)))),(lerp(.1,0,prog(f,1,N)),0,lerp(1.35,1.65,smooth(prog(f,1,N)))),0,36),focus=lambda f:(0,-.3,1.2))
# ---------------------------------------------------------------- 8. back through the window: title
def glyphs(txt,font,size,track=1.0):
    """font outlines -> shapely (centred), so the title is cut from the same paper as everything else"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    ft=TTFont(f'{FONT}/{font}.ttf'); gs=ft.getGlyphSet(); cm=ft.getBestCmap(); k=size/ft['head'].unitsPerEm; x=0; G=[]
    for ch in txt:
        gn=cm.get(ord(ch)); 
        if not gn: x+=size*.3; continue
        pen=DecomposingRecordingPen(gs); gs[gn].draw(pen); C=[]; cur=[]
        for op,a in pen.value:
            if op=='moveTo': cur=[a[0]]
            elif op=='lineTo': cur.append(a[0])
            elif op=='qCurveTo':
                p0=cur[-1]; pts=list(a); on=[]
                for i in range(len(pts)-1): q=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2); on.append((q,e))
                for q,e in on:
                    for t in np.linspace(0,1,7)[1:]: cur.append(((1-t)**2*p0[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*q[1]+t*t*e[1]))
                    p0=e
            elif op=='curveTo':
                p0=cur[-1]; q1,q2,e=a
                for t in np.linspace(0,1,9)[1:]: cur.append(tuple((1-t)**3*p0[j]+3*t*(1-t)**2*q1[j]+3*t*t*(1-t)*q2[j]+t**3*e[j] for j in(0,1)))
            elif op in('closePath','endPath'):
                if len(cur)>2: C.append(cur)
                cur=[]
        g=None
        # non-zero winding: outer contours one way, counters the other
        area_=lambda c:sum(c[i][0]*c[(i+1)%len(c)][1]-c[(i+1)%len(c)][0]*c[i][1] for i in range(len(c)))/2
        if C: s0=np.sign(area_(max(C,key=lambda c:abs(area_(c))))); g=unary_union([poly(A(c)) for c in C if np.sign(area_(c))==s0]).difference(unary_union([poly(A(c)) for c in C if np.sign(area_(c))!=s0]) if any(np.sign(area_(c))!=s0 for c in C) else Point(0,0).buffer(0)); G.append(shapely.affinity.translate(shapely.affinity.scale(g,k,k,origin=(0,0)),x,0))
        x+=ft['hmtx'][gn][0]*k*track
    g=unary_union(G); a,b,c,d=g.bounds; return shapely.affinity.translate(g,-(a+c)/2,-(b+d)/2)
def logo_geo(w):
    from svgpathtools import svg2paths; ps,_=svg2paths('/home/user/productvideo/cg2027/lib/coolfly-logo.svg'); G=[]
    for p in ps:
        subs=[A([(s.point(t).real,-s.point(t).imag) for seg in sp for s in [seg] for t in ((0,) if seg.__class__.__name__=='Line' else np.linspace(0,1,10,endpoint=False))]) for sp in p.continuous_subpaths()]; g=Point(0,0).buffer(0)
        for q in sorted(subs,key=lambda q:-poly(q).area): g=g.symmetric_difference(poly(q))
        G.append(g)
    g=unary_union(G); a,b,c,d=g.bounds; g=shapely.affinity.translate(g,-(a+c)/2,-(b+d)/2); k=w/(c-a); return shapely.affinity.scale(g,k,k,origin=(0,0))
def title_scene(sc,N,lang):
    mm=more_mats(mats()); C=2.6; w=bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value=(1,.62,.40,1); w.inputs[1].default_value=.25
    d=sheet(disc(4.2),paper('orange',(1,.106,.0),trans=0,rough=.8),mm['gold'],.04,'disc',.002); d.location=(0,-7.2,C)
    win=sheet(window(5.0,.60),mm['red'],mm['gold'],.045,'win',.0015); win.location=(0,-9,C); w2=sheet(window(5.4,.62),paper('win2',(.30,.010,.010),trans=.15),mm['gold'],.03,'win2',.003); w2.location=(0,-8.4,C); w2.rotation_euler=(0,math.radians(15),0)
    wall=sheet(box(-16,-10,16,10).difference(disc(4.93)),paper('wall',(.20,.006,.008),trans=.0),mm['gold'],.03,'wall',.002); wall.location=(0,-8.9,C); gl=sheet(disc(4.92).difference(disc(3.12)),emission('cutglow',(1,.36,.07),1.5),mm['gold'],.01,'gl',.003); gl.location=(0,-7.9,C); ink=paper('ink',(.012,.011,.012),trans=0,rough=.6); T=[]
    def put(g,z,y,m,e,th=.05,t0=0): o=sheet(g,m,e,th,'ty',.0006); o.location=(0,y,C+z); T.append((o,t0)); return o
    if lang=='zh': put(glyphs('三羊开泰','SerifSC-Black',1.24,1.02),.80,-7.62,mm['ivory'],mm['gold'],.07,8); put(glyphs('新春快乐','SerifSC-Black',.66,1.30),-.40,-7.52,ink,ink,.04,20); put(glyphs('丁未羊年  二〇二七','SansSC-Bold',.255,1.25),-1.08,-7.48,ink,ink,.02,26)
    else: put(glyphs('Happy','SerifSC-Black',1.02),1.16,-7.62,mm['ivory'],mm['gold'],.07,8); put(glyphs('Chinese New Year','SerifSC-Black',.585),.26,-7.62,mm['ivory'],mm['gold'],.06,12); put(glyphs('Year of the Goat 2027','NS-Bold',.29,1.02),-.56,-7.50,ink,ink,.03,22)
    put(logo_geo(1.95),-1.76 if lang=='zh' else -1.52,-7.48,ink,ink,.02,30)
    def fn(f):
        for o,t0 in T: u=back(prog(f,t0,t0+12),1.5); s=max(u,.0005); o.scale=(s,1,s)
    animate(1,N,fn,[o for o,_ in T])
    glow('front',(-5,-17,8.5),(0,-8,C),3.2,1150,(1,.86,.70)); glow('fr2',(6,-16,3.5),(0,-8,C),4,260,(1,.80,.66)); glow('rake',(8,-10.4,8),(0,-8.4,C),1.2,700,(1,.74,.45)); glow('in',(0,-8.0,C+2.9),(0,-7.2,C),3.0,60,(1,.80,.6),sy=.3)
    flakes(70,N,(-6,6,-14,-9.4,-1,8),mm['leaf'],22,fall=.8,wind=.15,size=(.03,.06)); cam=camera(40,.50); cam_path(cam,N,lambda f:((0,lerp(-13.4,-21.6,outq(prog(f,-4,44),3))-.35*prog(f,40,N),C),(0,-8,C),lerp(3,0,outq(prog(f,0,44),3)),40),focus=lambda f:(0,-7.8,C))
@shot('n13zh',72)
def n13zh(sc,N): title_scene(sc,N,'zh')
@shot('n13en',72)
def n13en(sc,N): title_scene(sc,N,'en')
