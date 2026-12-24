"""The aircraft in the same paper as the goat: side silhouettes of the real models (side.json, traced by lib/silhouette.py),
cut into layers, backed with gold leaf. Craft space as before: nose = -Y, up = Z; the layers face the lens when FACE_R is applied."""
SIDE=json.load(open('/home/user/productvideo/cg2027/spring/side.json'))
def side(k,n): return shapely.from_wkt(SIDE[k][n])
def cmats(mm):
    if 'st_led' in bpy.data.materials: return {k:bpy.data.materials['c_'+k] for k in('or','ord','ink','inkd','iv','lin')}|{'led':bpy.data.materials['st_led']}
    M=dict(ink=paper('c_ink',(.034,.030,.050),(.016,.014,.026),(0,1.3),trans=0,rough=.62),inkd=paper('c_inkd',(.075,.018,.022),(.030,.008,.012),(0,1.3),trans=0),iv=paper('c_iv',(.93,.86,.74),(.86,.74,.58),(.3,1.6),trans=.12),lin=paper('c_lin',(.36,.020,.014),(.18,.010,.010),(0,.9),trans=.1))
    M['or']=paper('c_or',(1,.135,.004),(.92,.085,.0),(.4,.85),trans=.10,rough=.66); M['ord']=paper('c_ord',(.52,.050,.004),(.36,.030,.002),(.4,.85),trans=.05)
    l=mat('st_led',(.05,.6,.25),0,.5); b=l.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.06,1,.12,1); b.inputs['Emission Strength'].default_value=1.7; M['led']=l; return M
def scrolls(kind,g,dz=0):
    """cloud scrolls, crescents and drops, clipped so that a rim of paper always stays"""
    a,b,c,d=g.bounds; H=[]; sp=lambda x,z,r,s,w=.020:H.append(stroke(spiral((x,z),r,r*.14,90-s*40,90+s*400,70),taper(w,.45)))
    if kind=='F':      # nose cowl
        sp(.73,.590,.092,1); sp(1.335,.610,.070,-1,.016); H.append(stroke(cr([(.86,.545),(.97,.61),(1.10,.675),(1.21,.665)],0),taper(.020,.6))); H.append(stroke(cr([(.82,.50),(.93,.555),(1.04,.615)],0),taper(.014,.6)))
        H+=[drop((.90+.075*i,.655+.012*i),62,.052,.020,.3) for i in range(4)]
    else:
        sp(-.76,.685,.082,-1); H.append(stroke(cr([(-.88,.635),(-1.0,.655),(-1.13,.675),(-1.26,.66)],0),taper(.020,.6))); H.append(stroke(cr([(-.90,.60),(-1.04,.615),(-1.18,.62)],0),taper(.013,.6))); H+=[drop((-1.18+.075*i,.718),118,.040,.016,-.3) for i in range(3)]+[drop((-1.30,.655),184,.10,.018)]
    return shapely.affinity.translate(U(*H),0,dz).intersection(g.buffer(-.020))
def rotor(R):
    """two leaf blades with a slit each"""
    B=[]
    for s in(0,180): q=cr([(.05,.018),(.22*R/.75,.060),(.50*R/.75,.052),(R*.93,.030),(R,.004,1),(R*.90,-.018),(.40*R/.75,-.030),(.05,-.018)]); h=drop((.20*R/.75,.016),1.5,R*.62,.020); B+=[shapely.affinity.rotate(poly(q).difference(poly(h)),s,origin=(0,0))]
    return unary_union(B+[Point(0,0).buffer(.062)])
def swirl(R):
    """the papercut way to draw spin: tapering arcs"""
    G=[]
    for r,n,L,w in((R*.99,2,112,.052),(R*.76,2,80,.040)):
        for k in range(n):
            a=np.radians(np.linspace(0,L,40)+k*360/n+r*220); G.append(poly(stroke(np.stack([r*np.cos(a),r*np.sin(a)],1),lambda u,w=w:w*(u**.7)*min(1,(1-u)*7+.25)+.002)))
    return unary_union(G)
def flat(g,m,e,th,name,par,loc,tilt=0,squash=1):
    """horizontal sheet: geometry lies in x-y"""
    h=link(bpy.data.objects.new(name+'_h',None)); h.parent=par; h.location=loc; h.rotation_euler=(math.radians(tilt),0,0); h.scale.y=squash; s=link(bpy.data.objects.new(name+'_s',None)); s.parent=h; s.rotation_mode='XYZ'; o=sheet(g,m,e,th,name,.0008); o.parent=s; o.rotation_euler=(math.radians(-90),0,0); return s
class PaperCraft:
    ROT={'st':(1.14,.80,(.39,.71),.74),'pro':(1.13,.86,(.50,.93),.78),'urban':(.74,0,(.30,),.58)}
    def __init__(s,kind,mm):
        s.kind=kind; M=cmats(mm); gold_,leaf=mm['gold'],mm['leaf']; s.root=link(bpy.data.objects.new(kind.upper(),None)); s.root.rotation_mode='XYZ'; e=link(bpy.data.objects.new('art',None)); e.parent=s.root; e.rotation_euler=(0,0,math.radians(-90)); s.props=[]; s.swirls=[]
        def lay(g,m,y,name,rim=0,at=(0,0),under=None):
            o=sheet(g,m,gold_,.012,name,.0010); o.parent=e; o.location=(at[0],y,at[1])
            if rim: b=sheet(g.buffer(rim),under or leaf,gold_,.004,name+'_r',.001); b.parent=e; b.location=(at[0],y+.012,at[1])
        solid=lambda g:unary_union([Polygon(q.exterior) for q in (g.geoms if hasattr(g,'geoms') else [g])])
        def cowl(g,y,front,back,which,dz=0,under=None): g=solid(g.buffer(.006)); h=scrolls(which,g,dz); lay(g.difference(h),front,y,'cowl'+which); lay(g.buffer(.010),under or leaf,y+.013,'cowll'+which); lay(g,back,.17,'cowlb'+which)
        if kind=='st':
            fr=side('st','frame').buffer(.007).buffer(-.002); lay(fr,M['inkd'],.22,'ff'); lay(side('st','pan'),M['lin'],.11,'pan'); lay(solid(side('st','seat').buffer(.012)),M['iv'],.075,'seat'); lay(fr,M['ink'],-.20,'fn',.011)
            cowl(side('st','cowlF'),-.25,M['or'],M['ord'],'F'); cowl(side('st','cowlR'),-.25,M['or'],M['ord'],'R')
            p=solid(side('st','panel').buffer(.012)); lg=shapely.affinity.translate(logo_geo(.47),.045,.527); lay(p.difference(lg),M['iv'],-.262,'panel'); lay(p.buffer(.008),M['or'],-.248,'panelb')
        elif kind=='pro':
            fr=side('pro','frame').buffer(.007).buffer(-.002); lay(side('st','frame').buffer(.007),M['inkd'],.22,'ff'); lay(fr,M['ink'],-.20,'fn',.011)
            for q in side('pro','cowl').geoms:
                if q.area>.03: cowl(q,-.25,M['iv'],M['ord'],'F' if q.centroid.x>0 else 'R',.17,M['or'])
        else:
            fr=side('urban','frame'); lo=unary_union([q for q in fr.intersection(box(-2,-.1,2,.47)).buffer(.010).buffer(-.003).geoms if q.centroid.y>.16]); up=fr.intersection(box(-2,.44,2,2)).buffer(.008); lay(lo,M['inkd'],.42,'df'); lay(lo,M['ink'],-.40,'dn',.011); lay(up,M['ink'],.030,'up',.011); w=U(side('urban','post'),side('urban','grip')).buffer(.012); a,b_,c,d=w.bounds; sl=U(*[drop((c-.115,.62+.17*i),90,.12,.030) for i in range(4)]).intersection(w.buffer(-.016)); lay(solid(w).difference(sl),M['iv'],-.055,'post'); lay(solid(w).buffer(.009),leaf,-.041,'postb')
        X,Y,Z,R=s.ROT[kind]; pod=side('st','podF'); pod=unary_union([q for q in (pod.geoms if hasattr(pod,'geoms') else [pod]) if q.area>.0008]).buffer(.006); a,b_,c,d=pod.bounds; pod=shapely.affinity.translate(pod,-(a+c)/2,-(b_+d)/2); i=0
        for sx in(1,-1):
            for sy in((1,-1) if kind!='urban' else (-1,)):          # far pair first; Urban's rotors sit inside the ducts
                y=sy*Y; dark=sy>0; zc=sum(Z)/len(Z)
                if kind!='urban':
                    k=(Z[1]-Z[0])/(d-b_)*1.02; pg=shapely.affinity.scale(pod,k,k,origin=(0,0)); lay(pg,M['inkd'] if dark else M['ink'],y,'pod',0 if dark else .011,(sx*X,zc))
                    l=sheet(box(-.013,-.040,.013,.040).buffer(.010),M['led'],gold_,.006,'led'); l.parent=e; l.location=(sx*X,y-.014,zc)
                    st=poly([(sx*.92,sy*.16),(sx*(X+.035),y),(sx*(X-.045),y),(sx*.80,sy*.16)]).buffer(.012); q=sheet(st,M['inkd'] if dark else M['ink'],gold_,.03,'arm'); q.parent=e; q.rotation_euler=(math.radians(-90),0,0); q.location.z=zc; 
                for j,z in enumerate(Z):
                    r=flat(rotor(R),M['iv'] if not dark else mm['leaf'],gold_,.010,'rot',e,(sx*X,y,z+(.018 if j else -.018 if len(Z)>1 else 0)),12 if Y else 5,1 if Y else .55); r['dir']=1 if (i+j)%2 else -1; r.rotation_euler.z=math.radians(12+i*41+j*70); s.props.append(r)
                    w=flat(swirl(R),leaf,gold_,.006,'swl',e,(sx*X,y,z+(.030 if j else -.030 if len(Z)>1 else .17)),12 if Y else 9,1 if Y else .7); w['dir']=r['dir']; w.scale=(.001,)*3; s.swirls.append(w)
                i+=1
    def spin(s,f0,f1,rate=53):
        """in the air: blades blur, the cut arcs travel slowly enough to be read"""
        for L_,k in((s.props,1),(s.swirls,.42)):
            for i,o in enumerate(L_):
                o.scale=(1,)*3
                for f in(f0-2,f1+2): o.rotation_euler.z=math.radians(i*41+f*rate*k*o['dir']); o.keyframe_insert('rotation_euler',index=2,frame=f)
                linear(o)
