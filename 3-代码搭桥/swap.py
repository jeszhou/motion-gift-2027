"""把桥换成你自己的 3D 模型。用法见《换成自定义形状》教程：
    blender -b data/bridge.blend -P swap.py -- 你的模型.glb
支持 .glb .gltf .obj .fbx .stl .blend。会自动缩放、摆正位置，原来的桥备份成 plate-桥/ 和 parts-桥.json。"""
import bpy,sys,os,json,random,glob
from mathutils import Vector as V, Matrix
HIGH,WIDE=15.,42.                                                  # 模型最高、最宽能占多少（桥大约高 15、宽 45）
here=os.path.dirname(os.path.abspath(__file__)); src=os.path.abspath(sys.argv[sys.argv.index('--')+1]); ext=os.path.splitext(src)[1].lower()
if not os.path.exists(src): sys.exit('找不到模型：'+src)
# 1. 清掉桥、河岸和桥里的灯，只留环境光
for o in list(bpy.data.objects):
    if o.type=='MESH' or (o.type=='LIGHT' and o.name not in('天光','正脊轮廓','雨后轮廓','水汽补光')): bpy.data.objects.remove(o)
# 2. 读进模型
old=set(bpy.data.objects)
if ext in('.glb','.gltf'): bpy.ops.import_scene.gltf(filepath=src)
elif ext=='.obj': bpy.ops.wm.obj_import(filepath=src)
elif ext=='.stl': bpy.ops.wm.stl_import(filepath=src)
elif ext=='.fbx': (bpy.ops.wm.fbx_import if hasattr(bpy.types,'WM_OT_fbx_import') else bpy.ops.import_scene.fbx)(filepath=src)
elif ext=='.blend':
    with bpy.data.libraries.load(src) as (a,b): b.objects=a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
else: sys.exit('不认识这种格式：'+ext)
new=[o for o in bpy.data.objects if o not in old]
for o in new:
    if o.type in('LIGHT','CAMERA'): o.hide_render=True
mesh=[o for o in new if o.type=='MESH' and not o.hide_render]
if not mesh: sys.exit('这个文件里没有 3D 物体')
# 3. 缩放、居中、踩在水面上
bpy.context.view_layer.update(); pts=[o.matrix_world@V(c) for o in mesh for c in o.bound_box]; lo=[min(p[i] for p in pts) for i in range(3)]; hi=[max(p[i] for p in pts) for i in range(3)]
s=min(HIGH/(hi[2]-lo[2]),WIDE/(hi[0]-lo[0])); M=Matrix.Scale(s,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
for o in new:
    if o.parent is None: o.matrix_world=M@o.matrix_world
bpy.context.view_layer.update()
# 4. 正面补一盏暖光，不然只看得到剪影
L=bpy.data.lights.new('正面暖光','AREA'); L.energy=2200; L.size=12; L.color=(1,.78,.52); lo_=bpy.data.objects.new('正面暖光',L); bpy.context.scene.collection.objects.link(lo_); lo_.location=(-14,-26,15); lo_.rotation_euler=(V((0,0,7))-lo_.location).to_track_quat('-Z','Y').to_euler()
# 5. 导出形状数据，代码靠它排成你的模型
total=sum(len(o.data.polygons) for o in mesh); random.seed(1); parts=[]
for o in mesh:
    if total>9000: d=o.modifiers.new('减面','DECIMATE'); d.ratio=9000/total
dg=bpy.context.evaluated_depsgraph_get()
for o in mesh:
    e=o.evaluated_get(dg); m=e.to_mesh()
    for p in m.polygons:
        f=[[round(x,4) for x in e.matrix_world@m.vertices[i].co] for i in p.vertices]; parts.append([o.name,random.uniform(.4,1),[f,f]])
    e.to_mesh_clear()
    if total>9000: o.modifiers.remove(o.modifiers['减面'])
# 6. 备份桥，写入新的
P=here+'/data/parts.json'; B=here+'/data/parts-桥.json'; Q=here+'/plate'; R=here+'/plate-桥'
if not os.path.exists(B): os.rename(P,B)
if not os.path.exists(R): os.rename(Q,R)
else:
    for f in glob.glob(Q+'/*.png'): os.remove(f)                   # 上一个自定义模型的画面
os.makedirs(Q,exist_ok=True); json.dump(parts,open(P,'w')); bpy.ops.wm.save_as_mainfile(filepath=here+'/data/custom.blend')
print('换好了：',len(parts),'个面。下一步用 data/custom.blend 出画面')
