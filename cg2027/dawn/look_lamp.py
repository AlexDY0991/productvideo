"""close look at the cast of lanterns. look_lamp.py [cast|seat]"""
import sys,time; src=open('/home/user/productvideo/cg2027/dawn/shots.py').read(); W_=sys.argv[1]; exec(src[:src.index("@shot('a01'")]); t0=time.time(); sc=reset(1600,900,spp=14,bounces=4); sc.cycles.diffuse_bounces=1; sc.cycles.transparent_max_bounces=24
if W_=='cast':
    scene_jetty(1); X=dict(round=(0,0),hex=(-.92,.30),tall=(.86,.30))
    for k,(x,y) in X.items(): l=Lamp(k,1.,22); l.act(1,lambda f:dict(at=(x,y,.05),yaw=0,tilt=(0,{'round':-5,'hex':3,'tall':4}[k]),lit=1.,wv=1.2)); 
    flakes_(1500,1,(-2,2,-1.2,3,0,2),5,(.003,.007)); cam=camera(45,2.8); cam.location=(.05,-3.2,.74); aim(cam,(-.02,0,.46)); cam.data.dof.focus_distance=2.8
else:
    scene_jetty(1); c=Craft(lite=True); l=Lamp('round',1.,60); l.root.parent=c.root; g=(( .270,-.205,.690),(-.270,-.205,.690)); l.act(1,lambda f:dict(at=(0,.10,.275),tilt=(4,0),arms=((g[0],1.),(g[1],1.)),wind=(0,.12,.02))); cam=camera(48,3); cam.location=(1.9,-2.3,1.15); aim(cam,(.0,-.1,.62)); cam.data.dof.focus_distance=2.8
print('build',round(time.time()-t0,1)); sc.frame_set(1); sc.render.filepath=f'{SP}/prev/lamp_{W_}.exr'; bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0,1))
