"""The hero: a furry goat with a body. Smooth-blended volumes -> marching cubes -> skinned to a small skeleton -> real hair.
Goat space: faces -Y, z up, hooves on z=0, about 1 m long. Poses are described by where things ARE (hip, hooves, gaze); the joints are solved."""
from skimage import measure
from mathutils import Matrix,Quaternion
def rx(d): return Matrix.Rotation(math.radians(d),3,'X')
def ry(d): return Matrix.Rotation(math.radians(d),3,'Y')
def rz(d): return Matrix.Rotation(math.radians(d),3,'Z')
def v3(*a): return V(a)
GB={}   # name: (parent, head, tail)
def _b(n,p,h,t): GB[n]=(p,V(h),V(t))
_b('hips',None,(0,.30,.60),(0,.05,.60)); _b('chest','hips',(0,.05,.60),(0,-.22,.62)); _b('neck','chest',(0,-.25,.68),(0,-.36,.87)); _b('head','neck',(0,-.36,.87),(0,-.62,.84)); _b('tail','hips',(0,.45,.67),(0,.56,.77))
for s,q in(('L',1),('R',-1)):
    _b('lo'+s,'head',(q*.073,-.500,.938),(q*.073,-.600,.938)); _b('ear'+s,'head',(q*.095,-.39,.955),(q*.30,-.365,.905)); _b('eye'+s,'head',(q*.073,-.500,.938),(q*.080,-.600,.945)); _b('lid'+s,'head',(q*.073,-.500,.938),(q*.073,-.600,.938))
    _b('fu'+s,'chest',(q*.115,-.21,.52),(q*.115,-.205,.28)); _b('fl'+s,'fu'+s,(q*.115,-.205,.28),(q*.115,-.22,.075)); _b('ff'+s,'fl'+s,(q*.115,-.22,.075),(q*.115,-.23,0))
    _b('hu'+s,'hips',(q*.115,.29,.52),(q*.120,.37,.28)); _b('hl'+s,'hu'+s,(q*.120,.37,.28),(q*.115,.325,.075)); _b('hf'+s,'hl'+s,(q*.115,.325,.075),(q*.115,.315,0))
_b('mouth','head',(0,-.530,.822),(0,-.630,.822))
for i in range(5): _b(f'sc{i}','neck' if i==0 else f'sc{i-1}',(-.10,-.20+.085*i,.80-.012*i),(-.10,-.20+.085*(i+1),.80-.012*(i+1)))
def cone(p,a,b,r1,r2):
    a,b=A(a,'f8'),A(b,'f8'); d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(r1+(r2-r1)*t)
def ell(p,c,r,R=None):
    q=p-A(c,'f8'); q=q@R if R is not None else q; r=A(r,'f8'); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/r**2,axis=-1)+1e-9; return k0*(k0-1)/k1
def prims():
    L=[('hips',lambda p:cone(p,(0,.30,.605),(0,.06,.60),.180,.190)),('chest',lambda p:cone(p,(0,.06,.60),(0,-.20,.625),.190,.178)),('chest',lambda p:ell(p,(0,-.29,.62),(.135,.12,.16))),('neck',lambda p:cone(p,(0,-.24,.68),(0,-.35,.87),.135,.098)),
       ('head',lambda p:ell(p,(0,-.415,.925),(.118,.118,.112))),('head',lambda p:cone(p,(0,-.46,.895),(0,-.625,.838),.086,.060)),('head',lambda p:ell(p,(0,-.625,.822),(.062,.062,.046))),('head',lambda p:ell(p,(0,-.40,1.0),(.075,.075,.055))),('tail',lambda p:cone(p,(0,.45,.67),(0,.555,.765),.045,.024))]
    for s,q in(('L',1),('R',-1)):
        R=np.array((ry(q*14)@rx(-28)).to_3x3()); L+=[('ear'+s,lambda p,q=q,R=R:ell(p,(q*.200,-.378,.930),(.118,.016,.046),R)),('head',lambda p,q=q:ell(p,(q*.062,-.47,.875),(.052,.060,.052))),
            ('fu'+s,lambda p,q=q:cone(p,(q*.112,-.21,.53),(q*.115,-.205,.28),.092,.050)),('fl'+s,lambda p,q=q:cone(p,(q*.115,-.205,.28),(q*.115,-.22,.075),.049,.037)),('hu'+s,lambda p,q=q:cone(p,(q*.108,.27,.54),(q*.120,.37,.28),.128,.052)),('hl'+s,lambda p,q=q:cone(p,(q*.120,.37,.28),(q*.115,.325,.075),.048,.037))]
    return L
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def field(p,P,each=False):
    D=[f(p) for _,f in P]; d=D[0]
    for (n,_),e in zip(P[1:],D[1:]): d=smin(d,e,.022 if n[:3]=='ear' else .075 if n in('hips','chest','neck','head') else .055)
    return (d,D) if each else d
def skin_mesh(name,V_,F,W,mt,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V_],[],[tuple(int(i) for i in f) for f in F]); me.materials.append(mt); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); o=link(bpy.data.objects.new(name,me))
    for b,w in W.items():
        g=o.vertex_groups.new(name=b)
        if np.isscalar(w): g.add(range(len(V_)),float(w),'REPLACE')
        else:
            for i in np.nonzero(w>.004)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    return o
def tube(C,r,n=20,cap=True):
    """sweep with parallel frames; r = array"""
    C=A(C,'f8'); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); u=np.cross(T[0],[0,0,1.]); u=u if np.linalg.norm(u)>.1 else np.cross(T[0],[1.,0,0]); u/=np.linalg.norm(u); V_=[];F=[]
    for i,(c,t) in enumerate(zip(C,T)):
        u=u-t*(u@t); u/=np.linalg.norm(u); w=np.cross(t,u)
        for k in range(n): a=2*math.pi*k/n; V_.append(c+r[i]*(math.cos(a)*u+math.sin(a)*w))
    for i in range(len(C)-1):
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    if cap: F+=[tuple(range(n))[::-1],tuple((len(C)-1)*n+k for k in range(n))]
    return V_,F
def cr3(P,n=36):
    from scipy.interpolate import CubicSpline; P=A(P,'f8'); t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(t,P)(np.linspace(0,t[-1],n))
def ball(c,r,nu=28,nv=18,v0=0,v1=180,axis='y'):
    """lat-long ball, pole towards -Y"""
    V_=[];F=[]; r=(r,)*3 if np.isscalar(r) else r
    for j in range(nv+1):
        t=math.radians(v0+(v1-v0)*j/nv)
        for i in range(nu): a=2*math.pi*i/nu; V_.append((c[0]+r[0]*math.sin(t)*math.cos(a),c[1]-r[1]*math.cos(t),c[2]+r[2]*math.sin(t)*math.sin(a)))
    for j in range(nv):
        for i in range(nu): F.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    return V_,F
COATS={'white':dict(a=(.98,.91,.79),b=(.62,.36,.17),face=(.99,.93,.84),scarf=(.62,.010,.012)),'gold':dict(a=(.74,.40,.15),b=(.34,.15,.055),face=(.90,.68,.42),scarf=(.62,.010,.012)),'brown':dict(a=(.30,.145,.075),b=(.80,.62,.42),face=(.42,.22,.12),scarf=(.80,.16,.010))}
_CACHE={}
def body_arrays():
    if 'b' in _CACHE: return _CACHE['b']
    P=prims(); h=.0085; lo=A([-.34,-.74,.03]); hi=A([.34,.63,1.10]); n=np.ceil((hi-lo)/h).astype(int); g=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1); d=np.empty(n,'f4')
    for i in range(0,n[0],12): d[i:i+12]=field(g[i:i+12],P)
    v,f,_,_=measure.marching_cubes(d,0,spacing=(h,)*3); v=v+lo; a_,b_,c_=v[f[:,0]],v[f[:,1]],v[f[:,2]]; e_=5e-3; n_=np.cross(b_-a_,c_-a_); n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-12; m_=(a_+b_+c_)/3; f=f if np.median(field(m_[::40]+n_[::40]*e_,P))>0 else f[:,::-1]      # outward
    _,D=field(v,P,True); W={}
    for (b,_),e in zip(P,D): W[b]=np.maximum(W.get(b,0),np.exp(-np.maximum(e,-.02)/.020))
    s=sum(W.values()); W={b:w/s for b,w in W.items()}; _CACHE['b']=(v,f,W); return _CACHE['b']
def furmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; at=N.new('ShaderNodeAttribute'); at.attribute_name='col'; hi=N.new('ShaderNodeHairInfo'); mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.90; mr.inputs['To Max'].default_value=1.12; L.new(hi.outputs['Random'],mr.inputs[0])
    r2=N.new('ShaderNodeMapRange'); r2.inputs['To Min'].default_value=.86; r2.inputs['To Max'].default_value=1.10; L.new(hi.outputs['Intercept'],r2.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(mr.outputs[0],mu.inputs[0]); L.new(r2.outputs[0],mu.inputs[1]); hv=N.new('ShaderNodeHueSaturation'); L.new(mu.outputs[0],hv.inputs['Value']); L.new(at.outputs['Color'],hv.inputs['Color']); L.new(hv.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.55; b.inputs['Specular IOR Level'].default_value=.30; b.inputs['Sheen Weight'].default_value=.25; return m
def eyemat():
    if 'g_eye' in bpy.data.materials: return bpy.data.materials['g_eye']
    m=mat('g_eye',(0,0,0),0,.06); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; at=N.new('ShaderNodeAttribute'); at.attribute_name='col'; L.new(at.outputs['Color'],b.inputs['Base Color']); b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; return m
def setcol(o,C):
    """corner byte colours: the only kind that hair strands inherit from their skin"""
    me=o.data; a=me.color_attributes.new('col','BYTE_COLOR','CORNER'); ix=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',ix); a.data.foreach_set('color',np.concatenate([C[ix],np.ones((len(ix),1))],1).astype('f4').ravel()); me.color_attributes.active_color=a; me.color_attributes.render_color_index=0
class Goat3D:
    def __init__(s,coat='white',hair=1.0,scale=1.0):
        c=COATS[coat]; s.coat=coat; ar=bpy.data.armatures.new('goat'); s.o=link(bpy.data.objects.new('goat',ar)); s.o.scale=(scale,)*3; s.o.rotation_mode='XYZ'; bpy.context.view_layer.objects.active=s.o; bpy.ops.object.mode_set(mode='EDIT')
        for n,(p,h,t) in GB.items(): e=ar.edit_bones.new(n); e.head=h; e.tail=t; e.roll=0; e.parent=ar.edit_bones[p] if p else None
        bpy.ops.object.mode_set(mode='OBJECT'); s.o.hide_render=False; s.rest={n:ar.bones[n].matrix_local.copy() for n in GB}; s.parts=[]
        for pb in s.o.pose.bones: pb.rotation_mode='QUATERNION'
        for n in GB:
            if GB[n][0]=='hips': ar.bones[n].inherit_scale='NONE'      # the trunk can squash (P['sq']) without touching chest, legs or tail
        for n,k in(('head',1.24),('eyeL',1.10),('eyeR',1.10),('lidL',1.10),('lidR',1.10),('loL',1.10),('loR',1.10),('earL',1.05),('earR',1.05)): s.o.pose.bones[n].scale=(k,)*3      # big head, big eyes
        def add(V_,F,W,m,smooth=True): o=skin_mesh('g_part',V_,F,W,m,smooth); o.parent=s.o; md=o.modifiers.new('a','ARMATURE'); md.object=s.o; s.parts.append(o); return o
        v,f,W=body_arrays(); fm=furmat('g_fur_'+coat); sk=mat('g_skin_'+coat,c['a'],0,.8); N_=sk.node_tree; at=N_.nodes.new('ShaderNodeAttribute'); at.attribute_name='col'; N_.links.new(at.outputs['Color'],N_.nodes['Principled BSDF'].inputs['Base Color']); s.body=add(v,f,W,sk); s.body.data.materials.append(fm)
        x,y,z=v.T; cl=lambda a,b,t:np.clip((t-a)/(b-a),0,1); ear=sum(W.get('ear'+q,0) for q in'LR'); hd=W['head']; low=cl(.40,.16,z); face=cl(-.46,-.56,y)*cl(.70,.78,z)
        mix=lambda A_,B_,t:A_*(1-t[:,None])+B_*t[:,None]; C=np.tile(A(c['a']),(len(v),1)); C=mix(C,A(c['b']),np.clip(low+.85*ear*cl(.13,.26,np.abs(x)),0,1)); C=mix(C,A(c['face']),np.clip(hd*cl(-.40,-.50,y),0,1)); inner=ear*cl(0,-.004,(y+.378)+.14*(np.abs(x)-.2))*cl(.036,.022,np.abs(z-.930+.25*(np.abs(x)-.2))); C=mix(C,A([.86,.40,.32]),.85*inner); C=mix(C,A([.86,.45,.36]),.55*np.exp(-(((np.abs(x)-.095)/.028)**2+((y+.515)/.035)**2+((z-.868)/.026)**2))); C=mix(C,A([.80,.46,.38]),.75*cl(-.655,-.685,y)*hd); setcol(s.body,C)
        # fur length by region (metres / Lmax)
        Lm=.085; ln=np.full(len(v),.050); ln=ln*(1-hd)+hd*.020; ln=np.where(hd>.5,np.where(y<-.52,.0085,.020),ln); ln=ln+(1-hd)*.030*np.exp(-(((y+.36)/.09)**2+((z-.62)/.16)**2)); top=np.minimum(1,1.6*np.exp(-((x/.060)**2+((y+.44)/.055)**2+((z-1.03)/.05)**2))); ln=np.maximum(ln,.085*top); ln=np.where(z<.42,.016+.034*cl(.16,.42,z),ln); ln=ln*(1-ear)+ear*(.014); tl=W['tail']; ln=np.maximum(ln,.085*tl)
        ax_=A([0,-.50,.866]); dv=v-A([0,-.292,.765]); h_=dv@ax_; rad=np.linalg.norm(dv-h_[:,None]*ax_,axis=1); ln*=1-.80*np.exp(-(h_/.060)**4)*(rad<.24)
        for q in(1,-1): ln*=1-.95*np.exp(-(((x-q*.074)/.034)**2+((y+.505)/.040)**2+((z-.938)/.034)**2)**2)
        ln*=1-.9*np.exp(-((x/.036)**2+((y+.69)/.03)**2+((z-.845)/.026)**2)); ln*=1-.95*np.exp(-((x/.050)**2+((y+.675)/.045)**2+((z-.782)/.026)**2)**2); vg=s.body.vertex_groups.new(name='len'); [vg.add([i],float(min(1,q/Lm)),'REPLACE') for i,q in enumerate(ln)]
        ch=np.exp(-((x/.034)**2+((y+.60)/.030)**2+((z-.775)/.022)**2)); vb=s.body.vertex_groups.new(name='beard'); [vb.add([int(i)],float(min(1,1.3*ch[i])),'REPLACE') for i in np.nonzero(ch>.12)[0]]
        def hairs(name,vgl,vgd,n,kids,L_,root,tip,fwd,align,rough,clump,seed):
            md=s.body.modifiers.new(name,'PARTICLE_SYSTEM'); p=s.body.particle_systems[-1]; p.seed=seed; q=p.settings; q.type='HAIR'; q.count=n; q.use_advanced_hair=True; q.hair_step=4; q.render_step=4; q.display_step=3; q.emit_from='FACE'; q.use_modifier_stack=False; q.use_even_distribution=True; q.distribution='RAND'
            k_=L_/4/math.sqrt(fwd**2+sum(t*t for t in align)); q.normal_factor=fwd*k_; q.object_align_factor=[t*k_ for t in align]; q.factor_random=.004; q.child_type='INTERPOLATED'; q.child_percent=2; q.rendered_child_count=kids; q.child_length=1; q.roughness_1=rough; q.roughness_1_size=.12; q.roughness_2=rough*1.4; q.roughness_2_size=.4; q.roughness_endpoint=rough*2; q.clump_factor=clump; q.clump_shape=.1; q.root_radius=root; q.tip_radius=tip; q.radius_scale=.01; q.material=2; q.use_close_tip=True; q.shape=.1
            if vgl: p.vertex_group_length=vgl
            if vgd: p.vertex_group_density=vgd
        # Blender derives length from launch speed: strand length = 4 x |velocity|, then the 'len' group scales it
        hairs('fur','len',None,int(9000*hair),int(26*max(.5,hair)),Lm,.080,.014,1.0,(0,.62,-.55),.0040,.12,3); hairs('beard','beard','beard',160,34,.125,.085,.012,.40,(0,.10,-1.0),.006,.50,5)
        # hard parts
        horn=mat('g_horn',(.66,.36,.10),.35,.38); hoof=mat('g_hoof',(.055,.030,.020),0,.35); dark=mat('g_dark',(.030,.014,.012),0,.45); nose=mat('g_nose',(.42,.155,.125),0,.32); lidm=mat('g_lid_'+coat,tuple(q*.86 for q in c['face']),0,.6)
        for S_,q in(('L',1),('R',-1)):
            u=np.linspace(0,1,90); a=np.radians(62+345*u); r=.112*(1-u)+.056*u; X=q*(.055+.105*u**.55+.050*u**2); C_=np.stack([X,-.352-r*np.cos(a)*1.02,.950+r*np.sin(a)],1); rr=(.041*(1-u)**.75+.006)*(1+.10*np.abs(np.sin(u*math.pi*15))**.7); add(*tube(C_,rr,20),{'head':1},horn)
            for b,cx,cy in(('ff',.115,-.224),('hf',.115,.321)): 
                H=[]; zz=[.088,.078,.05,.02,.004,0]; rr=[.030,.041,.045,.050,.052,.046]; V_,F=tube([(q*cx,cy-.05*(.09-z_)*1.0,z_) for z_ in zz],rr,22); add(V_,F,{b+S_:1},hoof)
            ec=GB['eye'+S_][1]; gz=(GB['eye'+S_][2]-ec).normalized(); V_,F=ball(ec,.0405,96,72); e=add(V_,F,{'eye'+S_:1},eyemat()); w=(A(V_)-A(ec)); w/=np.linalg.norm(w,axis=1,keepdims=True); g_=A([q*.30,-1,.03]); g_/=np.linalg.norm(g_); an=np.degrees(np.arccos(np.clip(w@g_,-1,1))); CE=np.where((an<27)[:,None],A([.004,.003,.003]),np.where((an<47)[:,None],A([.20,.070,.014])*(.55+.9*np.clip((an-27)/20,0,1))[:,None],np.where((an<51)[:,None],A([.035,.012,.006]),A([.86,.80,.74])))); setcol(e,CE)
            # lids: upper shell; closed = half turn down over the eye
            V_,F=ball((0,0,0),.0432,30,9,0,90); V_=[(ec[0]+x_,ec[1]-z_*1.0,ec[2]-y_) for x_,y_,z_ in V_]; add(V_,F,{'lid'+S_:1},lidm)
            t=np.radians(np.linspace(2,178,40)); ln_=np.stack([ec[0]+.0438*np.cos(t),ec[1]-.0438*np.sin(t),np.full(40,ec[2]+.001)],1); add(*tube(ln_,.0032*np.sin(np.linspace(.15,math.pi-.15,40))**.4,8),{'lid'+S_:1},dark)
            V_,F=ball((0,0,0),.0428,30,9,0,90); V_=[(ec[0]+x_,ec[1]-z_,ec[2]+y_) for x_,y_,z_ in V_]; add(V_,[f[::-1] for f in F],{'lo'+S_:1},lidm); add(*tube(ln_,.0040*np.sin(np.linspace(.15,math.pi-.15,40))**.4,8),{'lo'+S_:1},dark)
            add(*ball((q*.0165,-.6995,.846),(.0075,.006,.0055),12,8),{'head':1},dark)
        add(*ball((0,-.684,.846),(.036,.0175,.022),28,14),{'head':1},nose); P=prims()
        def onto(p,off=.0035):
            p=A(p,'f8')
            for _ in range(8): d=field(p[None],P)[0]; e=1e-3; g=A([field((p+e*np.eye(3)[k])[None],P)[0]-d for k in range(3)])/e; p=p-(d-off)*g/(g@g+1e-9)
            return p
        mp=[onto(p) for p in cr3([(-.052,-.628,.815),(-.040,-.660,.800),(-.018,-.688,.799),(0,-.692,.811),(.018,-.688,.799),(.040,-.660,.800),(.052,-.628,.815)],36)]; add(*tube(mp,np.full(len(mp),.0026),8),{'head':1},dark); ph=[onto(p) for p in [(0,-.69,.828),(0,-.69,.820),(0,-.69,.812)]]; add(*tube(ph,[.003]*3,8),{'head':1},dark)
        # the laugh: a lower jaw that waits inside the muzzle and swings open on the bone 'mouth', with a dark inside and a tongue
        jc=A([0,-.612,.806]); jr=A([.050,.074,.034]); nu=36; nv=10; V_=[];F=[]
        for j in range(nv+1):
            t=math.pi/2*j/nv
            for i in range(nu): a=2*math.pi*i/nu; V_.append((jc[0]+jr[0]*math.cos(t)*math.cos(a),jc[1]+jr[1]*math.cos(t)*math.sin(a),jc[2]-jr[2]*math.sin(t)))
        for j in range(nv):
            for i in range(nu): F.append((j*nu+i,(j+1)*nu+i,(j+1)*nu+(i+1)%nu,j*nu+(i+1)%nu))
        jm=mat('g_jaw_'+coat,tuple(p*.55+q*.45 for p,q in zip(c['face'],(.84,.50,.42))),0,.75); jm.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.3; add(V_,F,{'mouth':1},jm)
        V_=[tuple(jc+A([0,0,-.012]))]; F=[]; K=[(1.0,.0),(.90,.001),(.80,-.006),(.5,-.012)]
        for k,dz in K: V_+=[(jc[0]+jr[0]*k*math.cos(2*math.pi*i/nu),jc[1]+jr[1]*k*math.sin(2*math.pi*i/nu),jc[2]+dz) for i in range(nu)]
        for j in range(3): F+=[(1+j*nu+i,1+j*nu+(i+1)%nu,1+(j+1)*nu+(i+1)%nu,1+(j+1)*nu+i) for i in range(nu)]
        F+=[(1+3*nu+i,1+3*nu+(i+1)%nu,0) for i in range(nu)]; add(V_,F,{'mouth':1},mat('g_mouth',(.20,.012,.014),0,.5)); add(*ball((0,-.618,.797),(.030,.054,.0125),24,14),{'mouth':1},mat('g_tongue',(.90,.26,.24),0,.42))
        s.scarf(c,add); s.f=None
    def scarf(s,c,add):
        m=bpy.data.materials.get('g_scarf_'+s.coat)
        if not m:
            m=mat('g_scarf_'+s.coat,c['scarf'],0,.85); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.6; tc=N.new('ShaderNodeTexCoord'); w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=52; w.inputs['Distortion'].default_value=2.5; w.inputs['Detail'].default_value=1; L.new(tc.outputs['Object'],w.inputs['Vector']); bp_=N.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value=.30; bp_.inputs['Distance'].default_value=.01; L.new(w.outputs[0],bp_.inputs['Height']); L.new(bp_.outputs[0],b.inputs['Normal'])
        n=72; k=26; V_=[];F=[]; c0=A([0,-.292,.765]); ax=A([0,-.50,.866]); ax/=np.linalg.norm(ax); u=A([1.,0,0]); w=np.cross(ax,u)
        for i in range(n):
            a=2*math.pi*i/n; d=math.cos(a)*u+math.sin(a)*w; R=.163+.006*math.sin(3*a); r=.060+.005*math.sin(5*a+1)
            for j in range(k): b=2*math.pi*j/k; V_.append(c0+d*(R+r*.72*math.cos(b))+ax*(r*1.05*math.sin(b)+.012*math.sin(2*a)))
        for i in range(n):
            for j in range(k): F.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
        add(V_,F,{'neck':.45,'chest':.55},m)
        # the loose end: a ribbon on five joints
        L_=26; V_=[];F=[]; W={f'sc{i}':[] for i in range(5)}; W['neck']=[]
        for i in range(L_+1):
            t=i/L_; y=-.215+.440*t; z=.803-.060*t; hw=.050+.014*t
            for j,(dx,dz) in enumerate([(-1,.5),(-.33,.5),(.33,.5),(1,.5),(1,-.5),(.33,-.5),(-.33,-.5),(-1,-.5)]): V_.append((-.115+dz*.018+.010*math.sin(dx*3),y,z+dx*hw))
            q=(y+.20)/.085
            for b in W: W[b]+=[0]*8
            for b in range(5): W[f'sc{b}'][-8:]=[max(0,1-abs(q-.5-b)) if 0<q-.5<4 else float((b==0 and q<=.5) or (b==4 and q-.5>=4))]*8
        for i in range(L_):
            for j in range(8): F.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j))
        F+=[tuple(range(8))[::-1],tuple(L_*8+j for j in range(8))]; W={b:A(w) for b,w in W.items() if b!='neck'}; o=add(V_,F,W,m); sd=o.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=1
        g=bpy.data.materials.get('gold') or mat('gold',(1.0,.62,.24),1.0,.26); add(*ball((0,-.452,.690),.036,28,18),{'neck':.5,'chest':.5},g); add(*tube([(-.030,-.468,.683),(0,-.489,.682),(.030,-.468,.683)],[.004,.004,.004],8),{'neck':.5,'chest':.5},mat('g_slot',(.02,.008,.004),0,.5))
    # ------------------------------------------------------------------ posing
    def solve(s,P):
        """P: hip (x,y,z) | pit bend nk (deg, nose up +) | roll | head=(pitch,yaw,roll) in goat space | fL fR hL hR hoof points (sole) | ff hf hoof tilt | fk hk knee hints | ear=(droop,swing) | lid 0..1 | gaze=(yaw,pitch) | tail=(up,side) | sc = list of 5 (yaw,pitch) | sq = trunk length 0..1"""
        R={};H={}; h=V(P.get('hip',(0,.30,.60))); base=rz(P.get('yaw',0))@ry(P.get('roll',0)); R['hips']=base@rx(-P.get('pit',0)); sq=P.get('sq',1); H['hips']=h+R['hips']@V((0,-.25*(1-sq),0))      # sq<1: belly folded along the spine, chest stays where it was
        R['chest']=base@rx(-P.get('pit',0)-P.get('bend',0)); j=lambda n,p:H[p]+R[p]@((lambda d:V((d.x,d.y*(sq if p=='hips' else 1),d.z)))(GB[n][1]-GB[p][1])); H['chest']=j('chest','hips'); nk=rx(-P.get('pit',0)-P.get('bend',0)-P.get('nk',0)); R['neck']=base@rz(P.get('head',(0,0,0))[1]*.35)@nk; H['neck']=j('neck','chest')
        hp,hy,hr=P.get('head',(0,0,0)); R['head']=rz(hy)@rx(-hp)@ry(hr); H['head']=j('head','neck'); tu,ts=P.get('tail',(0,0)); R['tail']=R['hips']@rz(ts)@rx(tu); H['tail']=j('tail','hips')
        R['mouth']=R['head']@rx(32*P.get('laugh',0)); H['mouth']=j('mouth','head')
        for S_,q in(('L',1),('R',-1)):
            e=P.get('ear'+S_,P.get('ear',(0,0))); R['ear'+S_]=R['head']@ry(q*e[0])@rz(q*e[1]); H['ear'+S_]=j('ear'+S_,'head'); gy,gp=P.get('gaze',(0,0)); R['eye'+S_]=R['head']@rz(gy)@rx(-gp); H['eye'+S_]=j('eye'+S_,'head'); jy=P.get('joy',0); jy=jy if np.isscalar(jy) else jy[0 if S_=='L' else 1]; R['lid'+S_]=R['head']@rx(lerp(lerp(-64,24,P.get('lid',0)),-27,jy)); H['lid'+S_]=H['eye'+S_]; R['lo'+S_]=R['head']@rx(lerp(72,-27,jy)); H['lo'+S_]=H['eye'+S_]
            for K,par,dflt in(('f','chest',V((0,-1,0))),('h','hips',V((0,1,0)))):
                U_,L_,T_=K+'u'+S_,K+'l'+S_,K+'f'+S_; H[U_]=j(U_,par); a=(GB[U_][2]-GB[U_][1]).length; b=(GB[L_][2]-GB[L_][1]).length; tilt=P.get(K+'f',0); tilt=tilt if np.isscalar(tilt) else tilt[0 if S_=='L' else 1]; RT=base@rx(-tilt); rest=GB[T_]; off=RT@(rest[1]-V((rest[1].x,rest[1].y-.005,0))); tgt=V(P.get(K+S_,(q*.115,-.225 if K=='f' else .32,0))); T=tgt+off
                d=T-H[U_]; D=min(d.length,(a+b)*.998); D=max(D,abs(a-b)+.02); u=d.normalized(); T=H[U_]+u*D; x=(a*a-b*b+D*D)/(2*D); hint=V(P.get(K+'k',dflt)); hint=V((q*hint.x,hint.y,hint.z)); hp_=hint-u*hint.dot(u); hp_.normalize(); Kn=H[U_]+u*x+hp_*math.sqrt(max(0,a*a-x*x))
                def swing(n,to,ref): r0=(GB[n][2]-GB[n][1]); r1=ref@r0; return (r1.rotation_difference(to)).to_matrix()@ref
                R[U_]=swing(U_,Kn-H[U_],R[par]); H[L_]=Kn; R[L_]=swing(L_,T-Kn,R[U_]); H[T_]=T; R[T_]=RT if not P.get(K+'free') else R[L_]@rx(-tilt)
        for i in range(5):
            y_,p_=P['sc'][i] if 'sc' in P else (0,-14 if i==0 else -8); n=f'sc{i}'; par='neck' if i==0 else f'sc{i-1}'; R[n]=R[par]@rz(y_)@rx(p_); H[n]=j(n,par)
            # the loose end rests on the coat: joints are pushed out of the trunk (a bent capsule) and the ribbon turns flat against it
            rest=GB[n][2]-GB[n][1]; d=R[n]@rest; e=H[n]+d; Q=[H['hips']+R['hips']@V((0,.14,-.005)),H['chest'],H['chest']+R['chest']@V((0,-.24,-.005))]; best=None
            for q0,q1 in zip(Q,Q[1:]): t=clamp((e-q0).dot(q1-q0)/(q1-q0).length_squared); c=q0+(q1-q0)*t; best=c if best is None or (e-c).length<(e-best).length else best
            v=e-best
            if v.z<.10 and v.length<.26: v.z=max(v.z,.10)
            m=.262
            if v.length<m: to=best+v.normalized()*m-H[n]; R[n]=d.rotation_difference(to).to_matrix()@R[n]; d=R[n]@rest; v=H[n]+d-best
            w_=1-smooth(clamp((v.length-.27)/.14)); ax=d.normalized(); o_=-(R[n]@V((1,0,0))); o_=(o_-ax*o_.dot(ax)).normalized(); r_=(v-ax*v.dot(ax)); 
            if w_>0 and r_.length>1e-4: r_.normalize(); an=math.atan2(o_.cross(r_).dot(ax),o_.dot(r_)); R[n]=Matrix.Rotation(an*w_*.9,3,ax)@R[n]
        return R,H
    def key(s,f,P):
        R,H=s.solve(P); M={}
        for n,(p,h,t) in GB.items():
            m=(Matrix.Translation(H[n])@R[n].to_4x4()@Matrix.Translation(-GB[n][1]))@s.rest[n]; M[n]=m; b=(M[p]@s.rest[p].inverted()@s.rest[n]).inverted()@m if p else s.rest[n].inverted()@m; pb=s.o.pose.bones[n]; l,q,_=b.decompose(); 
            if s.f and s.f[n].dot(q)<0: q=-q
            pb.rotation_quaternion=q; pb.location=l if n=='hips' else (0,0,0); M['_'+n]=q
            pb.keyframe_insert('rotation_quaternion',frame=f)
            if n=='mouth': k=lerp(.62,1,min(1,P.get('laugh',0)*3)); pb.scale=(k,k,k); pb.keyframe_insert('scale',frame=f)
            if n=='hips': pb.keyframe_insert('location',frame=f); pb.scale=(1,P.get('sq',1),1); pb.keyframe_insert('scale',frame=f)
        s.f={n:M['_'+n] for n in GB}
        if 'at' in P: s.o.location=P['at']; s.o.keyframe_insert('location',frame=f)
        if 'face' in P: s.o.rotation_euler=(0,0,math.radians(P['face'])); s.o.keyframe_insert('rotation_euler',frame=f)
    def act(s,N,fn):
        for f in range(0,N+2): s.key(f,fn(f))
        linear(s.o)
def wave(f,amp=1.0,rate=.55,lift=0):
    """scarf in the wind: a travelling sine that grows towards the tip"""
    return [(amp*(5+4*i)*math.sin(f*rate-i*.95),(-14 if i==0 else -8)+lift*(16 if i==0 else 5)+amp*(2+1.5*i)*math.sin(f*rate*1.3-i*.8+1)) for i in range(5)]
def blink(f,*at): return max([0]+[1-abs(f-a)/2.2 for a in at])

# ------------------------------------------------------------------ resting poses
def SEATED(**k):
    """in the cockpit of Dream ST (craft space, goat scale SG): belly folded, rump on the seat pan, back against the seat, front hooves on the sticks, hind legs over the front edge of the seat into the nose"""
    P=dict(hip=(0,-.040,.315),pit=120,bend=-14,nk=-80,head=(-2,0,0),fL=(.270,-.205,.655),fR=(-.270,-.205,.655),ff=(-12,-12),fk=(1.0,.15,-.7),hL=(.150,-.500,.445),hR=(-.150,-.500,.445),hf=(78,78),hk=(.30,-.2,1),sq=.35,tail=(-70,0),sc=wave(0,.3,lift=2.2)); P.update(k); return P
SG=1.0

# ------------------------------------------------------------------ moving on all fours
GS=1.35                                                             # goat of the climb; the parked aircraft gets the same factor
def Fh(q,y=0,z=0,x=0): return (q*(.115+x),-.225+y,z)
def Hh(q,y=0,z=0,x=0): return (q*(.115+x),.320+y,z)
def mx(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def idle(f,**k):
    """standing and breathing"""
    b=math.sin(f*.16); P=dict(hip=(0,.30,.600+.004*b),pit=.6*b,head=(2+1.2*math.sin(f*.11),0,0),ear=(4+3*math.sin(f*.13),0),tail=(8*math.sin(f*.35),14*math.sin(f*.5)),sc=wave(f,.4,.24,-1.1)); P.update(k); return P
def hop3(u,a,b,scale,lift=1.0,f=0):
    """one leap from a to b (world x,z), facing +X. returns the pose; hooves stay on the rock until they push off and find the next one"""
    if u<.16: k,h,pit,dz=0,0,-3*smooth(u/.16),-.115*smooth(u/.16)
    elif u<.30: t=smooth((u-.16)/.14); k,h,pit,dz=.10*t,.16*t,lerp(-3,24,t),lerp(-.115,.03,t)
    elif u<.80: v=(u-.30)/.50; k=.10+.90*v; h=.16*(1-v)+4*v*(1-v)*.92; pit=lerp(24,-20,smooth(v)); dz=.02
    else: t=(u-.80)/.20; k,h=1,0; pit=lerp(-20,0,smooth(min(1,t*1.8))); dz=-.13*math.sin(math.pi*min(1,t*1.1)**.6) if t<.9 else 0
    x=lerp(a[0],b[0],k); z=lerp(a[1],b[1],smooth(k) if k<1 else 1)+h*lift; da=(0,(x-a[0])/scale,-(z-a[1])/scale); db=(0,-(b[0]-x)/scale,(b[1]-z)/scale); P=dict(at=(x,0,z),face=90,hip=(0,.30,.600+dz),pit=pit); v=clamp((u-.30)/.50)
    air=smooth(clamp((v-.45)/.55))
    for S_,q,o in(('L',1,.0),('R',-1,.03)):
        pa=tuple(m+n for m,n in zip(Fh(q),da)); pb=tuple(m+n for m,n in zip(Fh(q),db)); fly=mx(Fh(q,-.20,.33),Fh(q,-.26,.02),air); t0=smooth((u-.17-o)/.08); t1=smooth((u-.70-o)/.10); P['f'+S_]=mx(mx(pa,fly,t0),pb,t1)
        pa=tuple(m+n for m,n in zip(Hh(q),da)); pb=tuple(m+n for m,n in zip(Hh(q),db)); fly=mx(Hh(q,.36,.17),Hh(q,-.04,.20),air); t0=smooth((u-.28-o)/.09); t1=smooth((u-.80-o)/.08); P['h'+S_]=mx(mx(pa,fly,t0),pb,t1)
    tuck=smooth((u-.18)/.08)*(1-smooth((u-.50)/.2)); P['ff']=-55*tuck; back_=smooth((u-.29)/.08)*(1-smooth((u-.62)/.2)); P['hf']=-50*back_; vz=(1-2*v) if .30<u<.80 else 0
    P['head']=(8*tuck+(-10 if u>.8 else 0)*math.sin(math.pi*clamp((u-.8)/.2))+4,0,0); P['ear']=(18*vz-6*(u>.8)*math.sin(math.pi*clamp((u-.8)/.2)),0); P['tail']=(20*tuck,10*math.sin(f*.9)); P['sc']=wave(f,1.0,.6,-.9*vz+.5*(.2<u<.85)); return P
def climb3(g,N,P,f0,step,start=0,hold=None,lift=1.0,blinks=()):
    n=len(P)
    def fn(f):
        q=(f-f0)/step; i=int(math.floor(q)); u=q-i
        if i<0: i,u=0,0
        if start+i>=n-1: x,z=P[-1]; d=idle(f,at=(x,0,z),face=90); d.update(hold(f) if hold else {}); return {**d,'lid':max(d.get('lid',0),blink(f,*blinks))}
        a,b=P[start+i],P[start+i+1]; d=hop3(u,a,b,g.o.scale[0],lift*(.75+.35*abs(b[1]-a[1])),f); d['lid']=blink(f,*blinks); return d
    g.act(N,fn); return fn
