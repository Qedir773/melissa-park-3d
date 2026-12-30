# Gül kartları atlası: flowers.py <ph> <çıxış.webp>; hər xana bir kol, ~30° yuxarıdan
import sys,math,bpy,numpy as np
from mathutils import Vector,Matrix
from PIL import Image
PH,OUT=sys.argv[1:3]; PX=512; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.transparent_max_bounces=32; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=PX; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.3
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; C=[]
for n in('flower_gazania','periwinkle_plant'):
    bf=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/mod/{n}/{n}.gltf'); bpy.context.view_layer.update(); new=[o for o in bpy.data.objects if o not in bf and o.type=='MESH']
    if n=='flower_gazania':
        m=new[0].data.materials[0]; nt=m.node_tree; bs=[q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'][0]; im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{PH}/mod/{n}/textures/{n}_alpha_1k.png'); im.image.colorspace_settings.name='Non-Color'; nt.links.new(im.outputs[0],bs.inputs['Alpha'])
    for o in new: C.append((sum(len(p.vertices)-2 for p in o.data.polygons),n,o)); o.hide_render=True; print(n,o.name,[round(q,2) for q in o.dimensions])
at=Image.new('RGBA',(PX*2,PX*2)); k=0
pick=sorted([c for c in C if c[1]=='flower_gazania'],key=lambda c:-c[2].dimensions.z)[:2]+sorted([c for c in C if c[1]!='flower_gazania'],key=lambda c:-c[2].dimensions.z)[:2]
for _,n,o in pick:
    o.hide_render=False; P=np.array([o.matrix_world@v.co for v in o.data.vertices]); lo,hi=P.min(0),P.max(0); c=(lo+hi)/2; e=math.radians(28); d=Vector((0,-math.cos(e),math.sin(e))); x=Vector((1,0,0)); y=d.cross(x); u=P@np.array(x); v=P@np.array(y); s=max(np.ptp(u),np.ptp(v))*1.04; cc=Vector(c); cc+=y*((v.min()+s/2-.01)-cc.dot(y)); M=Matrix((x,y,d)).transposed().to_4x4(); M.translation=cc+d*5; cam.matrix_world=M; cam.data.ortho_scale=s; sc.render.filepath='/tmp/_fl.png'; bpy.ops.render.render(write_still=True); at.paste(Image.open('/tmp/_fl.png'),((k%2)*PX,k//2*PX)); o.hide_render=True; print(k,n,o.name,'olcu',round(s,3)); k+=1
from scipy import ndimage as nd
a=np.asarray(at).copy(); m=a[...,3]>40; ix=nd.distance_transform_edt(~m,return_indices=True)[1]; a[...,:3]=a[ix[0],ix[1],:3]; Image.fromarray(a,'RGBA').save(OUT,quality=84,alpha_quality=88,method=6,exact=True)
