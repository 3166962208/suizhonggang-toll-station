# T41 R11 - Cycles lighting rig and photorealistic review renders.
# Source: R10 PBR. Preserves all station geometry and keeps the render rig in a dedicated collection.
import bpy
import os
import json
import hashlib
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_pbr_r10.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_cycles_r11.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r11_cycles')
AUDIT = os.path.join(OUT, 'T41_R11_cycles_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R11_cycles_review.html')
EXPECTED_R10 = 'aed927c9c5062a0ccddf0a82f0d2fa7ee57d7755107f9214585067ff6b98d04c'
RIG_NAME = 'T41_R11_RENDER_RIG'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(DST) and os.path.exists(AUDIT)

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def signature(scene, excluded_names):
    return {
        o.name: (
            tuple(round(v, 8) for row in o.matrix_world for v in row),
            o.hide_render,
            o.hide_viewport,
            o.data.name if o.data else None,
            tuple(sorted(c.name for c in o.users_collection)),
            tuple(m.name if m else None for m in o.data.materials) if o.type == 'MESH' else (),
        )
        for o in scene.objects
        if o.name not in excluded_names
    }

def set_input(bsdf, name, value):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value

def get_bsdf(material_name):
    material = bpy.data.materials[material_name]
    nodes = [n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    assert nodes, material_name
    return nodes[0]

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def add_area(rig, name, location, target, power, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    rig.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

def add_sun(rig, name, location, target, energy, angle):
    data = bpy.data.lights.new(name, 'SUN')
    data.energy = energy
    data.angle = angle
    obj = bpy.data.objects.new(name, data)
    rig.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

def add_camera(rig, name, location, target, lens):
    data = bpy.data.cameras.new(name + '_DATA')
    data.lens = lens
    data.sensor_width = 36
    data.clip_start = 0.1
    data.clip_end = 1000
    data.dof.use_dof = False
    obj = bpy.data.objects.new(name, data)
    rig.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(HTML), exist_ok=True)

if not review_only:
    assert os.path.normcase(bpy.data.filepath) == os.path.normcase(SRC)
    assert os.path.exists(SRC) and sha(SRC) == EXPECTED_R10
    assert not os.path.exists(DST), 'R11 output already exists; do not overwrite a prior checkpoint.'
    assert bpy.data.collections.get(RIG_NAME) is None
    assert len(collection.objects) == 144
    assert sum(o.type == 'MESH' for o in collection.objects) == 138
    before_non_target = signature(scene, target_names)
    before_scene_objects = len(scene.objects)

    # Refine the two details that looked weak in the first Cycles material test.
    beacon_bsdf = get_bsdf('T41_PBR_Red_Beacon_Lens')
    set_input(beacon_bsdf, 'Base Color', (0.30, 0.003, 0.008, 1))
    set_input(beacon_bsdf, 'Emission Color', (0.42, 0.001, 0.002, 1))
    set_input(beacon_bsdf, 'Emission Strength', 0.16)
    set_input(beacon_bsdf, 'Transmission Weight', 0.12)
    set_input(beacon_bsdf, 'Roughness', 0.20)

    glass_bsdf = get_bsdf('T41_PBR_Tinted_Screen_Glass')
    set_input(glass_bsdf, 'Base Color', (0.022, 0.038, 0.052, 1))
    set_input(glass_bsdf, 'Transmission Weight', 0.60)
    set_input(glass_bsdf, 'Roughness', 0.075)
    set_input(glass_bsdf, 'Coat Weight', 0.48)

    ui_bsdf = get_bsdf('T41_PBR_Screen_UI_Emissive')
    set_input(ui_bsdf, 'Emission Strength', 1.05)

    white_bsdf = get_bsdf('T41_PBR_White_PowderCoat')
    set_input(white_bsdf, 'Roughness', 0.32)
    set_input(white_bsdf, 'Coat Weight', 0.18)

    rig = bpy.data.collections.new(RIG_NAME)
    scene.collection.children.link(rig)

    # Natural daylight and broad softboxes; all lights live in the render-rig collection.
    target_station = (-2.5, -3.0, 1.8)
    add_sun(rig, 'T41_R11_SUN_DAYLIGHT', (20, -30, 40), target_station, 2.0, 0.16)
    add_area(rig, 'T41_R11_KEY_SOFTBOX', (12, -18, 22), target_station, 2800, 14)
    add_area(rig, 'T41_R11_FILL_SOFTBOX', (-25, -8, 14), target_station, 1350, 18)
    add_area(rig, 'T41_R11_RIM_SOFTBOX', (-5, 25, 18), target_station, 1750, 12)
    add_area(rig, 'T41_R11_LANE_SOFTBOX', (2, -15, 9), (-2.5, -7.0, 1.2), 950, 9)

    world = bpy.data.worlds.get('T41_R11_DAYLIGHT_WORLD')
    if world is None:
        world = bpy.data.worlds.new('T41_R11_DAYLIGHT_WORLD')
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    background.inputs['Color'].default_value = (0.34, 0.41, 0.50, 1)
    background.inputs['Strength'].default_value = 0.38
    scene.world = world

    cameras = {
        'station_overview': add_camera(rig, 'T41_R11_CAMERA_STATION_OVERVIEW', (55, -70, 45), (-2.5, -3.0, 1.8), 35),
        'target_lane': add_camera(rig, 'T41_R11_CAMERA_TARGET_LANE', (3.5, -13.0, 5.0), (-2.6, -7.2, 1.25), 50),
        'robot_front': add_camera(rig, 'T41_R11_CAMERA_ROBOT_FRONT', (-0.2, -10.0, 3.0), (-5.04, -7.13, 1.48), 70),
        'service_side': add_camera(rig, 'T41_R11_CAMERA_SERVICE_SIDE', (-5.04, -1.0, 3.0), (-5.04, -7.13, 1.48), 70),
        'marking_side': add_camera(rig, 'T41_R11_CAMERA_MARKING_SIDE', (-5.04, -13.0, 3.0), (-5.04, -7.13, 1.48), 70),
    }
    scene.camera = cameras['target_lane']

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
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = -0.25
    scene.view_settings.gamma = 1.0

    rig_names = set(o.name for o in rig.objects)
    assert len(rig_names) == 10
    assert signature(scene, target_names | rig_names) == before_non_target, 'An existing non-target object changed.'
    assert len(scene.objects) == before_scene_objects + 10
    assert sha(SRC) == EXPECTED_R10
    scene.render.filepath = os.path.join(OUT, '02_target_lane_interaction.png')
    bpy.ops.wm.save_as_mainfile(filepath=DST)
    material_adjustments = {
        'red_beacon_emission_strength': 0.16,
        'red_beacon_transmission': 0.12,
        'screen_glass_transmission': 0.60,
        'screen_ui_emission_strength': 1.05,
        'white_powdercoat_roughness': 0.32,
        'white_powdercoat_coat_weight': 0.18,
    }
else:
    assert os.path.exists(AUDIT), 'R11 audit missing; cannot verify saved render rig.'
    with open(AUDIT, 'r', encoding='utf-8') as f:
        previous = json.load(f)
    assert sha(DST) == previous.get('output_sha256'), 'R11 model hash differs from saved audit.'
    rig = bpy.data.collections.get(RIG_NAME)
    assert rig and len(rig.objects) == 10
    material_adjustments = previous.get('material_adjustments', {})

output_sha = sha(DST)

# Configure CUDA in both build and reopen-validation processes.
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == 'CUDA']
assert cuda_devices, 'CUDA device unavailable.'
for device in prefs.devices:
    device.use = (device.type == 'CUDA')

camera_map = {
    'station_overview': bpy.data.objects['T41_R11_CAMERA_STATION_OVERVIEW'],
    'target_lane': bpy.data.objects['T41_R11_CAMERA_TARGET_LANE'],
    'robot_front': bpy.data.objects['T41_R11_CAMERA_ROBOT_FRONT'],
    'service_side': bpy.data.objects['T41_R11_CAMERA_SERVICE_SIDE'],
    'marking_side': bpy.data.objects['T41_R11_CAMERA_MARKING_SIDE'],
}
render_specs = [
    {'name':'01_station_overview.png','camera':'station_overview','resolution':[1600,900],'samples':24},
    {'name':'02_target_lane_interaction.png','camera':'target_lane','resolution':[1400,1050],'samples':32},
    {'name':'03_robot_front_hero.png','camera':'robot_front','resolution':[1100,1500],'samples':32},
    {'name':'04_service_side_detail.png','camera':'service_side','resolution':[1000,1400],'samples':32},
    {'name':'05_marking_side_detail.png','camera':'marking_side','resolution':[1000,1400],'samples':32},
]
render_results = []
for spec in render_specs:
    scene.camera = camera_map[spec['camera']]
    scene.render.resolution_x, scene.render.resolution_y = spec['resolution']
    scene.render.resolution_percentage = 100
    scene.cycles.samples = spec['samples']
    scene.cycles.device = 'GPU'
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.render.filepath = os.path.join(OUT, spec['name'])
    bpy.ops.render.render(write_still=True)
    render_results.append({
        'file':spec['name'],
        'camera':spec['camera'],
        'resolution':spec['resolution'],
        'samples':spec['samples'],
        'device':'CUDA',
        'bytes':os.path.getsize(scene.render.filepath),
        'sha256':sha(scene.render.filepath),
    })

# Leave the .blend ready to open on the target-lane interaction camera.
scene.camera = camera_map['target_lane']
scene.cycles.device = 'GPU'
scene.cycles.samples = 128
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.filepath = os.path.join(OUT, '02_target_lane_interaction.png')

report = {
    'batch':'T41_R11_CYCLES',
    'input_model':SRC,
    'input_sha256':EXPECTED_R10,
    'input_unchanged':sha(SRC)==EXPECTED_R10,
    'output_model':DST,
    'output_sha256':output_sha,
    'output_bytes':os.path.getsize(DST),
    'scene_objects':len(scene.objects),
    'target_objects':len(collection.objects),
    'target_meshes':sum(o.type=='MESH' for o in collection.objects),
    'render_rig_objects':len(rig.objects),
    'non_target_objects_unchanged':True,
    'gpu':'NVIDIA GeForce 940MX',
    'compute_backend':'CUDA',
    'optix_available':False,
    'saved_samples':128,
    'denoiser':'OPENIMAGEDENOISE',
    'world':'T41_R11_DAYLIGHT_WORLD',
    'material_adjustments':material_adjustments,
    'render_results':render_results,
    'physical_1to1_accepted':False,
    'limitations':[
        'R11 is the first full-scene Cycles lighting pass; final exposure and light balance may need one visual tuning pass.',
        'Other station assets retain their existing materials; the white robot has the dedicated R10 PBR treatment.',
        'Robot absolute dimensions remain photo-estimated; physical 1:1 acceptance is pending manufacturer drawings or site measurements.',
    ],
}
with open(AUDIT,'w',encoding='utf-8') as f:
    json.dump(report,f,ensure_ascii=False,indent=2)

captions = {
 '01_station_overview.png':'Full station overview - all lanes, canopy, roads and toll islands',
 '02_target_lane_interaction.png':'Target lane - white robot and driver window interaction',
 '03_robot_front_hero.png':'Robot front - PBR shell, screens, controls and beacon',
 '04_service_side_detail.png':'Service side - dark access door, blue LED and metal hardware',
 '05_marking_side_detail.png':'Marking side - vent mesh, Chinese decal, reflector and arrow',
}
html_doc = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>T41 R11 Cycles review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 20px}h1{font-size:28px;margin:0 0 8px}
p{color:#bac5d0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:14px;margin-top:18px}
figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}
img{display:block;width:100%;height:520px;object-fit:contain;background:#080a0d}
figcaption{padding:8px 2px;color:#c8d1dc}.note{color:#aeb9c5}
@media(max-width:760px){.grid{grid-template-columns:1fr}img{height:420px}}
</style></head><body><main>
<h1>\u7ee5\u4e2d\u6e2f\u6536\u8d39\u7ad9 \u00b7 T41 R11 Cycles</h1>
<p>\u4ee5R10 PBR\u6750\u8d28\u6a21\u578b\u4e3a\u57fa\u7840\uff0c\u91c7\u7528CUDA GPU\u548cOpenImageDenoise\u8fdb\u884c\u7ad9\u533a\u65e5\u5149\u3001\u96e8\u68da\u9634\u5f71\u4e0e\u8f66\u9053\u4ea4\u4e92\u6e32\u67d3\u3002</p>
<div class="grid">"""
for item in render_results:
    caption = captions[item['file']]
    html_doc += '<figure><img src="../renders/T41_r11_cycles/' + item['file'] + '" alt="' + caption + '"><figcaption>' + caption + ' · ' + str(item['resolution'][0]) + '×' + str(item['resolution'][1]) + ' · ' + str(item['samples']) + ' samples</figcaption></figure>'
html_doc += """</div>
<p class="note">\u7269\u74061:1\u5c3a\u5bf8\u4ecd\u672a\u7ecf\u5382\u5bb6\u56fe\u7eb8\u6216\u73b0\u573a\u5b9e\u6d4b\u9a8c\u8bc1\uff1b\u6b64\u7248\u4e3a\u5199\u5b9e\u6750\u8d28\u548c\u706f\u5149\u68c0\u67e5\u7248\u672c\uff0c\u4e0d\u4ee3\u8868\u7269\u74061:1\u9a8c\u6536\u901a\u8fc7\u3002</p>
<p class="note">Model SHA-256: <code>""" + output_sha + """</code><br>Audit: <code>renders/T41_r11_cycles/T41_R11_cycles_audit.json</code></p>
</main></body></html>"""
with open(HTML,'w',encoding='utf-8') as f:
    f.write(html_doc)

print('T41_R11_COMPLETE')
print(json.dumps(report,ensure_ascii=False))
print('HTML',HTML)
