"""Dream ST / Pro / Urban as painted miniatures for the Spring film: the real models, satin lacquer instead of carbon and steel, gilded clouds on the cowls."""
SIDE=json.load(open('/home/user/productvideo/cg2027/spring/side.json'))
def side(k,n): return shapely.from_wkt(SIDE[k][n])
def scrolls(kind,g,dz=0):
    """cloud scrolls, crescents and drops, clipped so that a rim of paper always stays"""
    a,b,c,d=g.bounds; H=[]; sp=lambda x,z,r,s,w=.020:H.append(stroke(spiral((x,z),r,r*.14,90-s*40,90+s*400,70),taper(w,.45)))
    if kind=='F':      # nose cowl
        sp(.73,.590,.092,1); sp(1.335,.610,.070,-1,.016); H.append(stroke(cr([(.86,.545),(.97,.61),(1.10,.675),(1.21,.665)],0),taper(.020,.6))); H.append(stroke(cr([(.82,.50),(.93,.555),(1.04,.615)],0),taper(.014,.6)))
        H+=[drop((.90+.075*i,.655+.012*i),62,.052,.020,.3) for i in range(4)]
    else:
        sp(-.76,.685,.082,-1); H.append(stroke(cr([(-.88,.635),(-1.0,.655),(-1.13,.675),(-1.26,.66)],0),taper(.020,.6))); H.append(stroke(cr([(-.90,.60),(-1.04,.615),(-1.18,.62)],0),taper(.013,.6))); H+=[drop((-1.18+.075*i,.718),118,.040,.016,-.3) for i in range(3)]+[drop((-1.30,.655),184,.10,.018)]
    return shapely.affinity.translate(U(*H),0,dz).intersection(g.buffer(-.020))
def cloudmask():
    """side-projected gold line art (u: -y from -1.6 to 1.6, v: z from .35 to .95)"""
    p=f'{SP}/tex/cowl_gold.png'
    if not os.path.exists(p):
        from PIL import Image,ImageDraw; W,H=6400,1200; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); q=lambda P:[((x+1.6)/3.2*W,(1-(z-.35)/.60)*H) for x,z in P]
        for k,g in(('F',side('st','cowlF')),('R',side('st','cowlR'))):
            for a in getattr(scrolls(k,unary_union([Polygon(t.exterior) for t in getattr(g,'geoms',[g])])),'geoms',[]):
                if a.geom_type=='Polygon': d.polygon(q(a.exterior.coords),fill=255)
        im.resize((3200,600),3).save(p)
    return p
def gild(m):
    nt=m.node_tree; N=nt.nodes; L=nt.links; b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); e=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],sp.inputs[0])
    mx=lambda k,o:(lambda n:(setattr(n,'operation','MULTIPLY_ADD'),n.inputs[1].__setattr__('default_value',k),n.inputs[2].__setattr__('default_value',o),n)[-1])(N.new('ShaderNodeMath')); u=mx(-1/3.2,.5); v=mx(1/.60,-.35/.60); L.new(sp.outputs[1],u.inputs[0]); L.new(sp.outputs[2],v.inputs[0]); c=N.new('ShaderNodeCombineXYZ'); L.new(u.outputs[0],c.inputs[0]); L.new(v.outputs[0],c.inputs[1])
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(cloudmask(),check_existing=True); t.image.colorspace_settings.name='Non-Color'; t.extension='CLIP'; L.new(c.outputs[0],t.inputs[0])
    k=t.outputs[0]
    if b.inputs['Base Color'].links:      # only where the livery is orange or white, never across the black belly
        se=N.new('ShaderNodeSeparateColor'); L.new(b.inputs['Base Color'].links[0].from_socket,se.inputs[0]); st=N.new('ShaderNodeMath'); st.operation='GREATER_THAN'; st.inputs[1].default_value=.45; L.new(se.outputs[0],st.inputs[0]); ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; L.new(st.outputs[0],ml.inputs[0]); L.new(k,ml.inputs[1]); k=ml.outputs[0]
    for nm,gold_v in(('Base Color',(1,.80,.42,1)),('Metallic',.45),('Roughness',.30)):
        i=b.inputs[nm]; col=nm=='Base Color'; m_=N.new('ShaderNodeMix'); m_.data_type='RGBA' if col else 'FLOAT'; A_,B_,O_=(m_.inputs[6],m_.inputs[7],m_.outputs[2]) if col else (m_.inputs[2],m_.inputs[3],m_.outputs[0]); m_.inputs[0].default_value=0; L.new(k,m_.inputs[0])
        if i.links: L.new(i.links[0].from_socket,A_)
        else: A_.default_value=i.default_value
        B_.default_value=gold_v; L.new(O_,i)
TOY=dict(st_satin=((.040,.030,.055),0,.34),st_powder=((.040,.030,.055),0,.36),st_carbon=((.030,.024,.042),0,.40),st_steel=((.055,.040,.060),0,.40),st_alu=((1,.60,.22),1,.30),st_rubber=((.05,.035,.05),0,.6))
def toy(objs):
    seen=set()
    for o in objs:
        if o.type!='MESH': continue
        for sl in o.material_slots:
            m=sl.material
            if not m or m.name in seen: continue
            seen.add(m.name); k=m.name.split('.')[0]
            if k in TOY:
                c,me,ro=TOY[k]; b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
                for nm,v in(('Base Color',(*c,1)),('Metallic',me),('Roughness',ro),('Coat Weight',.25)):
                    for l in list(b.inputs[nm].links): m.node_tree.links.remove(l)
                    b.inputs[nm].default_value=v
                for l in list(b.inputs['Normal'].links): m.node_tree.links.remove(l)
            elif k in('st_livN','st_livM','st_livA','st_livB','st_livC','st_white') and 'cowl' in o.name: gild(m)
def craft_toy(lite=True,smear=True): c=Craft(lite=lite,smear=smear); toy(c.d.values()); return c

# ------------------------------------------------------------------ rock pillars: horizontal sheets, stacked
def rock(mm,x,z,w=.72,H=9,seed=0,pal=None,y=0,squash=.86):
    pal=pal or GREEN; r=np.random.default_rng(seed); n=88; th=np.linspace(0,2*np.pi,n,endpoint=False); c,s_=np.cos(th),np.sin(th); V_=[];F=[];M=[]; ph=r.uniform(0,9,3)
    def ring(R,zz,k): q=R*(1+.10*np.sin(2*th+ph[0]+zz*.9)+.055*np.sin(3*th+ph[1]-zz*1.7)+.030*np.sin(7*th+ph[2]+zz*3)+.012*np.sin(13*th+k*2.1)); return np.stack([q*c,q*s_*squash,np.full(n,zz)],1)
    def layer(R,z0,z1,mats_,k,rim=.012):
        b=len(V_); 
        for P_ in(ring(R,z0,k),ring(R,z1,k),ring(R-rim,z1+.001,k),ring(max(.02,R-.45),z1+.001,k)): V_.extend(map(tuple,P_))
        for i in range(n):
            j=(i+1)%n
            for l,m in((0,mats_[0]),(1,2),(2,mats_[1])): F.append((b+l*n+i,b+l*n+j,b+(l+1)*n+j,b+(l+1)*n+i)); M.append(m)
        F.append(tuple(b+3*n+i for i in range(n))); M.append(mats_[1])
    z1=0; k=0
    for R_,t in((w*1.03,.045),(w*1.10,.05),(w*1.02,.05)): layer(R_*(1+.02*math.sin(12.3*k)),z1-t,z1,(3,3),k); z1-=t; k+=1
    while z1>-H:
        t=min(.30,.055+.030*-z1)*r.uniform(.75,1.3); R_=w*(.90+.10*math.sin(-z1*2.3+ph[0])*min(1,-z1)+.16*(-z1)**.95)*r.uniform(.955,1.045); layer(R_,z1-t,z1,(0,1),k); z1-=t; k+=1
    me=bpy.data.meshes.new('rock'); me.from_pydata(V_,[],F); nm=f'rk{hash(pal)%9999}'
    if nm not in bpy.data.materials: paper(nm,*pal,(-5.0,-.1),trans=0,fib=.8); paper(nm+'t',tuple(min(1,q*1.5) for q in pal[0]),pal[1],(-5.0,0),trans=0,fib=.8)
    if 'moss3' not in bpy.data.materials: paper('moss3',(.14,.62,.34),(.06,.42,.28),(-.2,0),trans=0,sheen=.5)
    for m in(nm,nm+'t'): me.materials.append(bpy.data.materials[m])
    me.materials.append(mm['gold']); me.materials.append(bpy.data.materials['moss3']); me.polygons.foreach_set('material_index',M); me.update(); o=link(bpy.data.objects.new('rock',me)); o.location=(x,y,z); return o
def rocks(mm,P,w=.72,pines=(),H=9,pal=(GREEN,GREEN2)):
    for i,(x,z) in enumerate(P): rock(mm,x,z,w*(1+.05*math.sin(i*2.7)),H,i+2,pal[i%2])
    pm=paper('pine',(.045,.28,.18),(.010,.07,.07),(0,1.2),trans=.2)
    for i,h,dx in pines: x,z=P[i]; o=sheet(pine(h,i+3),pm,mm['gold'],.016,'pine',.001); o.location=(x+dx,.42,z-.06)
# ------------------------------------------------------------------ the other two models
class Fleet(Craft):
    """Pro / Urban with the same interface as Craft"""
    def __init__(s,kind):
        with bpy.data.libraries.load(f'{LIB}/{kind}.blend') as (a,b): b.collections=[kind.upper()]
        link_col(b.collections[0]); s.root=[o for o in b.collections[0].objects if o.type=='EMPTY'][0]; s.root.rotation_mode='XYZ'; s.smear=[]
        if kind=='pro':
            for nm,x,y,z in [('FL_u',1.24,-1.12,.945),('FL_l',1.24,-1.12,.52),('FR_u',-1.24,-1.12,.945),('FR_l',-1.24,-1.12,.52),('RL_u',1.24,1.14,.945),('RL_l',1.24,1.14,.52),('RR_u',-1.24,1.14,.945),('RR_l',-1.24,1.14,.52)]:
                e=link(bpy.data.objects.new('prop_'+nm,None)); e.location=(x,y,z); s.smear.append(s._smear(e))
        else: s.smear=[s._smear((lambda e:(setattr(e,'location',(x,y,.33)),e)[1])(link(bpy.data.objects.new('prop_u',None)))) for x in(.74,-.74) for y in(.74,-.74)]
        for o in b.collections[0].objects:
            for sl in getattr(o,'material_slots',()):
                m=sl.material; P_=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'] if m and m.node_tree else []
                if P_ and 'black' in m.name:
                    for l in list(P_[0].inputs['Base Color'].links): m.node_tree.links.remove(l)
                    P_[0].inputs['Base Color'].default_value=(.040,.030,.055,1); P_[0].inputs['Roughness'].default_value=.36; P_[0].inputs['Coat Weight'].default_value=.25
def PRO(**k):
    P=SEATED(**k); return {**P,**{n:(P[n][0],P[n][1],P[n][2]+.17) for n in('hip','fL','fR','hL','hR')}}
def STANDING(**k):
    """on Urban: upright on the deck, front hooves on the handlebar"""
    P=dict(hip=(0,.86,.98),pit=94,bend=-8,nk=-66,head=(0,0,0),fL=(.20,.50,1.36),fR=(-.20,.50,1.36),ff=(-10,-10),fk=(.8,.3,-.8),hL=(.15,.84,.45),hR=(-.15,.84,.45),hf=0,hk=(.2,-1,0),tail=(-40,0),sc=wave(0,.3,lift=2.2)); P.update(k); return P
