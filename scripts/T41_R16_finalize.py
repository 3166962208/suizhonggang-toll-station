# T41 R16 finalizer - lower-cost validation renders, GLB export, viewer and audit.
# Uses the already-saved R16 geometry model; does not modify the R14 baseline.
import bpy, os, json, hashlib, struct, shutil
from mathutils import Vector

ROOT=r'D:\software\blender\projects'
MODEL=os.path.join(ROOT,'models','T41_white_terminal_detail_r16.blend')
R14=os.path.join(ROOT,'models','T41_white_terminal_final_r14.blend')
OUT=os.path.join(ROOT,'renders','T41_r16_detail')
EXPORTS=os.path.join(ROOT,'exports')
FULL_GLB=os.path.join(EXPORTS,'T41_suizhonggang_full_station_r16.glb')
ROBOT_GLB=os.path.join(EXPORTS,'T41_white_terminal_robot_r16.glb')
AUDIT=os.path.join(OUT,'T41_R16_detail_audit.json')
HTML=os.path.join(ROOT,'deliverables','T41_R16_viewer.html')
EXPECTED_MODEL='ff062ee81c0be464d23c11dedce13785fdb7b501091f2a959855eedab0525f28'
EXPECTED_R14='bdfa9e53fa3251d9f5e13d20ff35ad885a7df66ce23545463f33166b79038e34'
RIG_NAME='T41_R11_RENDER_RIG'

def sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def glb_info(path):
    with open(path,'rb') as f:
        h=f.read(12);assert h[:4]==b'glTF'
        version,total=struct.unpack('<II',h[4:12]);assert version==2 and total==os.path.getsize(path)
        length,kind=struct.unpack('<II',f.read(8));assert kind==0x4E4F534A
        d=json.loads(f.read(length).decode('utf-8'))
    return {'bytes':total,'nodes':len(d.get('nodes',[])),'meshes':len(d.get('meshes',[])),
      'materials':len(d.get('materials',[])),'textures':len(d.get('textures',[])),
      'images':len(d.get('images',[])),
      'cameras':sum(1 for n in d.get('nodes',[]) if 'camera' in n),
      'lights':sum(1 for n in d.get('nodes',[]) if 'extensions' in n and 'KHR_lights_punctual' in n['extensions']),
      'sha256':sha(path)}

assert os.path.exists(R14) and sha(R14)==EXPECTED_R14
assert os.path.exists(MODEL) and sha(MODEL)==EXPECTED_MODEL
assert not os.path.exists(FULL_GLB) and not os.path.exists(ROBOT_GLB)
os.makedirs(OUT,exist_ok=True);os.makedirs(EXPORTS,exist_ok=True);os.makedirs(os.path.dirname(HTML),exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=MODEL)
scene=bpy.context.scene
target=bpy.data.collections['T41_WHITE_TERMINAL']
rig=bpy.data.collections[RIG_NAME]
assert len(target.objects)==146 and sum(o.type=='MESH' for o in target.objects)==140
upper=bpy.data.objects['T41_R16_front_speaker_grille_upper']
lower=bpy.data.objects['T41_R16_front_speaker_grille_lower']
assert len(upper.data.polygons)==56 and len(lower.data.polygons)==56
assert sha(MODEL)==EXPECTED_MODEL

prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.get_devices()
cuda=[d for d in prefs.devices if d.type=='CUDA'];assert cuda
for d in prefs.devices:d.use=(d.type=='CUDA')
scene.render.engine='CYCLES';scene.cycles.device='GPU'
scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.exposure=-0.55;scene.view_settings.gamma=1.0

# Reuse R14 full-site overview: the new 112 tiny perforations do not alter a wide establishing shot.
r14_overview=os.path.join(ROOT,'renders','T41_r14_final','01_station_overview_final.png')
r16_overview=os.path.join(OUT,'01_station_overview_r16.png')
shutil.copy2(r14_overview,r16_overview)
render_results=[{'file':'01_station_overview_r16.png','reused_from':'T41_r14_final/01_station_overview_final.png',
                 'resolution':[1600,900],'samples':24,'rendered_by_r16':False,
                 'bytes':os.path.getsize(r16_overview),'sha256':sha(r16_overview)}]

cameras={
 'target':bpy.data.objects['T41_R11_CAMERA_TARGET_LANE'],
 'front':bpy.data.objects['T41_R11_CAMERA_ROBOT_FRONT'],
 'closeup':bpy.data.objects['T41_R16_CAMERA_FRONT_GRILLE_CLOSEUP']
}
old_hide={o.name:o.hide_render for o in scene.objects}
target_names=set(o.name for o in target.objects);rig_names=set(o.name for o in rig.objects)

# Temporary ground only for isolated robot views.
gm=bpy.data.meshes.new('T41_R16_TEMP_GROUND_MESH')
gm.from_pydata([(-8,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-8,-4,0.325)],[],[(0,1,2,3)])
gm.update()
ground=bpy.data.objects.new('T41_R16_TEMP_GROUND',gm);rig.objects.link(ground)
gmat=bpy.data.materials.new('T41_R16_TEMP_GROUND_MAT');gmat.use_nodes=True
gbsdf=next(n for n in gmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
gbsdf.inputs['Base Color'].default_value=(0.15,0.17,0.19,1);gbsdf.inputs['Roughness'].default_value=0.72
gm.materials.append(gmat)

specs=[
 {'file':'02_target_lane_r16.png','camera':'target','res':[1600,1200],'samples':20,'detail':False},
 {'file':'03_robot_front_r16.png','camera':'front','res':[1200,1600],'samples':20,'detail':True},
 {'file':'04_front_speaker_grilles_closeup_r16.png','camera':'closeup','res':[1000,1000],'samples':24,'detail':True}
]
for s in specs:
    if s['detail']:
        allowed=target_names|rig_names|{ground.name}
        for o in scene.objects:o.hide_render=(o.name not in allowed)
        ground.hide_render=False
    else:
        for o in scene.objects:
            if o.name in old_hide:o.hide_render=old_hide[o.name]
        ground.hide_render=True
    scene.camera=cameras[s['camera']]
    scene.render.resolution_x,scene.render.resolution_y=s['res']
    scene.cycles.samples=s['samples']
    scene.render.filepath=os.path.join(OUT,s['file'])
    bpy.ops.render.render(write_still=True)
    render_results.append({'file':s['file'],'camera':s['camera'],'resolution':s['res'],
      'samples':s['samples'],'device':'CUDA','detail_isolated':s['detail'],'rendered_by_r16':True,
      'bytes':os.path.getsize(scene.render.filepath),'sha256':sha(scene.render.filepath)})

for o in scene.objects:
    if o.name in old_hide:o.hide_render=old_hide[o.name]
scene.camera=cameras['target'];scene.cycles.samples=128
scene.render.resolution_x,scene.render.resolution_y=1920,1080
scene.render.filepath=os.path.join(OUT,'02_target_lane_r16.png')
bpy.data.objects.remove(ground,do_unlink=True)
if gm.users==0:bpy.data.meshes.remove(gm)
if gmat.users==0:bpy.data.materials.remove(gmat)

common={'export_format':'GLB','export_cameras':False,'export_lights':False,
 'export_materials':'EXPORT','export_image_format':'AUTO','export_texcoords':True,
 'export_normals':True,'export_tangents':True,'export_apply':True,'export_yup':True,
 'export_animations':False,'export_skins':False,'export_extras':True,'export_current_frame':True,
 'export_use_gltfpack':False,'export_draco_mesh_compression_enable':False,
 'use_active_scene':True,'use_renderable':False,'use_visible':False}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=FULL_GLB,use_selection=False,**common)
bpy.ops.object.select_all(action='DESELECT')
for o in target.objects:o.select_set(True)
bpy.context.view_layer.objects.active=next(iter(target.objects))
bpy.ops.export_scene.gltf(filepath=ROBOT_GLB,use_selection=True,**common)
bpy.ops.object.select_all(action='DESELECT')
full=glb_info(FULL_GLB);robot=glb_info(ROBOT_GLB)
assert full['nodes']==1576 and full['meshes']==932
assert robot['nodes']==146 and robot['meshes']==146
assert full['cameras']==0 and full['lights']==0 and robot['cameras']==0 and robot['lights']==0

captions={
 '01_station_overview_r16.png':'Full station overview - all 10 lanes, toll islands, booths and canopy',
 '02_target_lane_r16.png':'Target lane - robot and driver-side interaction',
 '03_robot_front_r16.png':'White robot front - screens, card/QR modules and perforated grilles',
 '04_front_speaker_grilles_closeup_r16.png':'Close-up - two 8x7 speaker/vent perforation arrays'
}
gallery=[
 ('../renders/T41_r16_detail/01_station_overview_r16.png','01_station_overview_r16.png'),
 ('../renders/T41_r16_detail/02_target_lane_r16.png','02_target_lane_r16.png'),
 ('../renders/T41_r16_detail/03_robot_front_r16.png','03_robot_front_r16.png'),
 ('../renders/T41_r16_detail/04_front_speaker_grilles_closeup_r16.png','04_front_speaker_grilles_closeup_r16.png'),
 ('../renders/T41_r12_cycles/04_service_side_detail.png','service'),
 ('../renders/T41_r12_cycles/05_marking_side_detail.png','marking')]
html="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>绥中港收费站 T41 R16</title>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>
<style>:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.65 "Microsoft YaHei",Arial,sans-serif}main{max-width:1500px;margin:28px auto;padding:0 22px 40px}h1{font-size:28px;margin:0 0 8px}h2{font-size:21px;margin:30px 0 12px}p{color:#bac5d0}.tabs,.toolbar{display:flex;gap:9px;flex-wrap:wrap;margin:16px 0}button,.download{background:#273342;color:#e8edf3;border:1px solid #526173;border-radius:7px;padding:9px 15px;cursor:pointer;text-decoration:none;display:inline-block}button.active{background:#315a78;border-color:#6da8d0}.viewer{display:none}.viewer.active{display:block}model-viewer{display:block;width:100%;height:70vh;min-height:520px;max-height:920px;background:linear-gradient(#202a36,#0b1016);border-radius:12px;border:1px solid #303a47}.status,.note{color:#aeb9c5;font-size:13px}.status{min-height:24px;margin:7px 2px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}figure img{display:block;width:100%;height:430px;object-fit:contain;background:#080a0d}figcaption{padding:8px 2px;color:#c8d1dc}@media(max-width:760px){main{padding:0 13px 30px}model-viewer{height:58vh;min-height:390px}.grid{grid-template-columns:1fr}figure img{height:360px}}</style></head><body><main>
<h1>绥中港收费站 · T41 R16 细节修订</h1><p>在 R14 基线基础上补齐正面右侧白色立柱上的两组扬声器/通风孔阵列。完整收费站、目标车道和其他已确认几何均保留。</p>
<div class="tabs"><button class="active" data-view="full">完整收费站</button><button data-view="robot">白色收费机器人</button></div>
<section id="full" class="viewer active"><model-viewer id="fullModel" src="../exports/T41_suizhonggang_full_station_r16.glb" camera-controls auto-rotate auto-rotate-delay="2500" camera-orbit="35deg 67deg 300m" camera-target="auto" field-of-view="35deg" shadow-intensity="0.8" exposure="0.9" tone-mapping="aces" environment-image="neutral" loading="eager"></model-viewer><div class="status" id="fullStatus">完整站点模型加载中……</div></section>
<section id="robot" class="viewer"><model-viewer id="robotModel" src="../exports/T41_white_terminal_robot_r16.glb" camera-controls auto-rotate auto-rotate-delay="2500" camera-orbit="90deg 75deg 5.2m" camera-target="auto" field-of-view="30deg" shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral" loading="eager"></model-viewer><div class="status" id="robotStatus">机器人模型加载中……</div></section>
<div class="toolbar"><a class="download" href="../exports/T41_suizhonggang_full_station_r16.glb" download>下载完整站点 GLB</a><a class="download" href="../exports/T41_white_terminal_robot_r16.glb" download>下载机器人 GLB</a><a class="download" href="../models/T41_white_terminal_detail_r16.blend" download>下载 Blender R16</a></div>
<p class="note">鼠标左键旋转，滚轮缩放，右键平移。首次加载 model-viewer 组件需要联网；模型和渲染图从本地读取。建议通过随包提供的本地服务脚本打开。</p>
<h2>Cycles 渲染图</h2><div class="grid">"""
for path,key in gallery:
    if key in captions:cap=captions[key]
    elif key=='service':cap='机器人服务侧检修门与蓝色灯带（R12）'
    else:cap='机器人标识侧格栅、反光条和箭头（R12）'
    html+='<figure><img src="'+path+'" alt="'+cap+'"><figcaption>'+cap+'</figcaption></figure>'
html+="""</div><p class="note">R16 新增两组 8×7 圆孔阵列，共 112 个直径约 5.6mm 的视觉穿孔件。它们依据正面参考照片补建，尚非厂家加工图尺寸。机器人绝对尺寸仍为照片估算，物理 1:1 尚未验收。</p></main>
<script>const bs=[...document.querySelectorAll('[data-view]')],ps=[...document.querySelectorAll('.viewer')];function setView(n,u=true){bs.forEach(b=>b.classList.toggle('active',b.dataset.view===n));ps.forEach(p=>p.classList.toggle('active',p.id===n));if(u){const x=new URL(location.href);if(n==='robot')x.searchParams.set('view','robot');else x.searchParams.delete('view');history.replaceState({},'',x);}}bs.forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));if(new URLSearchParams(location.search).get('view')==='robot')setView('robot',false);for(const [i,s,l] of [['fullModel','fullStatus','完整收费站'],['robotModel','robotStatus','白色收费机器人']]){const e=document.getElementById(i),t=document.getElementById(s);e.addEventListener('load',()=>t.textContent=l+'已加载，可以旋转和缩放。');e.addEventListener('error',()=>t.textContent=l+'加载失败，请检查本地服务和GLB文件路径。');}</script></body></html>"""
with open(HTML,'w',encoding='utf-8') as f:f.write(html)

report={
 'batch':'T41_R16_FRONT_SPEAKER_GRILLE_DETAIL',
 'input_model':MODEL,'input_sha256':EXPECTED_MODEL,'input_unchanged':sha(MODEL)==EXPECTED_MODEL,
 'r14_baseline_model':R14,'r14_baseline_sha256':EXPECTED_R14,'r14_baseline_unchanged':sha(R14)==EXPECTED_R14,
 'geometry_change':{'added_objects':['T41_R16_front_speaker_grille_upper','T41_R16_front_speaker_grille_lower'],
  'added_holes_per_grille':56,'total_added_holes':112,'hole_diameter_m':0.0056,
  'grid':'8 columns x 7 rows per grille','source_reference':'10_white_terminal_front.jpg'},
 'scene_objects':len(scene.objects),'target_objects':len(target.objects),'target_meshes':sum(o.type=='MESH' for o in target.objects),
 'gpu':'NVIDIA GeForce 940MX','compute_backend':'CUDA','denoiser':'OPENIMAGEDENOISE',
 'render_results':render_results,'full_station_glb':{'path':FULL_GLB,**full},
 'robot_glb':{'path':ROBOT_GLB,**robot},'viewer_html':HTML,
 'physical_1to1_accepted':False,
 'limitations':['Perforation arrays are photo-estimated detail geometry, not manufacturer fabrication dimensions.',
 'Robot absolute dimensions remain photo-estimated until manufacturer drawings or site measurements are available.']
}
with open(AUDIT,'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('T41_R16_FINALIZED')
print(json.dumps(report,ensure_ascii=False))
print('HTML',HTML)
