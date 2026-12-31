"""可选：用 Blender 重出真桥画面（plate/ 里已经有做好的）。先把要重出的图从 plate/ 移走，再运行：
    blender -b data/bridge.blend -P plate.py -- 172 173 174
改了 cam.py 的镜头，先运行 python3 cam.py，再重出 172–233 全部画面。"""
import bpy,sys,os,time,math,json
from mathutils import Vector as V
here=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index('--')+1:]
cams=json.load(open(here+'/data/cam.json')); sc=bpy.context.scene
if sys.platform=='darwin':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices:d.use=d.type!='CPU'
    sc.cycles.device='GPU'
else:
    sc.cycles.device='CPU'; sc.render.threads_mode='AUTO'
sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.use_persistent_data=True
try: sc.cycles.denoising_use_gpu=True
except Exception: pass
sc.render.film_transparent=True; sc.render.resolution_percentage=int(os.environ.get('PCT','100')); sc.render.image_settings.color_depth='8'
# 真水面：桥、灯都在里面有倒影
m=bpy.data.materials.new('水'); m.use_nodes=True; n=m.node_tree; bs=n.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(.004,.005,.006,1); bs.inputs['Roughness'].default_value=.07
tc=n.nodes.new('ShaderNodeNewGeometry'); mp=n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.42,1.25,1); no=n.nodes.new('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.1; no.inputs['Detail'].default_value=4; bu=n.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.12
n.links.new(tc.outputs['Position'],mp.inputs[0]); n.links.new(mp.outputs[0],no.inputs['Vector']); n.links.new(no.outputs[0],bu.inputs['Height']); n.links.new(bu.outputs[0],bs.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,20,-.05)); w=bpy.context.object; w.scale=(260,170,1); w.data.materials.append(m)
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.data.type=='AREA': o.visible_glossy=False
w.scale=(900,1400,1); w.location.y=600
c=bpy.data.objects.new('飞',bpy.data.cameras.new('飞')); sc.collection.objects.link(c); c.data.sensor_width=36; c.data.clip_start=.05; c.data.clip_end=7000; sc.camera=c
for f in a:
    out=f'{here}/{os.environ.get("OUT","plate")}/{int(f):05d}.png'
    if os.path.exists(out): continue
    e,l,F=cams[f]; c.location=e; c.rotation_euler=(V(l)-V(e)).to_track_quat('-Z','Y').to_euler(); c.data.lens=F; no.inputs['W'].default_value=int(f)/30*.9
    t=time.time(); sc.render.filepath=out; bpy.ops.render.render(write_still=True); print('FRAME',f,round(time.time()-t,1),flush=True)
