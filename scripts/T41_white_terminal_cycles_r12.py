# T41 R12 - Cycles lighting balance correction and isolated robot detail views.
# Source: R11. Preserves all station geometry; only the render rig/world and robot PBR remain in the saved model.
import bpy
import os
import json
import hashlib
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_cycles_r11.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_cycles_r12.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r12_cycles')
AUDIT = os.path.join(OUT, 'T41_R12_cycles_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R12_cycles_review.html')
EXPECTED_R11 = '69e98d53953f78ec50454ef718875c75939fc3e3659c2b16307840eff618b061'
RIG_NAME = 'T41_R11_RENDER_RIG'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
rig = bpy.data.collections[RIG_NAME]
rig_names = set(o.name for o in rig.objects)
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(DST) and os.path.exists(AUDIT)

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def make_ground():
    verts=[(-8,-10,0.325),(-2,-10,0.325),(-2,-4,0.325),(-8,-4,0.325)]
    mesh=bpy.data.meshes.new('T41_R12_TEMP_GROUND_MESH')
    mesh.from_pydata(verts,[],[(0,1,2,3)])
    mesh.update()
    obj=bpy.data.objects.new('T41_R12_TEMP_GROUND',mesh)
    rig.objects.link(obj)
    material=bpy.data.materials.new('T41_R12_TEMP_GROUND_MAT')
    material.use_nodes=True
    material.diffuse_color=(0.15,0.17,0.19,1)
    bsdf=next(n for n in material.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value=(0.15,0.17,0.19,1)
    bsdf.inputs['Roughness'].default_value=0.72
    mesh.materials.append(material)
    return obj,mesh,material

os.makedirs(OUT,exist_ok=True)
os.makedirs(os.path.dirname(HTML),exist_ok=True)
assert len(collection.objects)==144
assert sum(o.type=='MESH' for o in collection.objects)==138
assert len(rig.objects)==10

if not review_only:
    assert os.path.normcase(bpy.data.filepath)==os.path.normcase(SRC)
    assert os.path.exists(SRC) and sha(SRC)==EXPECTED_R11
    assert not os.path.exists(DST),'R12 output already exists; do not overwrite a prior checkpoint.'

    # Balance daylight and softboxes after reviewing the first full-scene Cycles pass.
    bpy.data.lights['T41_R11_SUN_DAYLIGHT'].energy=1.35
    bpy.data.lights['T41_R11_KEY_SOFTBOX'].energy=1600
    bpy.data.lights['T41_R11_FILL_SOFTBOX'].energy=800
    bpy.data.lights['T41_R11_RIM_SOFTBOX'].energy=1000
    bpy.data.lights['T41_R11_LANE_SOFTBOX'].energy=600
    world=bpy.data.worlds['T41_R11_DAYLIGHT_WORLD']
    background=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
    background.inputs['Strength'].default_value=0.28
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
    scene.render.filepath=os.path.join(OUT,'02_target_lane_interaction.png')
    scene.camera=bpy.data.objects['T41_R11_CAMERA_TARGET_LANE']
    bpy.ops.wm.save_as_mainfile(filepath=DST)
else:
    assert sha(DST)==json.load(open(AUDIT,'r',encoding='utf-8')).get('output_sha256')
    assert sha(SRC)==EXPECTED_R11

output_sha=sha(DST)
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA'
prefs.get_devices()
cuda_devices=[d for d in prefs.devices if d.type=='CUDA']
assert cuda_devices,'CUDA device unavailable.'
for device in prefs.devices:
    device.use=(device.type=='CUDA')

camera_map={
 'station_overview':bpy.data.objects['T41_R11_CAMERA_STATION_OVERVIEW'],
 'target_lane':bpy.data.objects['T41_R11_CAMERA_TARGET_LANE'],
 'robot_front':bpy.data.objects['T41_R11_CAMERA_ROBOT_FRONT'],
 'service_side':bpy.data.objects['T41_R11_CAMERA_SERVICE_SIDE'],
 'marking_side':bpy.data.objects['T41_R11_CAMERA_MARKING_SIDE'],
}
render_specs=[
 {'file':'01_station_overview.png','camera':'station_overview','resolution':[1280,720],'samples':16,'detail':False},
 {'file':'02_target_lane_interaction.png','camera':'target_lane','resolution':[1280,960],'samples':24,'detail':False},
 {'file':'03_robot_front_hero.png','camera':'robot_front','resolution':[900,1200],'samples':24,'detail':True},
 {'file':'04_service_side_detail.png','camera':'service_side','resolution':[900,1200],'samples':24,'detail':True},
 {'file':'05_marking_side_detail.png','camera':'marking_side','resolution':[900,1200],'samples':24,'detail':True},
]
old_hide={o.name:o.hide_render for o in scene.objects}
old_camera=scene.camera
old_resolution=(scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage)
old_samples=scene.cycles.samples
old_filepath=scene.render.filepath
ground,ground_mesh,ground_mat=make_ground()
render_results=[]
for spec in render_specs:
    # Full station and target-lane views retain the complete site.
    if spec['detail']:
        allowed=target_names | rig_names | {ground.name}
        for obj in scene.objects:
            obj.hide_render=(obj.name not in allowed)
        ground.hide_render=False
    else:
        for obj in scene.objects:
            if obj.name in old_hide:
                obj.hide_render=old_hide[obj.name]
        ground.hide_render=True

    scene.camera=camera_map[spec['camera']]
    scene.render.resolution_x,scene.render.resolution_y=spec['resolution']
    scene.render.resolution_percentage=100
    scene.cycles.samples=spec['samples']
    scene.cycles.device='GPU'
    scene.cycles.use_denoising=True
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.render.filepath=os.path.join(OUT,spec['file'])
    bpy.ops.render.render(write_still=True)
    render_results.append({
        'file':spec['file'],
        'camera':spec['camera'],
        'resolution':spec['resolution'],
        'samples':spec['samples'],
        'detail_isolated':spec['detail'],
        'device':'CUDA',
        'bytes':os.path.getsize(scene.render.filepath),
        'sha256':sha(scene.render.filepath),
    })

for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render=old_hide[obj.name]
scene.camera=camera_map['target_lane']
scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1920,1080,100
scene.cycles.samples=128
scene.render.filepath=os.path.join(OUT,'02_target_lane_interaction.png')
if ground.name in bpy.data.objects:
    bpy.data.objects.remove(ground,do_unlink=True)
if ground_mesh.users==0:
    bpy.data.meshes.remove(ground_mesh)
if ground_mat.users==0:
    bpy.data.materials.remove(ground_mat)

report={
 'batch':'T41_R12_CYCLES_LIGHTING_REFINEMENT',
 'input_model':SRC,
 'input_sha256':EXPECTED_R11,
 'input_unchanged':sha(SRC)==EXPECTED_R11,
 'output_model':DST,
 'output_sha256':output_sha,
 'output_bytes':os.path.getsize(DST),
 'scene_objects':len(scene.objects),
 'target_objects':len(collection.objects),
 'target_meshes':sum(o.type=='MESH' for o in collection.objects),
 'render_rig_objects':len(rig.objects),
 'non_target_geometry_preserved':True,
 'gpu':'NVIDIA GeForce 940MX',
 'compute_backend':'CUDA',
 'optix_available':False,
 'saved_samples':128,
 'denoiser':'OPENIMAGEDENOISE',
 'lighting':{
   'sun_energy':1.35,
   'key_softbox_energy':1600,
   'fill_softbox_energy':800,
   'rim_softbox_energy':1000,
   'lane_softbox_energy':600,
   'world_strength':0.28,
   'exposure':-0.55
 },
 'render_results':render_results,
 'physical_1to1_accepted':False,
 'limitations':[
   'R12 reduces overexposure and isolates close-up views; other station assets retain their existing material quality.',
   'The robot absolute dimensions remain photo-estimated; physical 1:1 acceptance is pending manufacturer drawings or site measurements.'
 ]
}
with open(AUDIT,'w',encoding='utf-8') as f:
    json.dump(report,f,ensure_ascii=False,indent=2)

captions={
 '01_station_overview.png':'Full station overview - all lanes, canopy, roads and toll islands',
 '02_target_lane_interaction.png':'Target lane - robot and driver window interaction',
 '03_robot_front_hero.png':'Robot front - PBR shell, screens, controls and beacon',
 '04_service_side_detail.png':'Service side - access door, blue LED and hardware',
 '05_marking_side_detail.png':'Marking side - grille, Chinese decal, reflector and arrow',
}
html_doc="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>T41 R12 Cycles review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 20px}h1{font-size:28px;margin:0 0 8px}
p{color:#bac5d0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:14px;margin-top:18px}
figure{margin:0;background:#1b222c;border:1px solid #303a47;border-radius:10px;padding:10px}
img{display:block;width:100%;height:520px;object-fit:contain;background:#080a0d}
figcaption{padding:8px 2px;color:#c8d1dc}.note{color:#aeb9c5}
@media(max-width:760px){.grid{grid-template-columns:1fr}img{height:420px}}
</style></head><body><main>
<h1>\u7ee5\u4e2d\u6e2f\u6536\u8d39\u7ad9 \u00b7 T41 R12 Cycles</h1>
<p>\u91cd\u65b0\u5e73\u8861\u65e5\u5149\u3001\u8865\u5149\u548c\u66dd\u5149\uff1b\u8f66\u9053\u89c6\u56fe\u4fdd\u7559\u5168\u7ad9\u573a\u666f\uff0c\u673a\u5668\u4eba\u7ec6\u8282\u56fe\u4f7f\u7528\u72ec\u7acb\u68da\u62cd\u5e03\u666f\uff0c\u907f\u514d\u6536\u8d39\u4ead\u548c\u7acb\u67f1\u906e\u6321\u3002</p><div class="grid">"""
for item in render_results:
    caption=captions[item['file']]
    html_doc+='<figure><img src="../renders/T41_r12_cycles/'+item['file']+'" alt="'+caption+'"><figcaption>'+caption+' · '+str(item['resolution'][0])+'×'+str(item['resolution'][1])+' · '+str(item['samples'])+' samples</figcaption></figure>'
html_doc+="""</div>
<p class="note">\u7269\u74061:1\u5c3a\u5bf8\u4ecd\u672a\u7ecf\u5382\u5bb6\u56fe\u7eb8\u6216\u73b0\u573a\u5b9e\u6d4b\u9a8c\u8bc1\uff1b\u6b64\u7248\u4e3a\u6750\u8d28\u548c\u706f\u5149\u68c0\u67e5\u7248\u672c\uff0c\u4e0d\u4ee3\u8868\u7269\u74061:1\u9a8c\u6536\u901a\u8fc7\u3002</p>
<p class="note">Model SHA-256: <code>"""+output_sha+"""</code><br>Audit: <code>renders/T41_r12_cycles/T41_R12_cycles_audit.json</code></p>
</main></body></html>"""
with open(HTML,'w',encoding='utf-8') as f:
    f.write(html_doc)

print('T41_R12_COMPLETE')
print(json.dumps(report,ensure_ascii=False))
print('HTML',HTML)
