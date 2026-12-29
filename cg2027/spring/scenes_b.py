"""All shots of the Spring film. The goat is the pilot: seat empty = aircraft parked, rotors still; once it sits, the rotors turn."""
def climb_points(n,dx=2.05,dz=.80,x0=0,z0=0,seed=3):
    r=random.Random(seed); P=[(x0,z0)]
    for i in range(1,n): P.append((P[-1][0]+dx*r.uniform(.94,1.08),P[-1][1]+dz*r.uniform(.72,1.30)))
    return P
def gpos(P,f0,step,start=0):
    def p(f): q=max(0,(f-f0)/step); i=min(int(q),len(P)-1-start); u=q-i if start+i<len(P)-1 else 0; a=P[start+i]; b=P[min(len(P)-1,start+i+1)]; return V((lerp(a[0],b[0],u),0,lerp(a[1],b[1],u)))
    return p
def smoothed(p,k=10): return lambda f:sum((p(f+d) for d in range(-k,k+1)),V((0,0,0)))/(2*k+1)
def nightlights(x=0,z=0,k=1.0,rim=1.0):
    glow('key',(x-3.8,-6.5,z+5.5),(x,0,z+.9),2.4,430*k,(1,.82,.60)); glow('rim',(x+3.6,2.4,z+4.4),(x,0,z+1),1.4,260*rim,(1,.70,.38)); glow('cool',(x+5,-5,z+.5),(x,0,z+.5),3,90*k,(.45,.72,1))
def follow_lights(pf,N,names=('key','rim','cool')):
    L=[bpy.data.objects[n] for n in names]; assert all(o.type=='LIGHT' for o in L),names; h=[o.location.copy() for o in L]; p0=pf(1)
    def fn(f):
        for o,q in zip(L,h): o.location=q+pf(f)-p0
    animate(1,N,fn,L)
def look_at_cam(f,a,b,ease=9): return smooth(prog(f,a,a+ease))*(1-smooth(prog(f,b,b+ease)))
# ---------------------------------------------------------------- 1. through the window flower
@shot('n01',96)
def n01(sc,N):
    mm=mats(); C=(0,2.6); night_world(mm,(3.4,26,7.4,4.4))
    win=sheet(window(5.0,.60),mm['red'],mm['gold'],.035,'win',.0015); win.location=(0,-9,C[1]); w2=sheet(window(5.4,.62),paper('win2',(.30,.012,.012),trans=.25),mm['gold'],.03,'win2',.003); w2.location=(0,-8.1,C[1]); w2.rotation_euler=(0,math.radians(15),0)
    wall=sheet(box(-14,-10,14,10).difference(disc(4.93)),paper('wall',(.16,.008,.010),trans=.10),mm['gold'],.03,'wall',.002); wall.location=(0,-8.9,C[1])
    P=[(-4.0,-.1),(-.6,.55),(2.7,1.35)]; rocks(mm,P,.80,((0,1.5,-.35),(2,1.2,.35))); back_range(mm,NIGHT,-9,9,seed=4,hs=(1.5,2.6,3.6,4.6))
    clouds(mm,[(-5.8,-3.6,.2,4.4),(6.8,1.2,.1,4.8),(-3.0,2.0,1.0,4.6),(5.6,5.2,2.6,5.8),(-9,9.5,4.2,8),(6,15,6.0,10)],drift=.25,N=N)
    g=Goat3D('white',.5,GS); g.act(N,lambda f:idle(f,at=(-.6,0,.55),face=62,head=(lerp(3,16,smooth(prog(f,66,88))),lerp(-34,6,smooth(prog(f,64,84))),lerp(-5,0,smooth(prog(f,64,84)))),lid=blink(f,46,65),ear=(4+16*math.sin(f*.9)*math.exp(-abs(f-60)/5),0))); nightlights(-.6,.4,.62,1.9)
    b=glow('back',(0,-6.4,C[1]),(0,-9,C[1]),7,0,(1,.62,.28)); power(b,[(1,0),(6,0),(14,900),(18,420),(24,1100),(44,1100),(68,40)]); f_=glow('front',(-5,-19,8),(0,-9,C[1]),4,0,(1,.80,.62)); power(f_,[(1,25),(12,40),(30,640),(46,600),(66,120)]); r_=glow('rake',(13,-12.5,9),(0,-9,C[1]),2.6,0,(1,.72,.45)); power(r_,[(1,90),(20,620),(46,620),(66,60)])
    cam=camera(35,.35); cam_path(cam,N,lambda f:((lerp(.0,.35,smoother(prog(f,20,N))),lerp(-26.6,-5.3,smoother(prog(f,4,N+8))),lerp(C[1],1.75,smoother(prog(f,20,N)))),(lerp(0,.05,smooth(prog(f,20,N))),0,lerp(C[1],1.75,smooth(prog(f,20,N)))),lerp(-3,0,smooth(prog(f,0,70))),lerp(35,33,prog(f,0,N))),focus=lambda f:(0,lerp(-9,0,smooth(prog(f,40,74))),C[1]))
# ---------------------------------------------------------------- 2. portrait: it looks at us, then up
@shot('n02',48)
def n02(sc,N):
    mm=mats(); night_world(mm,(3.4,24,3.9,3.2)); P=[(-3.4,-.9),(0,0),(3.3,.95)]; rocks(mm,P,.85,((2,1.4,.2),)); back_range(mm,NIGHT,-7,7,seed=9,hs=(-.6,.1,.6,1.0)); clouds(mm,[(-4.2,2.2,.3,4),(4.6,4.8,1.4,5)],drift=.2,N=N); g=Goat3D('white',1.0,GS)
    def fn(f): u=smooth(prog(f,19,33)); return idle(f,at=(-.18,0,0),face=48,head=(lerp(0,17,u),lerp(-34,16,u),lerp(-7,2,u)),gaze=(lerp(0,8,smooth(prog(f,14,19)))*(1-u)*1.0,4*u),lid=blink(f,6,20),earL=(4+22*math.sin(max(0,f-24)*.9)*math.exp(-max(0,f-24)/6),0),earR=(4+18*math.sin(max(0,f-26)*.9)*math.exp(-max(0,f-26)/6),0))
    g.act(N,fn); nightlights(.2,.3,1.0,1.5); flakes(26,N,(-3,3,-2.5,2,0,4),mm['leaf'],2,fall=.35)
    cam=camera(62,.26); cam_path(cam,N,lambda f:((lerp(.62,.42,smooth(prog(f,1,N))),lerp(-4.7,-4.0,smooth(prog(f,1,N))),1.30),(.34,0,1.28),0,62),focus=lambda f:(.26,-.52,1.35))
# ---------------------------------------------------------------- 3. the climb: a leap a second, hooves land on the beat
CL=climb_points(16,dx=2.35,dz=.95)
@shot('n03',96)
def n03(sc,N):
    mm=mats(); P=CL[:7]; night_world(mm,(8.5,27,9.5,4.6)); rocks(mm,P,.80,((1,1.3,-.55),(3,1.5,.55),(5,1.2,-.6))); back_range(mm,NIGHT,-6,20,slope=.37,seed=21,step=1.15,hs=(-1.0,-.4,.4,1.2))
    clouds(mm,[(1,2.1,1.0,4),(7.5,2.2,3.0,4.6),(13,1.8,4.6,4.4),(4,8,4.5,7),(14,9,7.5,8)],drift=.35,N=N); clouds(mm,[(3.2,-2.9,-1.0,3.2),(9.6,-2.7,1.6,3.2)],((.05,.16,.22),(.01,.05,.09)),drift=.3,N=N,trans=.1)
    g=Goat3D('white',.6,GS); climb3(g,N,P,-18,24,blinks=(30,72)); pf=smoothed(gpos(P,-18,24),11); nightlights(0,.2,1.45,1.5); follow_lights(pf,N); flakes(70,N,(-2,18,-3,3,-1,9),mm['leaf'],5,fall=.35)
    cam=camera(40,.34); cam_path(cam,N,lambda f:(pf(f)+V((lerp(2.3,.9,prog(f,1,N)),lerp(-6.7,-5.9,prog(f,1,N)),lerp(1.35,1.15,prog(f,1,N)))),pf(f)+V((lerp(.8,.5,prog(f,1,N)),0,1.25)),lerp(-1.5,1.5,prog(f,1,N)),40),focus=lambda f:pf(f)+V((0,-.2,.9)))
# ---------------------------------------------------------------- 4. one leap, held
@shot('n04',48)
def n04(sc,N):
    mm=mats(); night_world(mm,(-.7,20,2.1,4.4)); P=[(-2.7,-1.1),(2.8,-.35)]; rocks(mm,P,.85); back_range(mm,NIGHT,-8,8,seed=31,hs=(-2.6,-2.4,-1.8,-1.2)); clouds(mm,[(-4,3,-1.0,4.4),(4.4,5,-.6,5.4)],drift=.3,N=N); g=Goat3D('white',1.0,GS)
    def fn(f): u=lerp(.27,.77,prog(f,-3,N+5)); d=hop3(u,P[0],P[1],GS,1.35,f*.45); d['lid']=blink(f,25); d['face']=76; d['head']=(d['head'][0],lerp(-22,0,smooth(prog(f,26,42))),0); return d
    g.act(N,fn); nightlights(.3,.2,.80,1.3); flakes(60,N,(-3.5,3.5,-2.6,2.5,-1,3.5),mm['leaf'],8,fall=.22,wind=-.35)
    X=lambda f:lerp(-1.25,1.45,prog(f,1,N)); cam=camera(50,.26); cam_path(cam,N,lambda f:((X(f)+.7,-5.0,1.0),(X(f)+.32,0,1.42),lerp(-3,2.5,prog(f,1,N)),46),focus=lambda f:(X(f)+.2,-.3,1.4))
# ---------------------------------------------------------------- 5. summit, silence
SUM=[(-1.1,-.4),(1.2,.75),(3.6,2.05),(6.7,3.65)]; SX,SZ=SUM[-1]
K7=GS; X7=11.05; Z7=2.55                      # the aircraft waits on the next summit, at the scale of the goat
def summit(mm,table=False):
    rocks(mm,SUM,.80,((1,1.3,-.5),(2,1.2,-.55)))
    if table: rock(mm,X7,Z7,2.35,9,17,GREEN2,y=0,squash=.62)
    else: rock(mm,10.4,1.0,.95,9,17,GREEN2)
    back_range(mm,NIGHT,-6,18,seed=41,hs=(2.0,2.4,2.8,3.0)); clouds(mm,[(2.6,1.9,.2,4.2),(10.4,2.6,1.6,5.0),(5.8,3.0,1.9,5.4),(-1,5,1.2,6),(13.5,6,3.4,7),(4,11,3.8,9)],drift=.3,N=96)
@shot('n05',96)
def n05(sc,N):
    mm=mats(); night_world(mm,(6.0,20,5.6,4.6)); summit(mm); g=Goat3D('white',.6,GS)
    hold=lambda f:dict(head=(lerp(4,26,smooth(prog(f,64,84))),lerp(0,-26,look_at_cam(f,50,62,ease=6)),0),ear=(4+18*math.sin(max(0,f-64)*.9)*math.exp(-max(0,f-64)/6),0),face=lerp(90,70,smooth(prog(f,49,60))))
    climb3(g,N,SUM,-18,24,0,hold,blinks=(20,56,83)); pf=smoothed(gpos(SUM,-18,24),11); nightlights(0,.2,1.5,1.7); follow_lights(pf,N); flakes(60,N,(2,12,-3,2.5,1,9),mm['leaf'],9,fall=.3); cam=camera(38,.30)
    def cf(f): k=smoother(prog(f,4,62)); p=pf(f); return (V((lerp(p.x+1.8,7.6,k),lerp(-6.3,-7.0,k)+.6*smooth(prog(f,60,112)),lerp(p.z+.5,4.55,k))),V((lerp(p.x+.6,6.95,k),0,lerp(p.z+1.2,5.0,k))),lerp(2.5,0,k),lerp(36,40,k))
    cam_path(cam,N,cf,focus=lambda f:pf(f)+V((0,-.2,1.1)))
# ---------------------------------------------------------------- 6. the machine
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
def led(n='st_led'): return [n_ for n_ in bpy.data.materials[n].node_tree.nodes if n_.type=='BSDF_PRINCIPLED'][0]
def gate_scene(mm,N):
    night_world(mm,(6.4,22,5.9,4.5)); summit(mm,table=True); c=craft_toy(lite=False,smear=False); c.root.location=(X7,0,Z7); c.root.scale=(K7,)*3; c.root.rotation_euler=(0,0,math.radians(FACE_R-12))
    for i,o in enumerate(c.props): o.rotation_euler.z=math.radians(i*37+15)
    return c
@shot('n07',48)
def n07(sc,N):
    """the cloud draws back: Dream ST is parked on the next summit, rotors still, seat empty"""
    mm=mats(); c=gate_scene(mm,N); g=Goat3D('white',.6,GS); e=led().inputs['Emission Strength']; v=e.default_value; keyval(led(),"inputs['Emission Strength']",[(1,0),(16,0),(18,v*1.8),(24,v)])
    g.act(N,lambda f:idle(f,at=(SX,0,SZ),face=80,head=(lerp(20,-8,smooth(prog(f,5,20)))+5*math.sin(max(0,f-20)*.6)*math.exp(-max(0,f-20)/8),0,5*smooth(prog(f,26,34))),ear=(lerp(6,-20,smooth(prog(f,12,20)))+10*math.sin(max(0,f-20)*.9)*math.exp(-max(0,f-20)/6),0),hip=(0,.30-.03*smooth(prog(f,30,44)),.600-.03*smooth(prog(f,34,46))),lid=blink(f,9,27,30),tail=(14*math.sin(f*.9),20*math.sin(f*.9))))
    cloud_wake(mm,N,X7-.2,Z7+1.5); stage_lights(9.0,4.2,.40); hero(X7,Z7+.3); flakes(80,N,(4,15,-3,2.5,2,9),mm['leaf'],12,fall=.25,wind=.5)
    cam=camera(36,.40); cam_path(cam,N,lambda f:((lerp(9.9,9.4,smooth(prog(f,1,N))),lerp(-8.6,-9.3,smooth(prog(f,1,N))),lerp(4.3,4.7,smooth(prog(f,1,N)))),(lerp(9.7,9.35,prog(f,1,N)),0,lerp(4.0,4.15,smooth(prog(f,1,N)))),lerp(-2,0,prog(f,1,N)),35),focus=lambda f:(X7-1.5,-.8,4.4))
@shot('n08a',20)
def n08a(sc,N):
    """it jumps"""
    mm=mats(); c=gate_scene(mm,N); g=Goat3D('white',.6,GS); a=(SX,SZ); b=(X7-.35,Z7+.55)
    def fn(f): d=hop3(lerp(.13,.72,prog(f,0,N+1)),a,b,GS,1.25,f); d['lid']=0; d['head']=(d['head'][0],-14,0); return d
    g.act(N,fn); clouds(mm,[(6.4,-2.2,.9,3.4),(14.4,-2.0,1.0,3.6)],drift=.2,N=N); stage_lights(9.0,4.4,.40); hero(X7,Z7+.3); flakes(80,N,(4,15,-3,2.5,2,9),mm['leaf'],13,fall=.25,wind=.6)
    cam=camera(36,.40); cam_path(cam,N,lambda f:((lerp(9.1,9.9,smooth(prog(f,1,N))),lerp(-9.0,-8.3,smooth(prog(f,1,N))),4.5),(lerp(8.9,9.6,smooth(prog(f,1,N))),0,4.75),lerp(0,1.2,prog(f,1,N)),35),focus=lambda f:(lerp(7,9.6,prog(f,1,N)),-.3,5.0))
@shot('n08b',28)
def n08b(sc,N):
    """it drops into the seat, wriggles, takes the sticks; only then do the rotors turn"""
    mm=mats(); night_world(mm,(1.7,22,3.3,4.2)); rock(mm,0,0,1.75,9,17,GREEN2,squash=.66); back_range(mm,NIGHT,-9,9,seed=41,hs=(-1.4,-.8,-.2,.2)); clouds(mm,[(-5.2,3.0,-.4,4.6),(5.2,3.4,-.2,4.8),(0,6,.6,7)],drift=.2,N=N)
    c=craft_toy(lite=False,smear=False); g=Goat3D('white',1.0,SG); g.o.parent=c.root; LAND=8; ON=20; dip=lambda f:-.055*math.sin(clamp((f-LAND)/8)*math.pi)*math.exp(-max(0,f-LAND)/7) if f>LAND else 0
    animate(1,N,lambda f:(setattr(c.root,'location',(0,0,dip(f)+.006*math.sin(f*2.1)*prog(f,ON,N))),setattr(c.root,'rotation_euler',(math.radians(-60*dip(f)*.25),0,math.radians(38)))),[c.root])
    for i,o in enumerate(c.props): o.rotation_euler.z=math.radians(i*37+15)
    def spin(f):
        for i,o in enumerate(c.props): o.rotation_euler.z=math.radians((1 if i%2 else -1)*(i*37+15+1.5*max(0,f-ON)**2.3))
    animate(1,N,spin,c.props)
    def fn(f):
        if f<=LAND:
            u=prog(f,1,LAND); h=1.15*(1-u**1.6); w=smooth(prog(u,.45,1)); S_=SEATED(); up=lambda k,z,o:mx(tuple(p+q for p,q in zip(S_[k],o)),S_[k],w); t=lambda p:(p[0],p[1],p[2]+h)
            return {**S_,'hip':t(S_['hip']),'pit':lerp(88,120,w),'fL':t(up('fL',0,(.05,-.10,.42))),'fR':t(up('fR',0,(-.05,-.10,.42))),'hL':t(up('hL',0,(.06,.02,-.10))),'hR':t(up('hR',0,(-.06,.02,-.10))),'head':(lerp(-16,-6,w),-6,0),'ear':(-46*(1-.3*u),0),'lid':0,'sq':lerp(1,S_['sq'],smooth(prog(f,LAND-2.5,LAND+.2))),'sc':wave(f,1,.9,5.5),'at':(0,0,0)}
        v=f-LAND; k=math.exp(-v/4.5); q=.045*math.sin(min(math.pi,v*.55))*math.exp(-v/9); wr=6*math.sin(v*1.3)*math.exp(-abs(v-6)/3.5); S_=SEATED(); grab=smooth(prog(v,5,10)); lift=lambda s_:(S_['f'+('L' if s_>0 else 'R')][0]*(1-.12*(1-grab)),S_['fL'][1]+.03*(1-grab),S_['fL'][2]+.10*(1-grab)*abs(math.sin(v*.8+s_)))
        cam_=look_at_cam(f,14,60,ease=5); return {**S_,'hip':(S_['hip'][0]+.012*math.sin(v*1.3)*math.exp(-abs(v-6)/3.5),S_['hip'][1],S_['hip'][2]-q),'roll':wr*.6,'fL':lift(1),'fR':lift(-1),'head':(-2-14*k*math.cos(v*.9)+3*cam_,-20*cam_,wr-5*cam_),'ear':(34*k*math.cos(v*.95)+3,0),'lid':max(blink(f,LAND+1,21),.55*k),'sc':wave(f,1,.7,1.6+3*k),'at':(0,0,0)}
    g.act(N,fn); nightlights(-.2,.4,.62,1.3); glow('hero',(-1.8,-4.2,2.4),(0,0,.95),1.6,120,(1,.90,.80)); glow('top',(.4,-1.8,4),(0,0,.6),2.6,150,(1,.93,.84)); flakes(40,N,(-3,3,-2.5,2.5,0,3),mm['leaf'],13,fall=.3,wind=.6)
    cam=camera(50,.36); cam_path(cam,N,lambda f:((lerp(.10,-.02,smooth(prog(f,1,N))),lerp(-4.0,-3.55,smooth(prog(f,1,N))),lerp(1.10,.84,smooth(prog(f,4,N)))),(.02,0,lerp(1.0,.93,smooth(prog(f,1,10)))),lerp(-1,1,prog(f,1,N)),lerp(46,54,smooth(prog(f,6,N)))),focus=lambda f:(-.05,-.35,1.0))
@shot('n09',48)
def n09(sc,N):
    """up through the clouds, close enough to see it enjoy this"""
    mm=mats(); night_world(mm,(12.4,30,12.0,5)); c=craft_toy(); c.spin(1,N,97); g=Goat3D('white',.8,SG); g.o.parent=c.root; P=lambda f:V((lerp(0,15.5,(f-1)/47),0,9.2*max(0,(f-1)/47)**1.15))
    animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(-13+3*math.sin(f*.12)),math.radians(5*math.sin(f*.1)),math.radians(FACE_R-54)))),[c.root])
    g.act(N,lambda f:SEATED(at=(0,0,0),head=(5+3*math.sin(f*.17),lerp(0,-20,look_at_cam(f,16,32)),3*math.sin(f*.12)),ear=(-14+9*math.sin(f*1.1),-26),lid=blink(f,17,31),sc=wave(f,1.3,1.0,4.6),fL=(.270,-.205+.02*math.sin(f*.2),.655),fR=(-.270,-.205-.02*math.sin(f*.2),.655)))
    back_range(mm,NIGHT,-6,22,slope=.50,seed=51,hs=(-2.6,-2.0,-1.4,-1.0)); clouds(mm,[(2,3.0,1.2,4.6),(7.5,3.4,4.5,5),(13,3.0,7.8,5),(1,8,5,7),(12,10,12,9),(19,4,11,6)],drift=.3,N=N); stage_lights(0,.5,.45); glow('cab',(-1.4,-3.2,2.3),(0,0,1.0),1.2,130,(1,.88,.74)); follow_lights(P,N,('key','rim','cool','top','und','cab')); flakes(90,N,(-2,20,-3,3,-1,13),mm['leaf'],14,fall=.6,wind=-1.2)
    cam=camera(38,.42); cam_path(cam,N,lambda f:(P(f)+V((lerp(1.0,.1,prog(f,1,N)),lerp(-3.7,-4.5,prog(f,1,N)),lerp(1.75,1.85,prog(f,1,N)))),P(f)+V((lerp(.12,.05,prog(f,1,N)),0,lerp(.78,.88,prog(f,1,N)))),lerp(3,-2,prog(f,1,N)),41),focus=lambda f:P(f)+V((0,-.3,1.0)))
# ---------------------------------------------------------------- 7. new year's morning
def dawn(mm,N,x0=-10,x1=10,H=-3.2,seed=61,sun=(0,26,6,5.5),e=2.0,ys=(4.5,8,13,19),hs=(3.0,3.8,4.4,5.0)):
    s=dawn_world(mm,sun,e); back_range(mm,DAWN,x0,x1,H=H,seed=seed,e=.55,col=(1,.62,.30),ys=ys,hs=hs); return s
DCL=((.92,.86,.72),(.90,.52,.28))
def daylights(x=0,z=0,k=.72): glow('key',(x-4,-7,z+5.5),(x,0,z+.9),2.8,640*k,(1,.88,.72)); glow('rim',(x+3.8,3,z+4.4),(x,0,z+1),1.8,480*k,(1,.62,.26)); glow('cool',(x+5,-5.5,z+1.0),(x,0,z+.6),3,150*k,(1,.80,.70)); glow('top',(x,-2,z+5.4),(x,0,z),3.4,430*k,(1,.95,.88),sy=.8); glow('und',(x,-3.4,z-2.4),(x,0,z+.4),2.6,260*k,(1,.50,.20))
@shot('n10',48)
def n10(sc,N):
    mm=more_mats(mats()); dawn(mm,N,sun=(5.2,24,7.4,5.6)); c=craft_toy(); c.spin(1,N,97); g=Goat3D('white',.6,SG); g.o.parent=c.root; P=lambda f:V((lerp(-4.2,4.0,prog(f,-4,N+6)),0,lerp(-.3,1.7,smooth(prog(f,-10,N+10)))+.08*math.sin(f*.2)))
    animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(-3+7*prog(f,0,N)),math.radians(5*math.sin(f*.09)),math.radians(FACE_R-lerp(18,36,prog(f,0,N)))))),[c.root])
    g.act(N,lambda f:SEATED(at=(0,0,0),head=(4+3*math.sin(f*.17),lerp(4,-16,look_at_cam(f,22,60)),0),ear=(-10+8*math.sin(f*1.0),-20),lid=blink(f,12,24),sc=wave(f,1.2,.95,4.2)))
    clouds(mm,[(-5.5,2.8,-1.6,5),(5.6,2.6,-1.4,5.2),(-1,6,-.8,7),(9,9,1.2,8),(-9.5,9,1.4,8)],DCL,drift=.4,N=N); clouds(mm,[(-4.6,-2.6,-2.0,4),(5,-2.4,-2.3,4.2)],((.90,.80,.64),(.85,.40,.18)),drift=.4,N=N); daylights(0,.6,1.0); follow_lights(P,N,('key','rim','cool','top','und')); fm=[mm['fw1'],mm['fw2'],mm['fw3']]
    for x,y,z,R,t in((-7.0,15,6.6,2.8,1),(12.6,15,7.6,3.0,13),(-3.0,17,9.6,2.4,25),(.6,17,12.0,2.2,37)): firework(x,y,z,R,t,fm,N,int(t),life=60)
    flakes(110,N,(-7,7,-3.4,3,-1,7),mm['leaf'],15,fall=.7,wind=.5); cam=camera(36,.42); cam_path(cam,N,lambda f:((P(f).x*.80+.35,lerp(-6.4,-4.9,prog(f,1,N)),lerp(.8,2.32,prog(f,1,N))),(P(f).x*.86,0,P(f).z+.80),lerp(-2,2,prog(f,1,N)),42),focus=lambda f:P(f)+V((0,-.4,1)))
@shot('n11',48)
def n11(sc,N):
    """straight at us through the lanterns"""
    mm=more_mats(mats()); dawn(mm,N,sun=(-2.4,24,5.2,4.8),seed=71); c=craft_toy(); c.spin(1,N,97); g=Goat3D('white',.8,SG); g.o.parent=c.root; P=lambda f:V((lerp(-1.3,.25,smooth(prog(f,-6,N+6))),lerp(4.6,-4.1,prog(f,-2,N+4)),lerp(.2,.72,prog(f,1,N))+.08*math.sin(f*.2)))
    animate(1,N,lambda f:(setattr(c.root,'location',P(f)),setattr(c.root,'rotation_euler',(math.radians(8),math.radians(lerp(-9,7,smooth(prog(f,1,N)))),math.radians(lerp(26,40,prog(f,1,N)))))),[c.root])
    g.act(N,lambda f:SEATED(at=(0,0,0),head=(2+3*math.sin(f*.17),lerp(-4,-24,smooth(prog(f,14,30))),lerp(0,-6,smooth(prog(f,22,34)))),ear=(-12+9*math.sin(f*1.05),-20),lid=blink(f,15,33),sc=wave(f,1.2,1.0,4.4)))
    clouds(mm,[(-6,9.5,-1.4,6),(6,9.0,-1.0,6.4)],DCL,drift=.4,N=N); daylights(0,.6,1.0); follow_lights(lambda f:P(f),N,('key','rim','cool','top','und'))
    L=[(-4.4,-2.0,-1.2,.42),(4.2,-2.6,-.6,.46),(-3.2,1.6,1.7,.46),(3.6,2.4,-.6,.50),(-5.4,4.6,-.4,.55),(5.6,5.6,2.2,.55),(1.6,6.4,3.1,.5),(-1.8,8.6,3.6,.55),(-6.8,8.2,3.2,.6),(7.8,9.6,.4,.6)]; lanterns(L,N); flakes(90,N,(-6,6,-5,5,-1,6),mm['leaf'],16,fall=.6,wind=.4)
    cam=camera(36,.45); cam_path(cam,N,lambda f:((lerp(1.0,.3,prog(f,1,N)),-7.8,lerp(1.0,1.16,prog(f,1,N))),(P(f).x*.8,P(f).y*.2,P(f).z+lerp(1.0,.88,prog(f,1,N))),lerp(1.5,-1.5,prog(f,1,N)),42),focus=lambda f:P(f)+V((0,-.7,1)))
@shot('n12',72)
def n12(sc,N):
    """three goats bring good fortune: one to each aircraft"""
    mm=more_mats(mats()); dawn(mm,N,-14,14,H=-4.2,sun=(0,26,5.6,6.2),seed=81,ys=(7,10.5,15,20)); Z_=(0,0,0); A_=[]
    c=craft_toy(); g=Goat3D('white',.6,SG); A_.append((c,g,V((0,-.2,.25)),FACE_R-60,0,SEATED)); p=Fleet('pro'); gp=Goat3D('gold',.45,SG); A_.append((p,gp,V((-3.05,1.4,.30)),FACE_R-38,1,PRO)); u=Fleet('urban'); gu=Goat3D('brown',.45,SG); A_.append((u,gu,V((2.95,1.5,.10)),FACE_R-158,2,STANDING))
    for c_,g_,*_ in A_: g_.o.parent=c_.root; c_.spin(1,N,97)
    def fn(f):
        for c_,g_,o,yaw,i,_ in A_: t=prog(f,-6+i*5,40+i*5); c_.root.location=o+V((0,0,lerp(-5.2,0,outq(t,3))+.08*math.sin(f*.13+i*2))); c_.root.rotation_euler=(math.radians(lerp(-6,2,t)),math.radians(2.5*math.sin(f*.1+i*2)),math.radians(yaw+3*math.sin(f*.05+i)))
    animate(1,N,fn,[a[0].root for a in A_])
    for c_,g_,o,yaw,i,pose in A_: k0=30+i*5; g_.act(N,lambda f,i=i,pose=pose,k0=k0:pose(at=Z_,head=(2+3*math.sin(f*.17+i)+9*math.sin(math.pi*prog(f,50+2*i,62+2*i)),lerp((-14,-10,18)[i],(-28,-38,34)[i],smooth(prog(f,k0,k0+9))),(-5,4,5)[i]*smooth(prog(f,k0,k0+9))),ear=(-6+8*math.sin(f*.8+i),-8),lid=blink(f,k0,k0+24),sc=wave(f+i*7,1.0,.8,3.0)))
    clouds(mm,[(-6.5,5.4,-1.8,6),(6.8,5.2,-1.5,6),(0,6.4,-2.0,7),(-11,12,1.2,9),(11,12,1.6,9)],DCL,drift=.4,N=N); clouds(mm,[(-4.8,-2.6,-2.3,4.6),(5,-2.4,-2.4,4.8),(0,-3,-2.75,4.4)],((.90,.80,.64),(.85,.40,.18)),drift=.4,N=N); daylights(0,.6,.95); glow('kl',(-6.4,-3,5),(-4.0,1.9,1.5),2.2,420,(1,.88,.72)); glow('kr',(6.4,-3,5),(3.6,1.9,1.5),2.2,420,(1,.88,.72)); fm=[mm['fw1'],mm['fw2'],mm['fw3']]
    for x,y,z,R,t in((-8.6,17,8.4,2.9,1),(8.8,17,9.0,3.0,13),(-4.6,18,11.6,2.4,25),(4.8,18,11.8,2.5,37),(-10.5,17,12.2,2.2,49),(10.6,17,12.6,2.3,49)): firework(x,y,z,R,t,fm,N,int(t),life=80)
    flakes(130,N,(-8,8,-4,4,-1,8),mm['leaf'],18,fall=.7,wind=.4); cam=camera(34,.45); cam_path(cam,N,lambda f:((lerp(.8,-.2,smooth(prog(f,1,N))),lerp(-6.9,-7.7,smooth(prog(f,1,N))),lerp(.9,1.35,smooth(prog(f,1,N)))),(.12,0,lerp(1.2,1.4,smooth(prog(f,1,N)))),0,32),focus=lambda f:(0,-.4,1.2))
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
