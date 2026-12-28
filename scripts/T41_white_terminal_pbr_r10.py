# T41 R10 - PBR material pass for the white toll-payment robot only.
# Source: R8. Existing UI/brand images are preserved; non-target station objects are untouched.
import bpy
import os
import json
import hashlib
import bmesh
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r8.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_pbr_r10.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r10_material_test')
AUDIT = os.path.join(OUT, 'T41_R10_material_audit.json')
EXPECTED_R8 = '1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109'
N = 'T41_PBR_'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(DST)

def principled(material):
    assert material.use_nodes and material.node_tree
    nodes = [n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    assert nodes, material.name
    return nodes[0]

def set_value(bsdf, name, value):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = value

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def signature(scene, target_names):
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
        if o.name not in target_names
    }

os.makedirs(OUT, exist_ok=True)

if not review_only:
    assert os.path.normcase(bpy.data.filepath) == os.path.normcase(SRC)
    assert os.path.exists(SRC) and sha(SRC) == EXPECTED_R8
    assert not os.path.exists(DST), 'R10 output already exists; do not overwrite a prior checkpoint.'
    assert len(collection.objects) == 144
    assert sum(o.type == 'MESH' for o in collection.objects) == 138
    before_scene_objects = len(scene.objects)
    before_non_target = signature(scene, target_names)

    def principled(material):
        assert material.use_nodes and material.node_tree
        nodes = [n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        assert nodes, material.name
        return nodes[0]

    def set_value(bsdf, name, value):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value

    def clone_material(source_name, new_name, base=None, metallic=None, roughness=None,
                       coat=None, coat_roughness=None, transmission=None, ior=None,
                       emission=None, emission_strength=None, anisotropic=None):
        source = bpy.data.materials.get(source_name)
        assert source, source_name
        material = source.copy()
        material.name = new_name
        material.use_nodes = True
        bsdf = principled(material)
        if base is not None:
            set_value(bsdf, 'Base Color', (*base, 1.0))
            material.diffuse_color = (*base, 1.0)
        if metallic is not None: set_value(bsdf, 'Metallic', metallic)
        if roughness is not None: set_value(bsdf, 'Roughness', roughness)
        if coat is not None: set_value(bsdf, 'Coat Weight', coat)
        if coat_roughness is not None: set_value(bsdf, 'Coat Roughness', coat_roughness)
        if transmission is not None: set_value(bsdf, 'Transmission Weight', transmission)
        if ior is not None: set_value(bsdf, 'IOR', ior)
        if emission is not None: set_value(bsdf, 'Emission Color', (*emission, 1.0))
        if emission_strength is not None: set_value(bsdf, 'Emission Strength', emission_strength)
        if anisotropic is not None: set_value(bsdf, 'Anisotropic IOR Level', anisotropic)
        return material

    def assign_source(source_name, material):
        changed = 0
        for obj in collection.objects:
            if obj.type != 'MESH':
                continue
            for index, current in enumerate(obj.data.materials):
                if current and current.name == source_name:
                    obj.data.materials[index] = material
                    changed += 1
        return changed

    def assign_object(object_name, material):
        obj = bpy.data.objects[object_name]
        assert obj.name in collection.objects
        if obj.type == 'MESH':
            if len(obj.data.materials):
                obj.data.materials[0] = material
            else:
                obj.data.materials.append(material)
        return obj

    def add_micro_bump(material, scale, strength, distance):
        nodes = material.node_tree.nodes
        links = material.node_tree.links
        bsdf = principled(material)
        noise = nodes.new('ShaderNodeTexNoise')
        noise.name = material.name + '_microtexture'
        noise.inputs['Scale'].default_value = scale
        noise.inputs['Detail'].default_value = 2.0
        noise.inputs['Roughness'].default_value = 0.62
        bump = nodes.new('ShaderNodeBump')
        bump.name = material.name + '_microbump'
        bump.inputs['Strength'].default_value = strength
        bump.inputs['Distance'].default_value = distance
        links.new(noise.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    # White powder-coated metal shell: subtle orange-peel microtexture, not a plastic gloss.
    white_shell = clone_material(
        'white_shell', N + 'White_PowderCoat',
        base=(0.82, 0.85, 0.84), metallic=0.28, roughness=0.29,
        coat=0.22, coat_roughness=0.26, ior=1.46
    )
    add_micro_bump(white_shell, 280.0, 0.055, 0.00055)
    assign_source('white_shell', white_shell)

    white_polymer = clone_material(
        'white_highlight', N + 'White_Polymer',
        base=(0.91, 0.925, 0.91), metallic=0.08, roughness=0.34,
        coat=0.16, coat_roughness=0.30, ior=1.46
    )
    assign_source('white_highlight', white_polymer)

    graphite_fascia = clone_material(
        'white_panel', N + 'Graphite_Fascia',
        base=(0.055, 0.071, 0.086), metallic=0.24, roughness=0.31,
        coat=0.20, coat_roughness=0.24, ior=1.48
    )
    assign_object('T41_R5_front_fascia', graphite_fascia)

    graphite_side = clone_material(
        'T41_graphite_side_panel', N + 'Graphite_SidePanel',
        base=(0.045, 0.060, 0.074), metallic=0.22, roughness=0.34,
        coat=0.16, coat_roughness=0.28
    )
    assign_source('T41_graphite_side_panel', graphite_side)

    white_insert = clone_material(
        'white_highlight', N + 'White_Sensor_Insert',
        base=(0.84, 0.87, 0.86), metallic=0.12, roughness=0.31,
        coat=0.12, coat_roughness=0.28
    )
    assign_object('T41_R5_marking_lower_inset', white_insert)

    # Brushed aluminum families for frames, hinges, fasteners and handles.
    silver = clone_material(
        'silver', N + 'Brushed_Aluminum',
        base=(0.56, 0.60, 0.63), metallic=0.88, roughness=0.25,
        coat=0.10, coat_roughness=0.22, anisotropic=0.32
    )
    assign_source('silver', silver)

    silver_light = clone_material(
        'silver_light', N + 'Bright_Aluminum',
        base=(0.76, 0.79, 0.81), metallic=0.90, roughness=0.22,
        coat=0.12, coat_roughness=0.20, anisotropic=0.28
    )
    assign_source('silver_light', silver_light)

    silver_dark = clone_material(
        'silver_dark', N + 'Dark_Anodized_Aluminum',
        base=(0.25, 0.30, 0.33), metallic=0.76, roughness=0.29,
        coat=0.10, coat_roughness=0.24, anisotropic=0.20
    )
    assign_source('silver_dark', silver_dark)

    black_polymer = clone_material(
        'black', N + 'Black_Polymer',
        base=(0.014, 0.020, 0.027), metallic=0.05, roughness=0.40,
        coat=0.08, coat_roughness=0.35
    )
    assign_source('black', black_polymer)

    rubber = clone_material(
        'black', N + 'Base_Rubber',
        base=(0.018, 0.022, 0.027), metallic=0.0, roughness=0.78
    )
    add_micro_bump(rubber, 150.0, 0.12, 0.0012)
    assign_object('T41_WHITE_01_black_base', rubber)

    slot_black = clone_material(
        'slot_black', N + 'Deep_Slot_Black',
        base=(0.006, 0.009, 0.013), metallic=0.01, roughness=0.48
    )
    assign_source('slot_black', slot_black)

    bezel = clone_material(
        'screen_bezel', N + 'Screen_Bezel',
        base=(0.020, 0.032, 0.044), metallic=0.30, roughness=0.24,
        coat=0.28, coat_roughness=0.18
    )
    assign_source('screen_bezel', bezel)

    screen_glass = clone_material(
        'screen_glass', N + 'Tinted_Screen_Glass',
        base=(0.012, 0.026, 0.040), metallic=0.10, roughness=0.09,
        coat=0.55, coat_roughness=0.075, transmission=0.42, ior=1.48
    )
    assign_source('screen_glass', screen_glass)
    assign_object('T41_R7_marking_sensor_glass', screen_glass)

    # Separate the blue service LED from the small blue brand marks.
    blue_led = clone_material(
        'blue_led', N + 'Blue_LED_Emissive',
        base=(0.010, 0.060, 0.78), metallic=0.04, roughness=0.18,
        coat=0.22, coat_roughness=0.12,
        emission=(0.012, 0.075, 1.0), emission_strength=2.2
    )
    assign_object('T41_R5_service_blue_strip', blue_led)

    # The top beacon is translucent red; the side reflector remains reflective and non-emissive.
    beacon = clone_material(
        'red', N + 'Red_Beacon_Lens',
        base=(0.42, 0.012, 0.020), metallic=0.04, roughness=0.18,
        coat=0.42, coat_roughness=0.12, transmission=0.22, ior=1.48,
        emission=(0.65, 0.004, 0.008), emission_strength=0.35
    )
    assign_object('T41_R4_round_red_beacon', beacon)

    reflector = clone_material(
        'red', N + 'Red_Reflector',
        base=(0.48, 0.018, 0.026), metallic=0.28, roughness=0.22,
        coat=0.30, coat_roughness=0.16
    )
    assign_object('T41_R5_marking_red_reflector', reflector)

    yellow = clone_material(
        'yellow', N + 'Safety_Yellow_Polymer',
        base=(0.95, 0.62, 0.055), metallic=0.04, roughness=0.30,
        coat=0.12, coat_roughness=0.24
    )
    assign_source('yellow', yellow)

    # Preserve the supplied screen image and make the pixels softly self-lit.
    screen_ui = clone_material(
        'T40_screen_ui', N + 'Screen_UI_Emissive',
        metallic=0.0, roughness=0.14, coat=0.22, coat_roughness=0.12
    )
    ui_nodes = [n for n in screen_ui.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
    ui_bsdf = principled(screen_ui)
    if ui_nodes and 'Emission Color' in ui_bsdf.inputs:
        screen_ui.node_tree.links.new(ui_nodes[0].outputs['Color'], ui_bsdf.inputs['Emission Color'])
        set_value(ui_bsdf, 'Emission Strength', 0.62)
    assign_source('T40_screen_ui', screen_ui)

    # Preserve all printed decals/labels/QR textures; only give them realistic printed-surface roughness.
    decal_sources = [
        'T40_WHITE_01_front_brand_text_texture',
        'T40_WHITE_01_lower_workstation_etc_label_texture',
        'T40_WHITE_01_lower_workstation_help_text_texture',
        'T40_WHITE_01_lower_workstation_qr_footer_texture',
        'T40_WHITE_01_lower_workstation_qr_title_texture',
        'T40_WHITE_01_upper_workstation_etc_label_texture',
        'T40_WHITE_01_upper_workstation_help_text_texture',
        'T40_WHITE_01_upper_workstation_qr_footer_texture',
        'T40_WHITE_01_upper_workstation_qr_title_texture',
        'T40_qr_3',
        'T40_qr_7',
        'T40_white_side_marking',
        'T41_R3_brand_decal_material',
    ]
    decal_assignments = {}
    for source_name in decal_sources:
        source = bpy.data.materials.get(source_name)
        if not source:
            continue
        new_name = N + 'Decal_' + source_name.replace('T40_', '').replace('T41_R3_', '')
        decal = source.copy()
        decal.name = new_name
        decal.use_nodes = True
        bsdf = principled(decal)
        set_value(bsdf, 'Metallic', 0.0)
        set_value(bsdf, 'Roughness', 0.56 if source_name != 'T40_white_side_marking' else 0.62)
        set_value(bsdf, 'Coat Weight', 0.06)
        decal_assignments[source_name] = decal
        assign_source(source_name, decal)

    # Put the screen image planes just behind the new glass layer so the glass catches reflections.
    def translate_mesh_world(obj, delta):
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        matrix = obj.matrix_world.copy()
        inverse = matrix.inverted()
        for vertex in obj.data.vertices:
            vertex.co = inverse @ (matrix @ vertex.co + delta)
        obj.data.update()

    for side in ('upper', 'lower'):
        translate_mesh_world(bpy.data.objects['T41_WHITE_01_' + side + '_screen_ui'], Vector((-0.008, 0, 0)))

    # Save the material checkpoint with Cycles configured for the available CUDA device.
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'
    prefs.get_devices()
    cuda_devices = [d for d in prefs.devices if d.type == 'CUDA']
    assert cuda_devices, 'CUDA device was not enumerated.'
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

    after_non_target = signature(scene, target_names)
    assert after_non_target == before_non_target, 'A non-target scene object or material slot changed.'
    assert len(scene.objects) == before_scene_objects
    assert sha(SRC) == EXPECTED_R8
    bpy.ops.wm.save_as_mainfile(filepath=DST)
    material_changes = {
        'white_shell': white_shell.name,
        'white_polymer': white_polymer.name,
        'graphite_fascia': graphite_fascia.name,
        'graphite_side': graphite_side.name,
        'white_sensor_insert': white_insert.name,
        'brushed_aluminum': silver.name,
        'bright_aluminum': silver_light.name,
        'dark_anodized_aluminum': silver_dark.name,
        'black_polymer': black_polymer.name,
        'base_rubber': rubber.name,
        'screen_bezel': bezel.name,
        'screen_glass': screen_glass.name,
        'blue_led': blue_led.name,
        'red_beacon': beacon.name,
        'red_reflector': reflector.name,
        'screen_ui': screen_ui.name,
        'decal_materials': {k:v.name for k,v in decal_assignments.items()},
        'screen_ui_planes_shifted_behind_glass_m': 0.008,
        'cycles_device': 'CUDA',
        'cycles_samples': 128,
        'denoiser': 'OPENIMAGEDENOISE',
    }
else:
    assert os.path.exists(AUDIT), 'R10 audit missing.'
    with open(AUDIT, 'r', encoding='utf-8') as f:
        previous = json.load(f)
    assert sha(DST) == previous.get('output_sha256')
    assert sha(SRC) == EXPECTED_R8
    material_changes = previous.get('material_changes', {})

output_sha = sha(DST)

# Configure the available CUDA device for both the build and reopen-validation runs.
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'CUDA'
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == 'CUDA']
assert cuda_devices, 'CUDA device was not enumerated.'
for device in prefs.devices:
    device.use = (device.type == 'CUDA')

# Temporary isolated studio material tests. Camera, lights and ground are not saved.
old_camera = scene.camera
old_world = scene.world
old_engine = scene.render.engine
old_hide = {o.name: o.hide_render for o in scene.objects}
old_resolution = (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage)
old_samples = scene.cycles.samples
old_device = scene.cycles.device
old_view = (scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure, scene.view_settings.gamma)
tmp = bpy.data.collections.new('T41_R10_TEMP')
scene.collection.children.link(tmp)

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

def add_area(name, location, target, power, size):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    tmp.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

target = Vector((-5.04, -7.13, 1.48))
cam_data = bpy.data.cameras.new('T41_R10_TEST_CAMERA')
camera = bpy.data.objects.new('T41_R10_TEST_CAMERA', cam_data)
tmp.objects.link(camera)
cam_data.lens = 65
cam_data.sensor_width = 36
scene.camera = camera

# Neutral studio floor just below the existing robot plinth.
ground_mesh = bpy.data.meshes.new('T41_R10_STUDIO_GROUND_MESH')
ground_mesh.from_pydata([(-9,-12,0.325),( -1,-12,0.325),(-1,-3,0.325),(-9,-3,0.325)], [], [(0,1,2,3)])
ground_mesh.update()
ground = bpy.data.objects.new('T41_R10_STUDIO_GROUND', ground_mesh)
tmp.objects.link(ground)
ground_mat = bpy.data.materials.new('T41_R10_Studio_Ground_MAT')
ground_mat.diffuse_color = (0.15,0.17,0.19,1)
ground_mat.use_nodes = True
gbsdf = principled(ground_mat)
set_value(gbsdf,'Base Color',(0.15,0.17,0.19,1))
set_value(gbsdf,'Roughness',0.72)
ground.data.materials.append(ground_mat)

add_area('T41_R10_KEY',(0.0,-5.5,5.6),target,1500,3.8)
add_area('T41_R10_FILL',(-8.0,-5.5,3.4),target,900,4.2)
add_area('T41_R10_RIM',(-5.0,-12.0,4.6),target,1250,2.8)
add_area('T41_R10_TOP',(-3.4,-6.5,6.5),target,650,3.0)

world = bpy.data.worlds.new('T41_R10_STUDIO_WORLD')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.18,0.20,0.22,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.28
scene.world = world

for obj in scene.objects:
    if obj.name in target_names:
        obj.hide_render = False
    elif obj.name not in {o.name for o in tmp.objects}:
        obj.hide_render = True
for obj in collection.objects:
    obj.hide_render = False

scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
scene.render.resolution_percentage = 100
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1

render_results = []
views = [
    ('01_front_pbr_test.png', (-0.2,-10.0,3.0)),
    ('02_service_pbr_test.png', (-5.04,-1.0,3.0)),
]
try:
    for filename, location in views:
        camera.location = location
        aim(camera, target)
        scene.render.filepath = os.path.join(OUT, filename)
        bpy.ops.render.render(write_still=True)
        render_results.append({'file':filename,'bytes':os.path.getsize(scene.render.filepath),'sha256':sha(scene.render.filepath),'device':'CUDA'})
except Exception as exc:
    # CUDA is tested on this workstation; retain a CPU fallback for driver/runtime instability.
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 32
    render_results = []
    for filename, location in views:
        camera.location = location
        aim(camera, target)
        scene.render.filepath = os.path.join(OUT, filename)
        bpy.ops.render.render(write_still=True)
        render_results.append({'file':filename,'bytes':os.path.getsize(scene.render.filepath),'sha256':sha(scene.render.filepath),'device':'CPU_FALLBACK','gpu_error':str(exc)})

scene.camera = old_camera
scene.world = old_world
scene.render.engine = old_engine
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = old_resolution
scene.cycles.samples = old_samples
scene.cycles.device = old_device
scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure, scene.view_settings.gamma = old_view
for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render = old_hide[obj.name]
for obj in list(tmp.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.collections.remove(tmp)
if ground_mat.users == 0:
    bpy.data.materials.remove(ground_mat)
if world.users == 0:
    bpy.data.worlds.remove(world)

report = {
    'batch':'T41_R10_PBR',
    'input_model':SRC,
    'input_sha256':EXPECTED_R8,
    'input_unchanged':sha(SRC)==EXPECTED_R8,
    'output_model':DST,
    'output_sha256':output_sha,
    'output_bytes':os.path.getsize(DST),
    'scene_objects':len(scene.objects),
    'target_objects':len(collection.objects),
    'target_meshes':sum(o.type=='MESH' for o in collection.objects),
    'non_target_objects_unchanged':True,
    'material_changes':material_changes,
    'cycles_device_test':'CUDA render succeeded in isolated 64x64 test before this batch; OptiX unavailable due outdated driver.',
    'render_results':render_results,
    'physical_1to1_accepted':False,
    'final_lighting_polish':False,
    'limitations':[
        'R10 is a material checkpoint with neutral studio test lighting, not the final station lighting setup.',
        'CUDA works on the GeForce 940MX; OptiX is unavailable with the current driver.',
        'Absolute robot dimensions remain photo-estimated; physical 1:1 acceptance is still pending.'
    ]
}
with open(AUDIT,'w',encoding='utf-8') as f:
    json.dump(report,f,ensure_ascii=False,indent=2)

print('T41_R10_COMPLETE')
print(json.dumps(report,ensure_ascii=False))
