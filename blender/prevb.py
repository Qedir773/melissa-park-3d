# sürətli baxış: hamam avadanlığı. prevb.py <çıxış> <en>
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from bath import *; import lib,bpy,time
lib.reset(); sc=bpy.context.scene; W=sys.argv[3] if len(sys.argv)>3 else 'sv'
floor(-1.2,-1.6,1.2,1.0,'bath_floor_b'); box(-1.2,1.0,0,1.2,1.05,2.7,'bath_brown'); box(-1.25,-1.6,0,-1.2,1.0,2.7,'bath_brown'); box(1.2,-1.6,0,1.25,1.0,2.7,'bath_brown')
if 's' in W: shower(.95,.95,'yx').put(x=.72,y=.52)
if 't' in W: toilet('bath_brown').put(x=-.55,y=.83)
if 'v' in W: vanity(.75).put(x=-.6,y=.77); towelrail().put(x=.5,y=1.0)
if 'r' in W: radiator().put(x=0,y=1.0); bathmat().put(x=0,y=-.2); pbin(.8,.6)
sc.cycles.samples=28; sc.cycles.use_denoising=True; sc.cycles.max_bounces=7; r=int(sys.argv[2]); sc.render.resolution_x=r; sc.render.resolution_y=int(r*.9); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.97,.93,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75
lamp('AREA',0,-.4,2.65,60,(1,.95,.88),size=1.2); [setattr(l.data,'energy',4) for l in LAMPS[:-1]]
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=float(os.environ.get('LN',24))
p,q=eval(os.environ.get('CM','((-.5,-1.5,1.6),(.35,.6,1.1))')); cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.view_settings.view_transform='AgX'; sc.render.filepath=sys.argv[1]; sc.render.image_settings.file_format='JPEG'; t=time.time(); bpy.ops.render.render(write_still=True); print('render',round(time.time()-t,1),'tris',sum(len(p.vertices)-2 for o in OBJ for p in o.data.polygons))
