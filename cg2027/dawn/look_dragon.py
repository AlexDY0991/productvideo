"""close look at the dragon lantern's head"""
import time; src=open('/home/user/productvideo/cg2027/dawn/shots.py').read(); exec(src[:src.index("@shot('a01'")]); t0=time.time()
sc=reset(960,540,spp=12,bounces=4); sc.cycles.diffuse_bounces=1; sc.cycles.transparent_max_bounces=24; sky2(); d=LampDragon(40,.92,.60); CP=[(9,16,3),(5,11,5.5),(-1,8,6),(-6,5,3.6),(-4.5,.5,1.4),(0,-2.2,1.5),(3,-3.6,2.0)]; T_=[0.]
for a,b in zip(CP,CP[1:]): T_.append(T_[-1]+(V(b)-V(a)).length)
path=lambda u:cat(list(zip(T_,CP)),clamp(u+T_[5],0,T_[-1])); d.follow(1,path,lambda f:0,span=10); d.light(lambda i,n:1.,1)
moon(900,(8,2,12)); cam=camera(34,5); cam.location=(3.2,-12,1.6); aim(cam,(-.6,0,2.4)); sc.frame_set(1); sc.render.filepath=f'{SP}/prev/dawn_dragon.exr'; bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0,1))
