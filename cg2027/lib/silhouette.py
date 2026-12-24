"""Side silhouettes of the aircraft models, for the papercut versions: python silhouette.py st|pro|urban"""
import bpy,sys,time,json,numpy as np,shapely
from shapely.ops import unary_union
S='/tmp/claude-0/s/348198099212/scratchpad'; kind=sys.argv[1]; t=time.time()
with bpy.data.libraries.load(f'{S}/lib/{kind}.blend') as (a,b): b.collections=[kind.upper()]
bpy.context.scene.collection.children.link(b.collections[0]); bpy.context.view_layer.update(); out={}
for o in b.collections[0].objects:
    if o.type!='MESH' or o.name.startswith('prop_'): continue
    m=o.data; m.calc_loop_triangles(); n=len(m.vertices); v=np.empty(n*3,'f4'); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    T=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); C=v[T].mean(1); print(o.name,len(T),flush=True)
    for tag,k in(('near',C[:,0]<-.02),('mid',np.abs(C[:,0])<.10)):
        if o.name.startswith('st_arm') and tag=='mid': continue
        P=np.stack([-v[T[k]][:,:,1],v[T[k]][:,:,2]],-1).astype('f8')
        if not len(P): continue
        ar=np.abs((P[:,1,0]-P[:,0,0])*(P[:,2,1]-P[:,0,1])-(P[:,2,0]-P[:,0,0])*(P[:,1,1]-P[:,0,1]))/2; P=P[ar>2e-7]
        if not len(P): continue
        g=shapely.polygons(P); g=shapely.union_all(shapely.set_precision(g,.0004)); g=shapely.simplify(g.buffer(.004).buffer(-.004),.0012); out[f'{o.name}|{tag}']=shapely.to_wkt(g,rounding_precision=4)
    print('  ',round(time.time()-t,1),flush=True)
json.dump(out,open(f'{S}/work/sil_{kind}.json','w'))
