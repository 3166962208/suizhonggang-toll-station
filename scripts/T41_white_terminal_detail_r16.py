# T41 R16 - add the two missing front speaker/vent perforation arrays.
# Derived from R14. Does not overwrite R14 or any previous checkpoint.
import bpy, os, json, hashlib, struct, math
from mathutils import Vector

ROOT=r'D:\software\blender\projects'
SRC=os.path.join(ROOT,'models','T41_white_terminal_final_r14.blend')
DST=os.path.join(ROOT,'models','T41_white_terminal_detail_r16.blend')
OUT=os.path.join(ROOT,'renders','T41_r16_detail')
EXPORTS=os.path.join(ROOT,'exports')
FULL_GLB=os.path.join(EXPORTS,'T41_suizhonggang_full_station_r16.glb')
ROBOT_GLB=os.path.join(EXPORTS,'T41_white_terminal_robot_r16.glb')
AUDIT=os.path.join(OUT,'T41_R16_detail_audit.json')
HTML=os.path.join(ROOT,'deliverables','T41_R16_viewer.html')
EXPECTED_R14='bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34'
RIG_NAME='T41_R11_RENDER_RIG'

def sha(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

def bounds(obj):
    pts=[obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return {'min':[min(p[i] for p in pts) for i in range(3)],
            'max':[max(p[i] for p in pts) for i in range(3)]}

def signature(scene,excluded):
    return {
      o.name:(tuple(round(v,8) for row in o.matrix_world for v in row),
              o.hide_render,o.hide_viewport,
              o.data.name if o.data else None,
              tuple(sorted(c.name for c in o.users_collection)))
      for o in scene.objects if o.name not in excluded
    }

def glb_info(path):
    with open(path,'rb') as f:
        h=f.read(12)
        assert h[:4]==b'glTF'
        version,total=struct.unpack('<II',h[4:12])
        assert version==2 and total==os.path.getsize(path)
        length,kind=struct.unpack('<II',f.read(8))
        assert kind==0x4E4F534A
        d=json.loads(f.read(length).decode('utf-8'))
    return {
      'bytes':total,'nodes':len(d.get('nodes',[])),'meshes':len(d.get('meshes',[])),
      'materials':len(d.get('materials',[])),'textures':len(d.get('textures',[])),
      'images':len(d.get('images',[])),
      'cameras':sum(1 for n in d.get('nodes',[]) if 'camera' in n),
      'lights':sum(1 for n in d.get('nodes',[]) if 'extensions' in n and 'KHR_lights_punctual' in n['extensions']),
      'sha256':sha(path)
    }

os.makedirs(OUT,exist_ok=True)
os.makedirs(EXPORTS,exist_ok=True)
os.makedirs(os.path.dirname(HTML),exist_ok=True)
assert os.path.normcase(bpy.data.filepath)==os.path.normcase(SRC)
assert os.path.exists(SRC) and sha(SRC)==EXPECTED_R14
assert not os.path.exists(DST),'R16 output already exists; do not overwrite a checkpoint.'
assert not os.path.exists(FULL_GLB) and not os.path.exists(ROBOT_GLB)
scene=bpy.context.scene
target=bpy.data.collections['T41_WHITE_TERMINAL']
rig=bpy.data.collections[RIG_NAME]
assert len(target.objects)==144 and sum(o.type=='MESH' for o in target.objects)==138
target_names=set(o.name for o in target.objects)
rig_names=set(o.name for o in rig.objects)
before_non_target=signature(scene,target_names|rig_names)

# The source front photo shows two separate rectangular perforation fields
# on the white right-hand front column; the R14 inventory has no speaker/vent grille objects.
shell=bpy.data.objects['T41_WHITE_01_cabinet_shell']
shell_b=bounds(shell)
upper_screen=bounds(bpy.data.objects['T41_R7_upper_screen_surround'])
front_x=shell_b['max'][0]+0.003
right_column_y=(shell_b['max'][1]+upper_screen['max'][1])/2.0
mat=bpy.data.materials.new('T41_R16_PBR_Speaker_Perforation_Black')
mat.diffuse_color=(0.012,0.015,0.018,1)
mat.use_nodes=True
bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value=(0.012,0.015,0.018,1)
bsdf.inputs['Roughness'].default_value=0.82
bsdf.inputs['Metallic'].default_value=0.04

def make_perforation_array(name,center_z):
    cols,rows=8,7
    spacing_y,spacing_z=0.0125,0.0125
    radius=0.0028
    segments=12
    verts=[]
    faces=[]
    for row in range(rows):
        for col in range(cols):
            cy=right_column_y+(col-(cols-1)/2.0)*spacing_y
            cz=center_z+(row-(rows-1)/2.0)*spacing_z
            start=len(verts)
            for k in range(segments):
                a=2.0*math.pi*k/segments
                verts.append((front_x,cy+radius*math.cos(a),cz+radius*math.sin(a)))
            faces.append(tuple(range(start,start+segments)))
    mesh=bpy.data.meshes.new(name+'_MESH')
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    target.objects.link(obj)
    mesh.materials.append(mat)
    obj['detail']='8x7 circular front speaker/vent perforations'
    obj['rows']=rows
    obj['columns']=cols
    obj['hole_diameter_m']=radius*2
    obj['source_reference']='10_white_terminal_front.jpg'
    return obj

upper=make_perforation_array('T41_R16_front_speaker_grille_upper',1.72)
lower=make_perforation_array('T41_R16_front_speaker_grille_lower',1.13)
target_names.update([upper.name,lower.name])
assert len(upper.data.polygons)==56 and len(lower.data.polygons)==56
assert signature(scene,target_names|rig_names)==before_non_target

# Add a dedicated close-up camera to inspect both perforation fields.
cam_data=bpy.data.cameras.new('T41_R16_CAMERA_FRONT_GRILLE_CLOSEUP_DATA')
cam=bpy.data.objects.new('T41_R16_CAMERA_FRONT_GRILLE_CLOSEUP',cam_data)
rig.objects.link(cam)
rig_names.add(cam.name)
cam.location=(front_x+2.75,right_column_y-0.10,1.56)
aim(cam,(front_x,right_column_y,1.48))
cam_data.lens=85
cam_data.sensor_width=36
cam_data.dof.use_dof=False
cam['purpose']='Close-up validation of front speaker/vent perforation arrays'

# Save R16 before temporary render ground is created.
scene.render.engine='CYCLES'
scene.cycles.device='GPU'
scene.cycles.samples=128
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.exposure=-0.55
scene.view_settings.gamma=1.0
bpy.ops.wm.save_as_mainfile(filepath=DST)
output_sha=sha(DST)

# Configure CUDA.
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA'
prefs.get_devices()
cuda=[d for d in prefs.devices if d.type=='CUDA']
assert cuda,'CUDA device unavailable.'
for d in prefs.devices:
    d.use=(d.type=='CUDA')

cameras={
 'station':bpy.data.objects['T41_R11_CAMERA_STATION_OVERVIEW'],
 'target':bpy.data.objects['T41_R11_CAMERA_TARGET_LANE'],
 'front':bpy.data.objects['T41_R11_CAMERA_ROBOT_FRONT'],
 'closeup':cam
}
old_hide={o.name:o.hide_render for o in scene.objects}
# Temporary neutral ground, used only in isolated robot close-up render.
ground_mesh=bpy.data.meshes.new('T41_R16_TEMP_GROUND_MESH')
ground_mesh.from_pydata([(-8,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-8,-4,0.325)],[],[(0,1,2,3)])
ground_mesh.update()
ground=bpy.data.objects.new('T41_R16_TEMP_GROUND',ground_mesh)
rig.objects.link(ground)
ground_mat=bpy.data.materials.new('T41_R16_TEMP_GROUND_MAT')
ground_mat.use_nodes=True
ground_bsdf=next(n for n in ground_mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
ground_bsdf.inputs['Base Color'].default_value=(0.15,0.17,0.19,1)
ground_bsdf.inputs['Roughness'].default_value=0.72
ground_mesh.materials.append(ground_mat)

specs=[
 {'file':'01_station_overview_r16.png','camera':'station','res':[1600,900],'samples':16,'detail':False},
 {'file':'02_target_lane_r16.png','camera':'target','res':[1600,1200],'samples':20,'detail':False},
 {'file':'03_robot_front_r16.png','camera':'front','res':[1200,1600],'samples':20,'detail':True},
 {'file':'04_front_speaker_grilles_closeup_r16.png','camera':'closeup','res':[1200,1200],'samples':24,'detail':True}
]
renders=[]
for spec in specs:
    if spec['detail']:
        allowed=set(o.name for o in target.objects)|rig_names|{ground.name}
        for o in scene.objects: o.hide_render=(o.name not in allowed)
        ground.hide_render=False
    else:
        for o in scene.objects:
            if o.name in old_hide: o.hide_render=old_hide[o.name]
        ground.hide_render=True
    scene.camera=cameras[spec['camera']]
    scene.render.resolution_x,scene.render.resolution_y=spec['res']
    scene.render.resolution_percentage=100
    scene.cycles.samples=spec['samples']
    scene.cycles.device='GPU'
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.render.filepath=os.path.join(OUT,spec['file'])
    bpy.ops.render.render(write_still=True)
    renders.append({
      'file':spec['file'],'camera':spec['camera'],'resolution':spec['res'],
      'samples':spec['samples'],'device':'CUDA','detail_isolated':spec['detail'],
      'bytes':os.path.getsize(scene.render.filepath),'sha256':sha(scene.render.filepath)
    })

for o in scene.objects:
    if o.name in old_hide: o.hide_render=old_hide[o.name]
scene.camera=cameras['target']
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1920,1080,100
scene.cycles.samples=128
scene.render.filepath=os.path.join(OUT,'02_target_lane_r16.png')
bpy.data.objects.remove(ground,do_unlink=True)
if ground_mesh.users==0: bpy.data.meshes.remove(ground_mesh)
if ground_mat.users==0: bpy.data.materials.remove(ground_mat)

# Export full station and robot. Cameras/lights are intentionally excluded.
common={
 'export_format':'GLB','export_cameras':False,'export_lights':False,
 'export_materials':'EXPORT','export_image_format':'AUTO',
 'export_texcoords':True,'export_normals':True,'export_tangents':True,
 'export_apply':True,'export_yup':True,'export_animations':False,
 'export_skins':False,'export_extras':True,'export_current_frame':True,
 'export_use_gltfpack':False,'export_draco_mesh_compression_enable':False,
 'use_active_scene':True,'use_renderable':False,'use_visible':False
}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=FULL_GLB,use_selection=False,**common)
bpy.ops.object.select_all(action='DESELECT')
for o in target.objects: o.select_set(True)
bpy.context.view_layer.objects.active=next(iter(target.objects))
bpy.ops.export_scene.gltf(filepath=ROBOT_GLB,use_selection=True,**common)
bpy.ops.object.select_all(action='DESELECT')
full_info=glb_info(FULL_GLB)
robot_info=glb_info(ROBOT_GLB)
assert full_info['nodes']==1576 and full_info['meshes']==932
assert robot_info['nodes']==146 and robot_info['meshes']==146
assert full_info['cameras']==0 and full_info['lights']==0
assert robot_info['cameras']==0 and robot_info['lights']==0

captions={
 '01_station_overview_r16.png':'Full station overview - all 10 lanes, toll islands, booths and canopy',
 '02_target_lane_r16.png':'Target lane - robot and driver-side interaction',
 '03_robot_front_r16.png':'White robot front - screens, card/QR modules and new perforated grilles',
 '04_front_speaker_grilles_closeup_r16.png':'Close-up - two 8x7 speaker/vent perforation arrays'
}
gallery=[
 ('../renders/T41_r16_detail/01_station_overview_r16.png','01_station_overview_r16.png'),
 ('../renders/T41_r16_detail/02_target_lane_r16.png','02_target_lane_r16.png'),
 ('../renders/T41_r16_detail/03_robot_front_r16.png','03_robot_front_r16.png'),
 ('../renders/T41_r16_detail/04_front_speaker_grilles_closeup_r16.png','04_front_speaker_grilles_closeup_r16.png'),
 ('../renders/T41_r12_cycles/04_service_side_detail.png','service'),
 ('../renders/T41_r12_cycles/05_marking_side_detail.png','marking')
]
html="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>绥中港收费站 T41 R16</title>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.65 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 22px 40px}h1{font-size:28px;margin:0 0 8px}h2{font-size:21px;margin:30px 0 12px}p{color:#bac5d0}
.tabs,.toolbar{display:flex;gap:9px;flex-wrap:wrap;margin:16px 0}button,.download{background:#273342;color:#e8edf3;border:1px solid #526173;border-radius:7px;padding:9px 15px;cursor:pointer;text-decoration:none;display:inline-block}
button.active{background:#315a78;border-color:#6da8d0}.viewer{display:none}.viewer.active{display:block}
model-viewer{display:block;width:100%;height:70vh;min-height:520px;max-height:920px;background:linear-gradient(#202a36,#0b1016);border-radius:12px;border:1px solid #303a47}
.status,.note{color:#aeb9c5;font-size:13px}.status{min-height:24px;margin:7px 2px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}
figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}figure img{display:block;width:100%;height:430px;object-fit:contain;background:#080a0d}figcaption{padding:8px 2px;color:#c8d1dc}
@media(max-width:760px){main{padding:0 13px 30px}model-viewer{height:58vh;min-height:390px}.grid{grid-template-columns:1fr}figure img{height:360px}}
</style></head><body><main>
<h1>绥中港收费站 · T41 R16 细节修订</h1>
<p>在 R14 基线基础上补齐正面右侧白色立柱上的两组扬声器/通风孔阵列。完整收费站、目标车道和机器人其他已确认几何均保留。</p>
<div class="tabs"><button class="active" data-view="full">完整收费站</button><button data-view="robot">白色收费机器人</button></div>
<section id="full" class="viewer active"><model-viewer id="fullModel" src="../exports/T41_suizhonggang_full_station_r16.glb" camera-controls auto-rotate auto-rotate-delay="2500" camera-orbit="35deg 67deg 300m" camera-target="auto" field-of-view="35deg" shadow-intensity="0.8" exposure="0.9" tone-mapping="aces" environment-image="neutral" loading="eager"></model-viewer><div class="status" id="fullStatus">完整站点模型加载中……</div></section>
<section id="robot" class="viewer"><model-viewer id="robotModel" src="../exports/T41_white_terminal_robot_r16.glb" camera-controls auto-rotate auto-rotate-delay="2500" camera-orbit="90deg 75deg 5.2m" camera-target="auto" field-of-view="30deg" shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral" loading="eager"></model-viewer><div class="status" id="robotStatus">机器人模型加载中……</div></section>
<div class="toolbar"><a class="download" href="../exports/T41_suizhonggang_full_station_r16.glb" download>下载完整站点 GLB</a><a class="download" href="../exports/T41_white_terminal_robot_r16.glb" download>下载机器人 GLB</a><a class="download" href="../models/T41_white_terminal_detail_r16.blend" download>下载 Blender R16</a></div>
<p class="note">鼠标左键旋转，滚轮缩放，右键平移。首次加载 model-viewer 组件需要联网；模型和渲染图从本地读取。建议通过随包提供的本地服务脚本打开。</p>
<h2>Cycles 渲染图</h2><div class="grid">"""
for path,key in gallery:
    if key in captions: cap=captions[key]
    elif key=='service': cap='机器人服务侧检修门与蓝色灯带（R12）'
    else: cap='机器人标识侧格栅、反光条和箭头（R12）'
    html+='<figure><img src="'+path+'" alt="'+cap+'"><figcaption>'+cap+'</figcaption></figure>'
html+="""</div>
<p class="note">R16 新增两组 8×7 圆孔阵列，共 112 个直径约 5.6mm 的穿孔视觉件。它们依据正面参考照片补建，尚非厂家加工图尺寸。机器人绝对尺寸仍为照片估算，物理 1:1 尚未验收。</p>
</main><script>
const buttons=[...document.querySelectorAll('[data-view]')],panels=[...document.querySelectorAll('.viewer')];
function setView(name,update=true){buttons.forEach(b=>b.classList.toggle('active',b.dataset.view===name));panels.forEach(p=>p.classList.toggle('active',p.id===name));if(update){const u=new URL(location.href);if(name==='robot')u.searchParams.set('view','robot');else u.searchParams.delete('view');history.replaceState({},'',u);}}
buttons.forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));if(new URLSearchParams(location.search).get('view')==='robot')setView('robot',false);
for(const [id,status,label] of [['fullModel','fullStatus','完整收费站'],['robotModel','robotStatus','白色收费机器人']]){const e=document.getElementById(id),s=document.getElementById(status);e.addEventListener('load',()=>s.textContent=label+'已加载，可以旋转和缩放。');e.addEventListener('error',()=>s.textContent=label+'加载失败，请检查本地服务和GLB文件路径。');}
</script></body></html>"""
with open(HTML,'w',encoding='utf-8') as f:f.write(html)

report={
 'batch':'T41_R16_FRONT_SPEAKER_GRILLE_DETAIL',
 'input_model':SRC,'input_sha256':EXPECTED_R14,'input_unchanged':sha(SRC)==EXPECTED_R14,
 'output_model':DST,'output_sha256':output_sha,'output_bytes':os.path.getsize(DST),
 'geometry_change':{'added_objects':[upper.name,lower.name],'added_holes_per_grille':56,'total_added_holes':112,'hole_diameter_m':0.0056,'grille_centers_y':right_column_y,'grille_centers_z':[1.72,1.13]},
 'scene_objects':len(scene.objects),'target_objects':len(target.objects),'target_meshes':sum(o.type=='MESH' for o in target.objects),
 'non_target_geometry_unchanged':True,'gpu':'NVIDIA GeForce 940MX','compute_backend':'CUDA','denoiser':'OPENIMAGEDENOISE',
 'render_results':renders,
 'full_station_glb':{'path':FULL_GLB,**full_info},
 'robot_glb':{'path':ROBOT_GLB,**robot_info},
 'viewer_html':HTML,
 'physical_1to1_accepted':False,
 'limitations':['Perforation arrays are photo-estimated detail geometry, not manufacturer fabrication dimensions.','Robot absolute dimensions remain photo-estimated until manufacturer drawings or site measurements are available.']
}
with open(AUDIT,'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('T41_R16_COMPLETE')
print(json.dumps(report,ensure_ascii=False))
print('HTML',HTML)
