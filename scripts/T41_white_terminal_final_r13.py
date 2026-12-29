# T41 R13 - final Cycles views and GLB exports (full station + white robot).
# Source: R12. Keeps all lanes/roads/booths/canopy and excludes the render rig from GLB.
import bpy
import os
import json
import hashlib
import struct
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_cycles_r12.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_final_r13.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r13_final')
EXPORTS = os.path.join(ROOT, 'exports')
FULL_GLB = os.path.join(EXPORTS, 'T41_suizhonggang_full_station_r13.glb')
ROBOT_GLB = os.path.join(EXPORTS, 'T41_white_terminal_robot_r13.glb')
AUDIT = os.path.join(OUT, 'T41_R13_final_export_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R13_viewer.html')
EXPECTED_R12 = '185284c625de64942df0b62bc2b780d59f02905c62663046e80ee8e339816ac0'
RIG_NAME = 'T41_R11_RENDER_RIG'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
rig = bpy.data.collections[RIG_NAME]
rig_names = set(o.name for o in rig.objects)

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def signature(scene, excluded):
    return {
        o.name: (
            tuple(round(v, 8) for row in o.matrix_world for v in row),
            o.hide_render,
            o.hide_viewport,
            o.data.name if o.data else None,
            tuple(sorted(c.name for c in o.users_collection)),
            tuple(m.name if m else None for m in o.data.materials) if o.type == 'MESH' else (),
        )
        for o in scene.objects if o.name not in excluded
    }

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def make_ground():
    mesh = bpy.data.meshes.new('T41_R13_TEMP_GROUND_MESH')
    mesh.from_pydata([(-8,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-8,-4,0.325)], [], [(0,1,2,3)])
    mesh.update()
    obj = bpy.data.objects.new('T41_R13_TEMP_GROUND', mesh)
    rig.objects.link(obj)
    material = bpy.data.materials.new('T41_R13_TEMP_GROUND_MAT')
    material.use_nodes = True
    bsdf = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.15,0.17,0.19,1)
    bsdf.inputs['Roughness'].default_value = 0.72
    mesh.materials.append(material)
    return obj, mesh, material

def parse_glb(path):
    with open(path, 'rb') as f:
        header = f.read(12)
        assert header[:4] == b'glTF'
        version, total_length = struct.unpack('<II', header[4:12])
        assert version == 2 and total_length == os.path.getsize(path)
        chunk_len, chunk_type = struct.unpack('<II', f.read(8))
        assert chunk_type == 0x4E4F534A
        data = json.loads(f.read(chunk_len).decode('utf-8'))
    return {
        'version': version,
        'file_bytes': total_length,
        'nodes': len(data.get('nodes', [])),
        'meshes': len(data.get('meshes', [])),
        'materials': len(data.get('materials', [])),
        'textures': len(data.get('textures', [])),
        'images': len(data.get('images', [])),
        'scenes': len(data.get('scenes', [])),
    }

os.makedirs(OUT, exist_ok=True)
os.makedirs(EXPORTS, exist_ok=True)
os.makedirs(os.path.dirname(HTML), exist_ok=True)
assert os.path.normcase(bpy.data.filepath) == os.path.normcase(SRC)
assert os.path.exists(SRC) and sha(SRC) == EXPECTED_R12
assert not os.path.exists(DST), 'R13 output already exists; do not overwrite a prior checkpoint.'
assert not os.path.exists(FULL_GLB) and not os.path.exists(ROBOT_GLB)
assert len(collection.objects) == 144
assert sum(o.type == 'MESH' for o in collection.objects) == 138
assert len(rig.objects) == 10

before_non_target = signature(scene, target_names | rig_names)

# Replace flat world colour with a procedural Nishita daylight sky.
world = bpy.data.worlds['T41_R11_DAYLIGHT_WORLD']
world.use_nodes = True
nodes = world.node_tree.nodes
links = world.node_tree.links
background = next(n for n in nodes if n.type == 'BACKGROUND')
for link in list(links):
    if link.to_node == background and link.to_socket == background.inputs['Color']:
        links.remove(link)
sky = nodes.new('ShaderNodeTexSky')
sky.name = 'T41_R13_NISHITA_SKY'
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation = 0.72
sky.sun_rotation = 2.15
sky.sun_intensity = 1.0
sky.air_density = 1.0
sky.ozone_density = 1.0
sky.sun_disc = True
links.new(sky.outputs['Color'], background.inputs['Color'])
background.inputs['Strength'].default_value = 0.32

# Slightly soften the direct sun and keep fill light controlled.
bpy.data.lights['T41_R11_SUN_DAYLIGHT'].energy = 1.0
bpy.data.lights['T41_R11_KEY_SOFTBOX'].energy = 1250
bpy.data.lights['T41_R11_FILL_SOFTBOX'].energy = 600
bpy.data.lights['T41_R11_RIM_SOFTBOX'].energy = 800
bpy.data.lights['T41_R11_LANE_SOFTBOX'].energy = 480

# Reframe the overview for a little more horizon while preserving all station lanes.
overview = bpy.data.objects['T41_R11_CAMERA_STATION_OVERVIEW']
overview.location = (52, -68, 36)
overview.data.lens = 32
aim(overview, (-2.5, -3.0, 1.8))
target_camera = bpy.data.objects['T41_R11_CAMERA_TARGET_LANE']
target_camera.location = (3.5, -13.0, 5.0)
target_camera.data.lens = 50
aim(target_camera, (-2.6, -7.2, 1.25))
front_camera = bpy.data.objects['T41_R11_CAMERA_ROBOT_FRONT']
front_camera.location = (-0.2, -10.0, 3.0)
front_camera.data.lens = 70
aim(front_camera, (-5.04, -7.13, 1.48))

# Cycles final settings for this workstation.
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == 'CUDA']
assert cuda_devices, 'CUDA device unavailable.'
for device in prefs.devices:
    device.use = (device.type == 'CUDA')

scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = -0.35
scene.view_settings.gamma = 1.0
scene.camera = target_camera
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.filepath = os.path.join(OUT, '02_target_lane_final.png')

assert signature(scene, target_names | rig_names) == before_non_target
bpy.ops.wm.save_as_mainfile(filepath=DST)
output_sha = sha(DST)

# High-resolution final views. Isolate only the robot for the hero view.
old_hide = {o.name: o.hide_render for o in scene.objects}
ground, ground_mesh, ground_mat = make_ground()
render_specs = [
    {'file':'01_station_overview_final.png','camera':'station','resolution':[1600,900],'samples':32,'detail':False},
    {'file':'02_target_lane_final.png','camera':'target','resolution':[1600,1200],'samples':32,'detail':False},
    {'file':'03_robot_front_final.png','camera':'front','resolution':[1200,1600],'samples':32,'detail':True},
]
camera_map = {'station':overview,'target':target_camera,'front':front_camera}
render_results = []
for spec in render_specs:
    if spec['detail']:
        allowed = target_names | rig_names | {ground.name}
        for obj in scene.objects:
            obj.hide_render = obj.name not in allowed
        ground.hide_render = False
    else:
        for obj in scene.objects:
            if obj.name in old_hide:
                obj.hide_render = old_hide[obj.name]
        ground.hide_render = True
    scene.camera = camera_map[spec['camera']]
    scene.render.resolution_x, scene.render.resolution_y = spec['resolution']
    scene.render.resolution_percentage = 100
    scene.cycles.samples = spec['samples']
    scene.cycles.device = 'GPU'
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.render.filepath = os.path.join(OUT, spec['file'])
    bpy.ops.render.render(write_still=True)
    render_results.append({
        'file':spec['file'],'camera':spec['camera'],'resolution':spec['resolution'],
        'samples':spec['samples'],'device':'CUDA','detail_isolated':spec['detail'],
        'bytes':os.path.getsize(scene.render.filepath),'sha256':sha(scene.render.filepath)
    })

for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render = old_hide[obj.name]
scene.camera = target_camera
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1920,1080,100
scene.cycles.samples = 128
scene.render.filepath = os.path.join(OUT,'02_target_lane_final.png')
bpy.data.objects.remove(ground,do_unlink=True)
if ground_mesh.users == 0: bpy.data.meshes.remove(ground_mesh)
if ground_mat.users == 0: bpy.data.materials.remove(ground_mat)

# Export the complete station and the single white robot as separate GLB deliverables.
export_common = {
    'export_format':'GLB',
    'export_cameras':False,
    'export_lights':False,
    'export_materials':'EXPORT',
    'export_image_format':'AUTO',
    'export_texcoords':True,
    'export_normals':True,
    'export_tangents':True,
    'export_apply':True,
    'export_yup':True,
    'export_animations':False,
    'export_skins':False,
    'export_extras':True,
    'export_current_frame':True,
    'export_use_gltfpack':False,
    'export_draco_mesh_compression_enable':False,
    'use_active_scene':True,
    'use_renderable':False,
    'use_visible':False,
}
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.export_scene.gltf(filepath=FULL_GLB,use_selection=False,**export_common)

bpy.ops.object.select_all(action='DESELECT')
for obj in collection.objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = next(iter(collection.objects))
bpy.ops.export_scene.gltf(filepath=ROBOT_GLB,use_selection=True,**export_common)
bpy.ops.object.select_all(action='DESELECT')

full_glb_info = parse_glb(FULL_GLB)
robot_glb_info = parse_glb(ROBOT_GLB)
assert full_glb_info['nodes'] > 1000 and full_glb_info['meshes'] > 500
assert robot_glb_info['nodes'] >= 100 and robot_glb_info['meshes'] >= 100
full_sha = sha(FULL_GLB)
robot_sha = sha(ROBOT_GLB)

captions = {
 '01_station_overview_final.png':'Full station overview - all lanes, canopy, roads and toll islands',
 '02_target_lane_final.png':'Target lane - white robot and driver window interaction',
 '03_robot_front_final.png':'White robot front - PBR shell, screens, controls and beacon',
 '04_service_side_detail.png':'Service side detail - access door, blue LED and hardware',
 '05_marking_side_detail.png':'Marking side detail - grille, Chinese decal, reflector and arrow',
}
gallery = [
 ('../renders/T41_r13_final/01_station_overview_final.png','01_station_overview_final.png'),
 ('../renders/T41_r13_final/02_target_lane_final.png','02_target_lane_final.png'),
 ('../renders/T41_r13_final/03_robot_front_final.png','03_robot_front_final.png'),
 ('../renders/T41_r12_cycles/04_service_side_detail.png','04_service_side_detail.png'),
 ('../renders/T41_r12_cycles/05_marking_side_detail.png','05_marking_side_detail.png'),
]
html_doc = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>绥中港收费站三维模型</title>
<script type="module" src="https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js"></script>
<style>
*{box-sizing:border-box}body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 20px}h1{font-size:28px;margin:0 0 8px}
p{color:#bac5d0}.tabs{display:flex;gap:8px;flex-wrap:wrap;margin:18px 0}
button{background:#273342;color:#e8edf3;border:1px solid #526173;border-radius:7px;padding:9px 15px;cursor:pointer}
button.active{background:#315a78;border-color:#6da8d0}
model-viewer{width:100%;height:68vh;min-height:460px;background:linear-gradient(#202a36,#0b1016);border-radius:12px;border:1px solid #303a47}
.viewer{display:none}.viewer.active{display:block}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px;margin-top:20px}
figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}
img{display:block;width:100%;height:430px;object-fit:contain;background:#080a0d}
figcaption{padding:8px 2px;color:#c8d1dc}.note{color:#aeb9c5;font-size:13px}
code{overflow-wrap:anywhere}
@media(max-width:760px){model-viewer{height:55vh;min-height:360px}.grid{grid-template-columns:1fr}img{height:360px}}
</style></head><body><main>
<h1>绥中港收费站 · 三维模型交付</h1>
<p>完整收费站场景保留全部车道、收费岛、收费亭、道路和雨棚；白色自助缴费机器人按实物照片建模并完成PBR材质。可切换完整站点和单台机器人进行交互查看。</p>
<div class="tabs">
<button class="active" data-view="full">完整收费站</button>
<button data-view="robot">白色收费机器人</button>
</div>
<div id="full" class="viewer active"><model-viewer src="../exports/T41_suizhonggang_full_station_r13.glb" camera-controls auto-rotate shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral" interaction-prompt="auto"></model-viewer></div>
<div id="robot" class="viewer"><model-viewer src="../exports/T41_white_terminal_robot_r13.glb" camera-controls auto-rotate shadow-intensity="1" exposure="0.9" tone-mapping="aces" environment-image="neutral" interaction-prompt="auto"></model-viewer></div>
<p class="note">鼠标左键旋转，滚轮缩放，右键平移。三维交互组件从Google CDN加载，需要联网；GLB模型文件保存在本地exports目录。</p>
<h2>Cycles 渲染效果</h2><div class="grid">"""
for path,filename in gallery:
    html_doc += '<figure><img src="' + path + '" alt="' + captions[filename] + '"><figcaption>' + captions[filename] + '</figcaption></figure>'
html_doc += """</div>
<h2>模型文件</h2>
<ul>
<li>完整收费站：<code>exports/T41_suizhonggang_full_station_r13.glb</code> · """ + str(os.path.getsize(FULL_GLB)) + """ bytes</li>
<li>白色机器人：<code>exports/T41_white_terminal_robot_r13.glb</code> · """ + str(os.path.getsize(ROBOT_GLB)) + """ bytes</li>
</ul>
<p class="note">注意：机器人绝对尺寸仍缺少厂家尺寸图/现场实测，物理1:1尚未验收。该交付为当前几何、PBR材质和Cycles渲染检查版本。</p>
</main>
<script>
document.querySelectorAll('[data-view]').forEach(btn=>btn.addEventListener('click',()=>{
 document.querySelectorAll('[data-view]').forEach(x=>x.classList.toggle('active',x===btn));
 document.querySelectorAll('.viewer').forEach(x=>x.classList.toggle('active',x.id===btn.dataset.view));
}));
</script></body></html>"""
with open(HTML,'w',encoding='utf-8') as f:
    f.write(html_doc)

report = {
 'batch':'T41_R13_FINAL_RENDER_AND_GLB',
 'input_model':SRC,'input_sha256':EXPECTED_R12,'input_unchanged':sha(SRC)==EXPECTED_R12,
 'output_model':DST,'output_sha256':output_sha,'output_bytes':os.path.getsize(DST),
 'scene_objects':len(scene.objects),'target_objects':len(collection.objects),'target_meshes':sum(o.type=='MESH' for o in collection.objects),
 'render_rig_objects':len(rig.objects),'non_target_geometry_unchanged':True,
 'world':'Nishita procedural sky','gpu':'NVIDIA GeForce 940MX','compute_backend':'CUDA','denoiser':'OPENIMAGEDENOISE',
 'render_results':render_results,
 'full_station_glb':{'path':FULL_GLB,'bytes':os.path.getsize(FULL_GLB),'sha256':full_sha,**full_glb_info},
 'robot_glb':{'path':ROBOT_GLB,'bytes':os.path.getsize(ROBOT_GLB),'sha256':robot_sha,**robot_glb_info},
 'viewer_html':HTML,
 'physical_1to1_accepted':False,
 'limitations':[
  'GLB export preserves standard glTF PBR properties and image textures; Blender-only procedural micro-bump detail may not transfer as a baked normal map.',
  'Robot absolute dimensions remain photo-estimated; physical 1:1 acceptance requires manufacturer drawings or site measurements.',
  'The full station assets outside the robot retain their source material quality.'
 ]
}
with open(AUDIT,'w',encoding='utf-8') as f:
    json.dump(report,f,ensure_ascii=False,indent=2)

print('T41_R13_COMPLETE')
print(json.dumps(report,ensure_ascii=False))
print('HTML',HTML)
