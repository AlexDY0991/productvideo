"""build_fleet.py urban|pro <glb> <out.blend>: joins the official CAD export into a few objects, metre scale, nose -Y, ground z=0"""
import sys; sys.path.insert(0,'/home/user/productvideo/cg2027/lib'); from kit import *
import numpy as np
kind,src,out=sys.argv[1:4]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); sc=bpy.context.scene; O=[o for o in sc.objects if o.type=='MESH']
K=.057 if kind=='pro' else 1.0
def bb(o): B=np.array([o.matrix_world@Vector(c) for c in o.bound_box]); return B.min(0),B.max(0)
mn=np.min([bb(o)[0] for o in O],0); mx=np.max([bb(o)[1] for o in O],0); c=(mn+mx)/2; 
if kind=='pro': c[0]=-68.4; c[1]=0
off=Vector((-c[0],-c[1],-mn[2]))
M={'black':mat('fl_black',(.012,.012,.014),.0,.34,.5,.12),'white':mat('fl_white',(.80,.80,.79),0,.32,1,.04),'metal':mat('fl_metal',(.30,.30,.32),1,.3),'orange':mat('fl_orange',(1,.10,.0),0,.3,1,.03),'carbon':mat('fl_carbon',(.014,.014,.016),.1,.36,.8,.06),'seat':mat('fl_seat',(.03,.03,.034),0,.8)}
WH={'Material #1202914675','Material #278','Material #279111','Material #2791111','Material #2825274'}
keep={}; blades=[]
for o in O:
    a,b=bb(o); d=(b-a)*K; ctr=((a+b)/2+np.array(off))*K; n=o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ''
    base=n.split('.')[0]; img=[x.image for x in (o.material_slots[0].material.node_tree.nodes if o.material_slots and o.material_slots[0].material and o.material_slots[0].material.node_tree else []) if x.type=='TEX_IMAGE' and x.image]
    if kind=='pro' and .8<max(d[0],d[1])<.9 and d[2]<.08 and abs(ctr[0])>1.1: blades.append((o,ctr,d)); continue
    k='white' if base in WH else None
    if k is None and img: k='tex:'+n
    keep.setdefault(k or 'black',[]).append(o)
print('BLADES',[(o.name,[round(x,2) for x in c],[round(x,2) for x in d]) for o,c,d in blades][:20]); print('KEYS',{k:len(v) for k,v in keep.items()})
col=bpy.data.collections.new(kind.upper()); root=bpy.data.objects.new(kind.upper(),None); col.objects.link(root)
for k,L in keep.items():
    V=[];F=[];n=0; uv=[]; 
    for o in L:
        me=o.data; mw=np.array(o.matrix_world); co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; co=(co+np.array(off))*K; me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,'i4'); me.loop_triangles.foreach_get('vertices',t); li=np.empty(len(t),'i4'); me.loop_triangles.foreach_get('loops',li)
        if k.startswith('tex:') and me.uv_layers: u=np.empty(len(me.loops)*2,'f4'); me.uv_layers[0].data.foreach_get('uv',u); uv.append(u.reshape(-1,2)[li])
        V.append(co); F.append(t.reshape(-1,3)+n); n+=len(co)
    V=np.concatenate(V);F=np.concatenate(F); m=bpy.data.meshes.new('fl_'+k); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.ravel()); m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,3)); 
    if uv: l=m.uv_layers.new(); l.data.foreach_set('uv',np.concatenate(uv).ravel())
    m.update(); m.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); m.set_sharp_from_angle(angle=math.radians(32)); ob=bpy.data.objects.new(f'{kind}_{k.replace("tex:","")}',m); ob.parent=root; col.objects.link(ob)
    if k.startswith('tex:'): m.materials.append(bpy.data.materials[k[4:]])
    else: m.materials.append(M[k])
    print('OBJ',k,len(F),V.min(0).round(2),V.max(0).round(2))
root['hubs']=str([tuple(round(float(x),3) for x in c) for o,c,d in blades])
bpy.data.libraries.write(out,{col},fake_user=True,compress=True)
