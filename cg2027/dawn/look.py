import sys,time; sys.path.insert(0,'/home/user/productvideo/cg2027/dawn'); exec(open('/home/user/productvideo/cg2027/dawn/silk.py').read())
S='/tmp/claude-0/s/348198099212/scratchpad'; t0=time.time(); sc=reset(960,540,spp=16,bounces=4); sc.cycles.diffuse_bounces=1; sc.cycles.transparent_max_bounces=24
w=sc.world.node_tree.nodes['Background']; w.inputs[0].default_value=(.05,.13,.32,1); w.inputs[1].default_value=.10
sn=mat('snow',(.55,.62,.75),0,.8); bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(sn)
g=LampGoat('ivory'); g.act(1,lambda f:idle(1,face=30,head=(2,-20,4),lid=.12)); h=LampGoat('rose'); h.act(1,lambda f:idle(20,face=-20,head=(4,10,-6),at=(1.15,.5,0),joy=1)); j=LampGoat('jade'); j.act(1,lambda f:idle(9,face=20,head=(-6,30,0),at=(-1.2,.6,0)))
area('moon',(4,6,5),(0,0,.5),4,160,(.45,.66,1)); cam=camera(58,2.0,3.4); cam.location=(-.15,-3.3,.95); aim(cam,(.05,-.1,.66)); print('build',round(time.time()-t0,1))
sc.frame_set(1); sc.render.filepath=f'{S}/prev/dawn_goat.exr'; bpy.ops.render.render(write_still=True); print('done',round(time.time()-t0,1))
