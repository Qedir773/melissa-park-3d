import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from site_ import *; import lib,time
k=sys.argv[1]; which=[int(x) for x in sys.argv[2].split(',')]; mode=sys.argv[3]; out=sys.argv[4]; res=int(sys.argv[5]) if len(sys.argv)>5 else 640
t=time.time(); lib.reset(); info=SC[k](); FXL=lib.fxtake(); print('build',round(time.time()-t,1),'objs',len(OBJ),'tris',sum(len(p.vertices)-2 for o in OBJ for p in o.data.polygons)); 
top={}
for o in OBJ: n=o.get('ph') or o.data.materials[0].name; top[n]=top.get(n,0)+sum(len(p.vertices)-2 for p in o.data.polygons)
print(sorted(top.items(),key=lambda a:-a[1])[:14])
sc=bpy.context.scene; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6; sc.render.resolution_x=res; sc.render.resolution_y=int(res*.625); sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
if mode=='day': bg.inputs[0].default_value=(.75,.87,1,1); bg.inputs[1].default_value=3.2; [setattr(o.data,'energy',0) for o in LAMPS]
else: bg.inputs[0].default_value=(.05,.08,.18,1); bg.inputs[1].default_value=.15; [setattr(bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',e) for n,e in EMIT.items() if n in bpy.data.materials]
sc.view_settings.exposure=1.0 if mode=='day' else .2
if mode=='day':
    s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.data.energy=6; s.data.angle=.01; s.data.color=(1,.93,.82); s.rotation_euler=(1.0,0,-.5); sc.collection.objects.link(s)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=.02; cam.data.clip_end=2000
for i in which:
    p,q,l=info['cams'][i]; cam.location=p; cam.data.lens=l; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{out}_{k}{i}_{mode}.png'; t=time.time(); bpy.ops.render.render(write_still=True); print('render',i,round(time.time()-t,1))
