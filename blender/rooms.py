# Fasad pəncərələri üçün otaq şəkilləri (pəncərədən içəri baxış, lampalar yanır)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_ import *; import lib
k=sys.argv[1]; O=sys.argv[2]
V={'A':[('a',(4.58,.12,1.45),(4.58,5,1.2)),('b',(4.35,14.45,1.45),(4.35,9,1.2))],'B':[('c',(4.85,14.5,1.45),(4.85,9,1.2))],'C':[('d',(4.9,.12,1.45),(4.9,5,1.2))],'F':[('f',(11.7,-.1,1.9),(11.7,8,1.8))]}[k]
lib.reset(); info=SC[k](); sc=bpy.context.scene; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.render.resolution_x=sc.render.resolution_y=320; sc.render.image_settings.file_format='PNG'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.02
for n,e in EMIT.items():
    m=bpy.data.materials.get(n)
    if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=e
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.angle=math.radians(90); cam.data.clip_start=.02; sc.view_settings.exposure=.9; sc.view_settings.view_transform='Standard'
for n,p,q in V: cam.location=p; cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{O}/room_{n}.png'; bpy.ops.render.render(write_still=True)
