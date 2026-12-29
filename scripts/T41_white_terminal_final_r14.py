# T41 R14 - exposure correction for the procedural daylight Cycles pass.
# Source: R13. Geometry, PBR materials and R13 GLB exports are reused unchanged.
import bpy
import os
import json
import hashlib
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_final_r13.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_final_r14.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r14_final')
AUDIT = os.path.join(OUT, 'T41_R14_cycles_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R14_viewer.html')
FULL_GLB = os.path.join(ROOT, 'exports', 'T41_suizhonggang_full_station_r13.glb')
ROBOT_GLB = os.path.join(ROOT, 'exports', 'T41_white_terminal_robot_r13.glb')
EXPECTED_R13 = 'da9e0a0067db9762d2e326622d9b0af4859952c6b8903cce7ec0d517df3b39cd'
RIG_NAME = 'T41_R11_RENDER_RIG'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
rig = bpy.data.collections[RIG_NAME]
rig_names = set(o.name for o in rig.objects)

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def make_ground():
    mesh=bpy.data.meshes.new('T41_R14_TEMP_GROUND_MESH')
    mesh.from_pydata([(-8,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-8,-4,0.325)],[],[(0,1,2,3)])
    mesh.update()
    obj=bpy.data.objects.new('T41_R14_TEMP_GROUND',mesh)
    rig.objects.link(obj)
    mat=bpy.data.materials.new('T41_R14_TEMP_GROUND_MAT')
    mat.use_nodes=True
    bsdf=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value=(0.15,0.17,0.19,1)
    bsdf.inputs['Roughness'].default_value=0.72
    mesh.materials.append(mat)
    return obj,mesh,mat

os.makedirs(OUT,exist_ok=True)
os.makedirs(os.path.dirname(HTML),exist_ok=True)
assert os.path.normcase(bpy.data.filepath)==os.path.normcase(SRC)
assert os.path.exists(SRC) and sha(SRC)==EXPECTED_R13
assert not os.path.exists(DST),'R14 output already exists; do not overwrite a prior checkpoint.'
assert len(collection.objects)==144 and sum(o.type=='MESH' for o in collection.objects)==138
assert len(rig.objects)==10
assert os.path.exists(FULL_GLB) and os.path.exists(ROBOT_GLB)

# R13 used a physically based multiple-scattering sky; its environment contribution was too bright.
world=bpy.data.worlds['T41_R11_DAYLIGHT_WORLD']
background=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
sky=next(n for n in world.node_tree.nodes if n.type=='TEX_SKY')
sky.sun_intensity=0.50
sky.sun_disc=False
background.inputs['Strength'].default_value=0.08

# Retain soft daylight, but reduce total incident energy and return to the R12 exposure baseline.
bpy.data.lights['T41_R11_SUN_DAYLIGHT'].energy=1.0
bpy.data.lights['T41_R11_KEY_SOFTBOX'].energy=1250
bpy.data.lights['T41_R11_FILL_SOFTBOX'].energy=600
bpy.data.lights['T41_R11_RIM_SOFTBOX'].energy=800
bpy.data.lights['T41_R11_LANE_SOFTBOX'].energy=480
scene.view_settings.exposure=-0.55
scene.view_settings.gamma=1.0
scene.render.engine='CYCLES'
scene.cycles.device='GPU'
scene.cycles.samples=128
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.filepath=os.path.join(OUT,'02_target_lane_final.png')
scene.camera=bpy.data.objects['T41_R11_CAMERA_TARGET_LANE']
bpy.ops.wm.save_as_mainfile(filepath=DST)
output_sha=sha(DST)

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
}
old_hide={o.name:o.hide_render for o in scene.objects}
ground,ground_mesh,ground_mat=make_ground()
specs=[
 {'file':'01_station_overview_final.png','camera':'station','res':[1600,900],'samples':24,'detail':False},
 {'file':'02_target_lane_final.png','camera':'target','res':[1600,1200],'samples':32,'detail':False},
 {'file':'03_robot_front_final.png','camera':'front','res':[1200,1600],'samples':32,'detail':True},
]
renders=[]
for s in specs:
    if s['detail']:
        allowed=target_names|rig_names|{ground.name}
        for obj in scene.objects:
            obj.hide_render=obj.name not in allowed
        ground.hide_render=False
    else:
        for obj in scene.objects:
            if obj.name in old_hide:
                obj.hide_render=old_hide[obj.name]
        ground.hide_render=True
    scene.camera=cameras[s['camera']]
    scene.render.resolution_x,scene.render.resolution_y=s['res']
    scene.render.resolution_percentage=100
    scene.cycles.samples=s['samples']
    scene.cycles.device='GPU'
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.render.filepath=os.path.join(OUT,s['file'])
    bpy.ops.render.render(write_still=True)
    renders.append({
      'file':s['file'],'camera':s['camera'],'resolution':s['res'],
      'samples':s['samples'],'device':'CUDA','detail_isolated':s['detail'],
      'bytes':os.path.getsize(scene.render.filepath),'sha256':sha(scene.render.filepath)
    })

for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render=old_hide[obj.name]
scene.camera=cameras['target']
scene.cycles.samples=128
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1920,1080,100
scene.render.filepath=os.path.join(OUT,'02_target_lane_final.png')
bpy.data.objects.remove(ground,do_unlink=True)
if ground_mesh.users==0: bpy.data.meshes.remove(ground_mesh)
if ground_mat.users==0: bpy.data.materials.remove(ground_mat)

captions={
 '01_station_overview_final.png':'Full station overview - all lanes, canopy, roads and toll islands',
 '02_target_lane_final.png':'Target lane - white robot and driver window interaction',
 '03_robot_front_final.png':'White robot front - PBR shell, screens, controls and beacon',
 '04_service_side_detail.png':'Service side - access door, blue LED and hardware',
 '05_marking_side_detail.png':'Marking side - grille, Chinese decal, reflector and arrow',
}
gallery=[
 ('../renders/T41_r14_final/01_station_overview_final.png','01_station_overview_final.png'),
 ('../renders/T41_r14_final/02_target_lane_final.png','02_target_lane_final.png'),
 ('../renders/T41_r14_final/03_robot_front_final.png','03_robot_front_final.png'),
 ('../renders/T41_r12_cycles/04_service_side_detail.png','04_service_side_detail.png'),
 ('../renders/T41_r12_cycles/05_marking_side_detail.png','05_marking_side_detail.png'),
]
html="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>绥中港收费站三维模型</title>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>
<style>
*{box-sizing:border-box}body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 20px}h1{font-size:28px;margin:0 0 8px}p{color:#bac5d0}
.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}button{background:#273342;color:#e8edf3;border:1px solid #526173;border-radius:7px;padding:9px 15px;cursor:pointer}
button.active{background:#315a78;border-color:#6da8d0}model-viewer{width:100%;height:68vh;min-height:460px;background:linear-gradient(#202a36,#0b1016);border-radius:12px;border:1px solid #303a47}
.viewer{display:none}.viewer.active{display:block}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px;margin-top:20px}
figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}
img{display:block;width:100%;height:430px;object-fit:contain;background:#080a0d}figcaption{padding:8px 2px;color:#c8d1dc}
.note{color:#aeb9c5;font-size:13px}code{overflow-wrap:anywhere}
@media(max-width:760px){model-viewer{height:55vh;min-height:360px}.grid{grid-template-columns:1fr}img{height:360px}}
</style></head><body><main>
<h1>绥中港收费站 · 三维模型交付</h1>
<p>完整收费站场景保留全部车道、收费岛、收费亭、道路和雨棚；白色自助缴费机器人已完成PBR材质与Cycles灯光检查。可切换完整站点和单台机器人进行交互查看。</p>
<div class="tabs"><button class="active" data-view="full">完整收费站</button><button data-view="robot">白色收费机器人</button></div>
<div id="full" class="viewer active"><model-viewer src="../exports/T41_suizhonggang_full_station_r13.glb" camera-controls auto-rotate shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral" interaction-prompt="auto"></model-viewer></div>
<div id="robot" class="viewer"><model-viewer src="../exports/T41_white_terminal_robot_r13.glb" camera-controls auto-rotate shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral" interaction-prompt="auto"></model-viewer></div>
<p class="note">鼠标左键旋转，滚轮缩放，右键平移。三维交互组件从Google CDN加载，需要联网；GLB模型文件保存在本地exports目录。</p>
<h2>Cycles 渲染效果</h2><div class="grid">"""
for path,filename in gallery:
    html+='<figure><img src="'+path+'" alt="'+captions[filename]+'"><figcaption>'+captions[filename]+'</figcaption></figure>'
html+="""</div><h2>模型文件</h2><ul>
<li>完整收费站：<code>exports/T41_suizhonggang_full_station_r13.glb</code> · """+str(os.path.getsize(FULL_GLB))+""" bytes</li>
<li>白色机器人：<code>exports/T41_white_terminal_robot_r13.glb</code> · """+str(os.path.getsize(ROBOT_GLB))+""" bytes</li>
</ul><p class="note">机器人绝对尺寸仍缺少厂家尺寸图/现场实测，物理1:1尚未验收。</p></main>
<script>document.querySelectorAll('[data-view]').forEach(btn=>btn.addEventListener('click',()=>{document.querySelectorAll('[data-view]').forEach(x=>x.classList.toggle('active',x===btn));document.querySelectorAll('.viewer').forEach(x=>x.classList.toggle('active',x.id===btn.dataset.view));}));</script>
</body></html>"""
with open(HTML,'w',encoding='utf-8') as f:
    f.write(html)

report={
 'batch':'T41_R14_CYCLES_EXPOSURE_CORRECTION',
 'input_model':SRC,'input_sha256':EXPECTED_R13,'input_unchanged':sha(SRC)==EXPECTED_R13,
 'output_model':DST,'output_sha256':output_sha,'output_bytes':os.path.getsize(DST),
 'scene_objects':len(scene.objects),'target_objects':len(collection.objects),'target_meshes':sum(o.type=='MESH' for o in collection.objects),
 'render_rig_objects':len(rig.objects),'gpu':'NVIDIA GeForce 940MX','compute_backend':'CUDA','denoiser':'OPENIMAGEDENOISE',
 'sky_model':'Sky Texture MULTIPLE_SCATTERING',
 'lighting':{'sky_strength':0.08,'sky_sun_intensity':0.50,'sun_energy':1.0,'key_energy':1250,'fill_energy':600,'rim_energy':800,'lane_energy':480,'exposure':-0.55},
 'render_results':renders,
 'full_station_glb_sha256':sha(FULL_GLB),'full_station_glb_bytes':os.path.getsize(FULL_GLB),
 'robot_glb_sha256':sha(ROBOT_GLB),'robot_glb_bytes':os.path.getsize(ROBOT_GLB),
 'viewer_html':HTML,
 'physical_1to1_accepted':False,
 'limitations':['R14 corrects R13 overexposure; R13 GLB geometry/material payload is reused unchanged.','Robot absolute dimensions remain photo-estimated; physical 1:1 acceptance requires manufacturer drawings or site measurements.']
}
with open(AUDIT,'w',encoding='utf-8') as f:
    json.dump(report,f,ensure_ascii=False,indent=2)

print('T41_R14_COMPLETE')
print(json.dumps(report,ensure_ascii=False))
print('HTML',HTML)


# Final interactive viewer: explicit framing, front-facing robot camera, URL-selectable tabs.
FINAL_VIEWER_HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>绥中港收费站 · T41 三维模型交付</title>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.65 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 22px 40px}
h1{font-size:28px;line-height:1.3;margin:0 0 8px}
h2{font-size:21px;margin:30px 0 12px}
p{color:#bac5d0}
.lead{max-width:1000px}
.tabs{display:flex;gap:9px;flex-wrap:wrap;margin:18px 0 10px}
button,.download{background:#273342;color:#e8edf3;border:1px solid #526173;border-radius:7px;padding:9px 15px;cursor:pointer;text-decoration:none;display:inline-block}
button.active{background:#315a78;border-color:#6da8d0}
.viewer{display:none}
.viewer.active{display:block}
model-viewer{display:block;width:100%;height:70vh;min-height:520px;max-height:920px;background:linear-gradient(#202a36,#0b1016);border-radius:12px;border:1px solid #303a47}
.status{min-height:24px;color:#9fb2c5;font-size:13px;margin:7px 2px}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;margin-top:14px}
figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}
figure img{display:block;width:100%;height:430px;object-fit:contain;background:#080a0d}
figcaption{padding:8px 2px;color:#c8d1dc}
.note{color:#aeb9c5;font-size:13px}
code{overflow-wrap:anywhere;color:#d5e1ed}
ul{padding-left:22px}
@media(max-width:760px){main{padding:0 13px 30px}h1{font-size:23px}model-viewer{height:58vh;min-height:390px}.grid{grid-template-columns:1fr}figure img{height:360px}}
</style>
</head>
<body>
<main>
<h1>绥中港收费站 · T41 三维模型交付</h1>
<p class="lead">完整收费站场景保留全部车道、道路、收费岛、收费亭和雨棚；白色自助缴费机器人保留独立细节模型及PBR材质。可切换完整站点与单台机器人，支持鼠标旋转、缩放和平移。</p>

<div class="tabs">
<button class="active" data-view="full">完整收费站</button>
<button data-view="robot">白色收费机器人</button>
</div>

<section id="full" class="viewer active">
<model-viewer id="fullModel" src="../exports/T41_suizhonggang_full_station_r13.glb"
  camera-controls auto-rotate auto-rotate-delay="2500" rotation-per-second="8deg"
  camera-orbit="35deg 67deg 300m" camera-target="auto" field-of-view="35deg"
  min-camera-orbit="auto auto 70m" max-camera-orbit="auto auto 700m"
  shadow-intensity="0.8" exposure="0.9" tone-mapping="aces" environment-image="neutral"
  loading="eager" interaction-prompt="auto">
</model-viewer>
<div class="status" id="fullStatus">完整收费站模型加载中……</div>
</section>

<section id="robot" class="viewer">
<model-viewer id="robotModel" src="../exports/T41_white_terminal_robot_r13.glb"
  camera-controls auto-rotate auto-rotate-delay="2500" rotation-per-second="12deg"
  camera-orbit="90deg 75deg 5.2m" camera-target="auto" field-of-view="30deg"
  min-camera-orbit="auto auto 2.5m" max-camera-orbit="auto auto 20m"
  shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral"
  loading="eager" interaction-prompt="auto">
</model-viewer>
<div class="status" id="robotStatus">白色收费机器人模型加载中……</div>
</section>

<div class="toolbar">
<a class="download" href="../exports/T41_suizhonggang_full_station_r13.glb" download>下载完整站点 GLB</a>
<a class="download" href="../exports/T41_white_terminal_robot_r13.glb" download>下载机器人 GLB</a>
<a class="download" href="../models/T41_white_terminal_final_r14.blend" download>下载 Blender R14 源文件</a>
</div>
<p class="note">鼠标左键旋转，滚轮缩放，右键平移。首次加载完整站点GLB约16MB；机器人GLB约6MB。建议通过随包提供的本地服务脚本打开，不要直接双击HTML（浏览器可能限制 file:// 下的模型读取）。</p>

<h2>Cycles 渲染检查图</h2>
<div class="grid">
<figure><img src="../renders/T41_r14_final/01_station_overview_final.png" alt="完整收费站总览"><figcaption>完整收费站总览 · 1600×900 · 24 samples</figcaption></figure>
<figure><img src="../renders/T41_r14_final/02_target_lane_final.png" alt="目标车道交互"><figcaption>目标车道交互 · 1600×1200 · 32 samples</figcaption></figure>
<figure><img src="../renders/T41_r14_final/03_robot_front_final.png" alt="白色机器人正面"><figcaption>白色机器人正面 · 1200×1600 · 32 samples</figcaption></figure>
<figure><img src="../renders/T41_r12_cycles/04_service_side_detail.png" alt="机器人服务侧"><figcaption>机器人服务侧细节 · R12检查图 · 900×1200</figcaption></figure>
<figure><img src="../renders/T41_r12_cycles/05_marking_side_detail.png" alt="机器人标识侧"><figcaption>机器人标识侧细节 · R12检查图 · 900×1200</figcaption></figure>
</div>

<h2>交付文件</h2>
<ul>
<li>完整收费站：<code>exports/T41_suizhonggang_full_station_r13.glb</code> · 16,722,068 bytes</li>
<li>白色机器人：<code>exports/T41_white_terminal_robot_r13.glb</code> · 6,088,164 bytes</li>
<li>Blender工作文件：<code>models/T41_white_terminal_final_r14.blend</code> · 6,983,262 bytes</li>
</ul>
<p class="note">模型已通过 Blender glTF 重新导入检查：完整站点 1,574 nodes / 930 meshes / 370 materials；机器人 144 nodes / 144 meshes / 34 materials；未导出相机和灯光。机器人绝对尺寸仍缺少厂家尺寸图或现场实测，物理1:1尚未验收。R14调整的是Cycles环境和曝光；GLB沿用R13几何及PBR材质数据。</p>
</main>

<script>
const buttons=[...document.querySelectorAll('[data-view]')];
const panels=[...document.querySelectorAll('.viewer')];
function setView(name,updateUrl=true){
  buttons.forEach(b=>b.classList.toggle('active',b.dataset.view===name));
  panels.forEach(p=>p.classList.toggle('active',p.id===name));
  if(updateUrl){
    const u=new URL(location.href);
    if(name==='robot')u.searchParams.set('view','robot');else u.searchParams.delete('view');
    history.replaceState({},'',u);
  }
}
buttons.forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
const initial=new URLSearchParams(location.search).get('view');
if(initial==='robot')setView('robot',false);
function wireStatus(id,statusId,label){
  const el=document.getElementById(id), status=document.getElementById(statusId);
  el.addEventListener('load',()=>{status.textContent=label+'已加载，可以旋转和缩放。';});
  el.addEventListener('error',()=>{status.textContent=label+'加载失败，请检查本地服务和GLB文件路径。';});
}
wireStatus('fullModel','fullStatus','完整收费站模型');
wireStatus('robotModel','robotStatus','白色收费机器人模型');
</script>
</body>
</html>'''
with open(HTML, 'w', encoding='utf-8') as f:
    f.write(FINAL_VIEWER_HTML)
print('FINAL_VIEWER_WRITTEN', HTML, os.path.getsize(HTML))
