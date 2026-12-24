"""Seated pilot (MakeHuman CC0 base) posed for the Dream ST cockpit: suit, gloves, boots, full-face helmet + visor."""
import sys; sys.path.insert(0,'/home/user/productvideo/cg2027/lib')
from kit import *
import bmesh
bpy.ops.wm.open_mainfile(filepath=f'{LIB}/human_raw.blend')
rig=bpy.data.objects['Human.rig']; hu=bpy.data.objects['Human']; sc=bpy.context.scene
for kb in hu.data.shape_keys.key_blocks:
    n=kb.name
    if '-$fe-' in n: kb.value=0
    elif '-$ma-' in n: kb.value={'$md-$as-$ma-$yn':.33,'$md-$ca-$ma-$yn':.33,'$md-$af-$ma-$yn':.33}.get(n,1.0)
K=1.06                                    # -> ~1.77 m
rig.scale=(K,)*3
HIP=Vector((0,.37,.345)); rig.location=HIP-Vector((0,.06*K,.87*K))
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='POSE'); pb=rig.pose.bones
def rot(b,ax,deg):
    """rotate a pose bone about an armature-space axis"""
    p=pb[b]; bpy.context.view_layer.update(); M=p.matrix.copy(); h=M.translation.copy(); R=Matrix.Rotation(math.radians(deg),4,ax)
    p.matrix=Matrix.Translation(h)@R@Matrix.Translation(-h)@M; bpy.context.view_layer.update()
rot('root','X',-27)                       # recline
for b,a in(('spine04',7),('spine02',8),('neck01',7),('head',5)): rot(b,'X',a)
def ik(bone,target,pole,n,ang):
    t=link(bpy.data.objects.new('t_'+bone,None)); t.location=target; p=link(bpy.data.objects.new('p_'+bone,None)); p.location=pole
    c=pb[bone].constraints.new('IK'); c.target=t; c.pole_target=p; c.pole_angle=math.radians(ang); c.chain_count=n; c.iterations=400
for s,x in(('L',1),('R',-1)):
    for b in('upperarm02','lowerarm02','upperleg02','lowerleg02'):
        q=pb[f'{b}.{s}']; q.lock_ik_x=q.lock_ik_y=q.lock_ik_z=True
    rot(f'upperleg01.{s}','X',-78); rot(f'lowerleg01.{s}','X',45)
    rot(f'upperarm01.{s}','Y',x*38); rot(f'upperarm01.{s}','X',-25); rot(f'lowerarm01.{s}','X',-50)
    ik(f'lowerleg02.{s}',(x*.115,-.49,.262),(x*.2,-.30,1.6),4,ang=(-90 if len(sys.argv)<2 else float(sys.argv[1])))
    ik(f'lowerarm02.{s}',(x*.315,-.075,.655),(x*.75,.55,.25),4,ang=(-90 if len(sys.argv)<3 else float(sys.argv[2])))
bpy.context.view_layer.update()
for s,x in(('L',1),('R',-1)):
    for f in range(2,6):
        for j,a in((1,38),(2,55),(3,35)):
            q=pb[f'finger{f}-{j}.{s}']; q.rotation_mode='XYZ'; q.rotation_euler.x=math.radians(a)
    q=pb[f'finger1-2.{s}']; q.rotation_mode='XYZ'; q.rotation_euler.x=math.radians(25)
bpy.context.view_layer.update()
for b in('upperleg01.L','lowerleg01.L','foot.L','upperarm01.L','lowerarm01.L','wrist.L','head','neck01'): print(b,[round(v,3) for v in (rig.matrix_world@pb[b].head)])
headM=rig.matrix_world@pb['head'].matrix; hc=rig.matrix_world@pb['head'].head; ht=rig.matrix_world@pb['head'].tail
bpy.ops.object.mode_set(mode='OBJECT')
# mask off -> evaluated mesh, split by groups
for m in list(hu.modifiers):
    if m.type=='MASK': hu.modifiers.remove(m)
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(hu.evaluated_get(dg)); me.transform(hu.matrix_world)
gi={g.name:g.index for g in hu.vertex_groups}
def member(names,thr=.5):
    idx={gi[n] for n in names if n in gi}; src=hu.data.vertices
    return {v.index for v in src if any(g.group in idx and g.weight>=thr for g in v.groups)}
def total(names,thr):
    """summed weight: palm vertices are shared by several metacarpals, none of which reaches .5 alone"""
    idx={gi[n] for n in names if n in gi}; return {v.index for v in hu.data.vertices if sum(g.weight for g in v.groups if g.group in idx)>=thr}
def grow(vs,n):
    adj={}
    for e in me.edges: a,b=e.vertices; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    for _ in range(n): vs=vs|{q for v in vs for q in adj.get(v,()) if q in body}
    return vs
body=member(['body']); 
hd=member([n for n in gi if n.split('.')[0] in('head','jaw','neck02','neck03','oris01') or n.startswith(('levator','oculi','orbic','oris','risor','special','tempor','tongue'))],.5)
hands=total([n for n in gi if n.startswith(('finger1-','finger2-','finger3-','finger4-','finger5-','metacarpal','wrist'))],.5)&body
feet=total([n for n in gi if n.startswith(('foot','toe'))],.4)&body
def sub(name,keep,mt,infl,subd=1,noise=None):
    b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[v for v in b.verts if v.index not in keep],context='VERTS'); m=bpy.data.meshes.new(name); b.to_mesh(m); b.free()
    o=link(bpy.data.objects.new(name,m)); m.materials.clear(); m.materials.append(mt)
    for p in m.polygons: p.use_smooth=True; p.material_index=0
    if infl: d=o.modifiers.new('d','DISPLACE'); d.strength=infl; d.mid_level=0
    s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=subd
    if noise:
        for nm,(sz,st) in enumerate(noise):
            t=bpy.data.textures.new(f'{name}{nm}','CLOUDS'); t.noise_scale=sz; t.noise_depth=2; d=o.modifiers.new(f'n{nm}','DISPLACE'); d.texture=t; d.strength=st; d.mid_level=.5; d.texture_coords='GLOBAL'
    return o
suit=mat('p_suit',(.022,.023,.026),0,.62); nt=suit.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.25
n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=13; n.inputs['Detail'].default_value=4; n.inputs['Distortion'].default_value=.35; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.014; nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
glove=mat('p_glove',(.012,.012,.013),0,.42); boot=mat('p_boot',(.015,.015,.016),0,.36)
sub('p_body',body-hd-hands-feet,suit,.016,1,[(.11,.022),(.045,.009)])
sub('p_hands',grow(hands,3),glove,.005,1); sub('p_boots',grow(feet,1),boot,.02,2)
# ---- helmet (local: +Z up, -Y forward), ellipsoid shell with chin bar, eyeport, visor
hel=link(bpy.data.objects.new('p_helmet',None))
AZ=1.22
def port(az):
    u=abs(az)/AZ
    if u>=1: return (0.02,0.02)
    k=(1-u**6)**.5; mid=.03; return (mid-.30*k,mid+(.34-.05*u*u)*k)
def hpoint(az,el,g=1.0,rx=.132,ry=.158,rz=.150):
    x=math.sin(az)*math.cos(el); y=-math.cos(az)*math.cos(el); z=math.sin(el); f=clamp(-y)
    zz=z*rz
    if z<0: zz*=1.12+.10*f
    yy=y*ry*(1+(.10*f if z<-.05 else 0)*clamp(-z*3)); xx=x*rx*(1-.10*clamp(-z))
    if z<-.62: zz=-.62*rz*(1.12+.10*f)+(z+.62)*rz*.25
    return Vector((xx*g,yy*g,zz*g))
def shell(name,part,mt,g=1.0,nu=160,na=26,nb=22,nc=40):
    bm=bmesh.new(); cols=[]
    for i in range(nu):
        az=-math.pi+2*math.pi*i/nu; lo,hi=port(az)
        rows={'low':[lerp(-1.5,lo,j/na) for j in range(na+1)],'mid':[lerp(lo-.03,hi+.03,j/nb) for j in range(nb+1)],'top':[lerp(hi,1.555,j/nc) for j in range(nc+1)],'all':[lerp(-1.5,1.555,j/60) for j in range(61)]}[part]
        cols.append([bm.verts.new(hpoint(az,e,g)) for e in rows])
    for i in range(nu):
        A,B=cols[i],cols[(i+1)%nu]
        az=-math.pi+2*math.pi*(i+.5)/nu
        if part=='mid' and abs(az)>AZ+.05: continue
        for j in range(len(A)-1): bm.faces.new((A[j],B[j],B[j+1],A[j+1]))
    if part in('top','low'): pass
    m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o=link(bpy.data.objects.new(name,m)); m.materials.append(mt)
    for p in m.polygons: p.use_smooth=True
    o.parent=hel; return o
hw=mat('p_hshell',(.78,.78,.76),0,.28,1,.03); vis=mat('p_visor',(.02,.02,.022),.9,.06,1,.02); vis.node_tree.nodes['Principled BSDF'].inputs['Specular Tint'].default_value=(1,.75,.5,1)
trim=mat('p_trim',(.012,.012,.012),0,.5); org=mat('p_orange',(1,.115,.002),0,.3,1,.03)
for part in('top','low'):
    o=shell('p_hs_'+part,part,hw); z=o.modifiers.new('sol','SOLIDIFY'); z.thickness=.010; z.offset=-1
shell('p_vz','mid',vis,1.004); shell('p_in','all',trim,.93)
cu=bpy.data.curves.new('p_gasket','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0032; sp=cu.splines.new('POLY'); ring=[lerp(-AZ,AZ,i/80) for i in range(81)]; pp=[hpoint(a,port(a)[1],1.004) for a in ring]+[hpoint(a,port(a)[0],1.004) for a in reversed(ring)]
sp.points.add(len(pp)-1); sp.use_cyclic_u=True
for q,p in zip(sp.points,pp): q.co=(*p,1)
o=link(bpy.data.objects.new('p_gasket',cu)); cu.materials.append(trim); o.parent=hel
for sx in(1,-1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.024,depth=.012,location=(sx*.131,-.005,.012),rotation=(0,math.pi/2,0)); c=bpy.context.object; c.name='p_piv'; c.data.materials.append(trim); c.parent=hel
# centre stripe on the crown
bm=bmesh.new(); prev=None
for i in range(61):
    a=lerp(.39,2.75,i/60); row=[]
    for w in(-.017,-.006,.006,.017):
        v=Vector((w/.132,-math.cos(a),math.sin(a))); v.normalize(); row.append(bm.verts.new(hpoint(math.atan2(v.x,-v.y),math.asin(v.z),1.003)))
    if prev:
        for j in range(3): bm.faces.new((prev[j],prev[j+1],row[j+1],row[j]))
    prev=row
m=bpy.data.meshes.new('stripe'); bm.to_mesh(m); bm.free(); o=link(bpy.data.objects.new('p_stripe',m)); m.materials.append(org); o.parent=hel
for p in m.polygons: p.use_smooth=True
up=(ht-hc).normalized(); hel.location=hc+up*.085+Vector((0,-.012,0)); hel.rotation_mode='XYZ'; hel.rotation_euler=(math.radians(6),0,0)
# harness: two shoulder straps + lap belt as ribbons shrink-wrapped to the suit
bodyo=bpy.data.objects['p_body']; belt=mat('p_belt',(.75,.09,.003),0,.55); dg=bpy.context.evaluated_depsgraph_get()
def ribbon(pts,w,nm):
    """pts: (x,y,z) + outward dir; ray-cast back onto the suit so the webbing lies on the cloth"""
    bm=bmesh.new(); prev=None; ev=bodyo.evaluated_get(bpy.context.evaluated_depsgraph_get()); N=60; C=[]
    for i in range(N+1):
        u=i/N*(len(pts)-1); q=cat([(k,p[0]) for k,p in enumerate(pts)],u); d=cat([(k,p[1]) for k,p in enumerate(pts)],u).normalized()
        ok,co,no,_=ev.ray_cast(q+d*.6,-d,distance=1.0); C.append(((co if ok else q)+d*.010,d))
    P=[c[0] for c in C]
    for _ in range(6): P=[P[0]]+[(P[i-1]+P[i]*2+P[i+1])/4 for i in range(1,N)]+[P[-1]]
    for i in range(N+1):
        t=(P[min(i+1,N)]-P[max(i-1,0)]).normalized(); sd=C[i][1].cross(t).normalized(); row=[bm.verts.new(P[i]+sd*w),bm.verts.new(P[i]-sd*w)]
        if prev: bm.faces.new((prev[0],prev[1],row[1],row[0]))
        prev=row
    m=bpy.data.meshes.new(nm); bm.to_mesh(m); bm.free(); o=link(bpy.data.objects.new(nm,m)); m.materials.append(belt); z=o.modifiers.new('s','SOLIDIFY'); z.thickness=.005; z.offset=0
    for p in m.polygons: p.use_smooth=True
F=(0,-.85,.5); U=(0,-.3,1)
for x in(1,-1): ribbon([((x*.10,.47,.86),(0,.1,1)),((x*.095,.40,.86),U),((x*.085,.32,.76),F),((x*.06,.26,.62),F),((x*.03,.25,.50),F),((x*.012,.24,.43),F)],.021,'p_strap')

bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.032,depth=.014,location=(0,.205,.455),rotation=(math.radians(60),0,0)); c=bpy.context.object; c.name='p_lapbuckle'; c.data.materials.append(mat('p_bk',(.5,.5,.52),1,.25)); bv=c.modifiers.new('b','BEVEL'); bv.width=.003
col=bpy.data.collections.new('PILOT'); rt=link(bpy.data.objects.new('PILOT',None))
for o in list(bpy.data.objects):
    if o.name.startswith(('p_body','p_hands','p_boots','p_helmet','p_strap','p_lap')) and o.type in('MESH','EMPTY','CURVE'): o.parent=rt
    if (o.name.startswith('p_') and not o.name.startswith(('p_lower','p_upper'))) or o is rt:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
for o in list(bpy.data.objects):
    if o.name not in col.objects: bpy.data.objects.remove(o)
sc.collection.children.link(col); bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{LIB}/pilot.blend',compress=True); print('OK',[o.name for o in col.objects])
