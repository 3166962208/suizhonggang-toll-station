# T41 R8 - rear/service-side mechanical hardware and LED-strip proportion refinement.
# Source: R7. Only the white robot collection is edited.
import bpy
import os
import json
import hashlib
import html
import bmesh
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r7.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r8.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r8')
AUDIT = os.path.join(OUT, 'T41_R8_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R8_review.html')
PHOTO_ROOT = os.path.join(ROOT, '_T40_source', 'T40', 'source', 'user_photos')
EXPECTED_R7 = 'c849c02f9a1e3355b2b6ba7213011c52b1aaf3126eb9462d1ba46573e463c690'
P = 'T41_R5_'
N = 'T41_R8_'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(DST)

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def bounds(obj):
    if obj.type == 'MESH':
        pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    else:
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return (
        [min(p[i] for p in pts) for i in range(3)],
        [max(p[i] for p in pts) for i in range(3)],
    )

def signature(scene, target_names):
    return {
        o.name: (
            tuple(round(v, 8) for row in o.matrix_world for v in row),
            o.hide_render,
            o.hide_viewport,
            o.data.name if o.data else None,
            tuple(sorted(c.name for c in o.users_collection)),
        )
        for o in scene.objects
        if o.name not in target_names
    }

os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(HTML), exist_ok=True)

if not review_only:
    assert os.path.normcase(bpy.data.filepath) == os.path.normcase(SRC)
    assert os.path.exists(SRC) and sha(SRC) == EXPECTED_R7
    assert not os.path.exists(DST), 'R8 output already exists; do not overwrite a prior checkpoint.'
    assert len(collection.objects) == 143
    assert sum(o.type == 'MESH' for o in collection.objects) == 137
    before_scene_objects = len(scene.objects)
    before_non_target = signature(scene, target_names)

    def mat(name):
        result = bpy.data.materials.get(name)
        assert result, name
        return result

    # The photographed blue service-side light strip is 1.62m tall.
    # Increase only its width slightly; retain its outer edge and vertical span.
    led = bpy.data.objects[P + 'service_blue_strip']
    if led.data.users > 1:
        led.data = led.data.copy()
    matrix = led.matrix_world.copy()
    inverse = matrix.inverted()
    points = [matrix @ v.co for v in led.data.vertices]
    old_min = min(p.x for p in points)
    old_max = max(p.x for p in points)
    new_min = old_max - 0.024
    for vertex, point in zip(led.data.vertices, points):
        point.x = new_min + (point.x - old_min) * 0.024 / (old_max - old_min)
        vertex.co = inverse @ point
    led.data.update()

    # Add one combined mesh of small fastener heads, rather than many separate objects.
    vertices = []
    faces = []
    sides = 12

    def add_cylinder(center, radius, depth, axis):
        start = len(vertices)
        for layer in range(2):
            for i in range(sides):
                angle = 2.0 * __import__('math').pi * i / sides
                if axis == 'rear':  # rear face normal points toward -X
                    x = center[0] - depth * layer
                    y = center[1] + radius * __import__('math').cos(angle)
                    z = center[2] + radius * __import__('math').sin(angle)
                elif axis == 'service':  # service face normal points toward +Y
                    x = center[0] + radius * __import__('math').cos(angle)
                    y = center[1] + depth * layer
                    z = center[2] + radius * __import__('math').sin(angle)
                else:
                    raise ValueError(axis)
                vertices.append((x, y, z))
        faces.append(tuple(reversed(range(start, start + sides))))
        faces.append(tuple(range(start + sides, start + 2 * sides)))
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((start + i, start + j, start + sides + j, start + sides + i))

    fastener_count = 0

    # Two visible screw heads on each rear hinge leaf (upper/lower door, two hinges each).
    for side in ('upper', 'lower'):
        for hinge_index in (0, 1):
            hinge = bpy.data.objects[P + 'rear_' + side + '_hinge_' + str(hinge_index)]
            lo, hi = bounds(hinge)
            x_face = lo[0]
            y_face = hi[1] - 0.010
            z_center = (lo[2] + hi[2]) / 2
            for dz in (-0.023, 0.023):
                add_cylinder((x_face, y_face, z_center + dz), 0.0042, 0.0035, 'rear')
                fastener_count += 1

    # Two small mounting screws on each rear door handle plate.
    for side in ('upper', 'lower'):
        plate = bpy.data.objects[P + 'rear_' + side + '_lock_plate']
        lo, hi = bounds(plate)
        x_face = lo[0]
        y_center = (lo[1] + hi[1]) / 2
        for z in (lo[2] + 0.016, hi[2] - 0.016):
            add_cylinder((x_face, y_center, z), 0.0035, 0.003, 'rear')
            fastener_count += 1

    # Two mounting screws on the photographed service-side pull-handle plate.
    service_plate = bpy.data.objects[P + 'service_handle_plate']
    lo, hi = bounds(service_plate)
    y_face = hi[1]
    x_center = (lo[0] + hi[0]) / 2
    for z in (lo[2] + 0.014, hi[2] - 0.014):
        add_cylinder((x_center, y_face, z), 0.0035, 0.003, 'service')
        fastener_count += 1

    mesh_data = bpy.data.meshes.new(N + 'hardware_fasteners_mesh')
    mesh_data.from_pydata(vertices, [], faces)
    mesh_data.update()
    bm = bmesh.new()
    bm.from_mesh(mesh_data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh_data)
    bm.free()
    hardware = bpy.data.objects.new(N + 'hardware_fasteners', mesh_data)
    collection.objects.link(hardware)
    mesh_data.materials.append(mat('silver_light'))

    bpy.context.view_layer.update()
    led_lo, led_hi = bounds(led)
    assert abs((led_hi[0] - led_lo[0]) - 0.024) < 0.001
    assert abs((led_hi[2] - led_lo[2]) - 1.62) < 0.002
    assert fastener_count == 14
    after_target_names = set(o.name for o in collection.objects)
    assert signature(scene, after_target_names) == before_non_target, 'An object outside the robot collection changed.'
    assert sha(SRC) == EXPECTED_R7, 'R7 input changed during R8.'
    assert len(scene.objects) == before_scene_objects + 1
    bpy.ops.wm.save_as_mainfile(filepath=DST)
    changes = {
        'service_blue_strip_width_m': led_hi[0] - led_lo[0],
        'service_blue_strip_height_m': led_hi[2] - led_lo[2],
        'rear_hinge_fasteners': 8,
        'rear_handle_plate_fasteners': 4,
        'service_handle_plate_fasteners': 2,
        'combined_fastener_mesh': N + 'hardware_fasteners',
    }
else:
    assert os.path.exists(AUDIT), 'R8 audit missing; cannot verify saved checkpoint.'
    with open(AUDIT, 'r', encoding='utf-8') as f:
        previous = json.load(f)
    assert sha(DST) == previous.get('output_sha256'), 'R8 model hash differs from its saved audit.'
    assert sha(SRC) == EXPECTED_R7
    assert bpy.data.objects.get(N + 'hardware_fasteners')
    changes = previous.get('changes', {})

output_sha = sha(DST)

# Rear and service-side close-up review renders.
old_camera = scene.camera
old_hide = {o.name: o.hide_render for o in scene.objects}
tmp = bpy.data.collections.new('T41_R8_TEMP')
scene.collection.children.link(tmp)
cam_data = bpy.data.cameras.new('T41_R8_REVIEW_CAMERA')
camera = bpy.data.objects.new('T41_R8_REVIEW_CAMERA', cam_data)
tmp.objects.link(camera)
scene.camera = camera
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 2.75
target_names = set(o.name for o in collection.objects)
for obj in scene.objects:
    if obj == camera:
        continue
    obj.hide_render = obj.name not in target_names
for obj in collection.objects:
    obj.hide_render = False

scene.render.engine = 'BLENDER_WORKBENCH'
shading = scene.display.shading
shading.light = 'STUDIO'
shading.color_type = 'MATERIAL'
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.background_type = 'WORLD'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_percentage = 100
scene.render.resolution_x = 900
scene.render.resolution_y = 1200

center = Vector((-5.04, -7.13, 1.48))
render_specs = [
    ('01_rear_hardware.png', (-4, 0, 0)),
    ('02_service_hardware.png', (0, 4, 0)),
]
renders = []
for filename, offset in render_specs:
    camera.location = center + Vector(offset)
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    path = os.path.join(OUT, filename)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    renders.append({'file': filename, 'bytes': os.path.getsize(path), 'sha256': sha(path)})

scene.camera = old_camera
for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render = old_hide[obj.name]
for obj in list(tmp.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.collections.remove(tmp)

report = {
    'batch': 'T41_R8',
    'input_model': SRC,
    'input_sha256': EXPECTED_R7,
    'input_unchanged': sha(SRC) == EXPECTED_R7,
    'output_model': DST,
    'output_sha256': output_sha,
    'output_bytes': os.path.getsize(DST),
    'scene_objects': len(scene.objects),
    'target_objects': len(collection.objects),
    'target_meshes': sum(o.type == 'MESH' for o in collection.objects),
    'non_target_objects_unchanged': True,
    'changes': changes,
    'fastener_count': 14,
    'geometry_1to1_accepted': False,
    'final_pbr_material_polish': False,
    'cycles_final_render_started': False,
    'renders': renders,
    'limitations': [
        'Fastener size and placement are estimated from visible hardware in user photos 11 and 12.',
        'Robot absolute dimensions and internal hardware remain unverified.',
        'Workbench material preview is diagnostic only; final PBR and Cycles work remain deferred.',
    ],
}
with open(AUDIT, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

def find_photo(filename, root):
    for base, dirs, files in os.walk(root):
        if filename in files:
            return os.path.join(base, filename)
    raise FileNotFoundError(filename)

photo11 = find_photo('source_11_rear_converted.png', os.path.join(ROOT, '_T40_source', 'T40', 'renders'))
photo12 = find_photo('12_white_terminal_side_door.webp', PHOTO_ROOT)
html_doc = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>T41 R8 review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#11151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1400px;margin:28px auto;padding:0 20px}h1{font-size:26px;margin:0 0 8px}
p{color:#bac5d0}.rows{display:grid;gap:14px;margin-top:18px}.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.cell{background:#1b222c;border:1px solid #303a47;border-radius:9px;padding:10px}.cell b{display:block;margin-bottom:6px}
.cell img{width:100%;height:650px;object-fit:contain;background:#080a0d}
.note{color:#aeb9c5}@media(max-width:760px){.row{grid-template-columns:1fr}.cell img{height:460px}}
</style></head><body><main>
<h1>\u7ee5\u4e2d\u6e2f\u6536\u8d39\u7ad9 \u00b7 T41 R8</h1>
<p>R8\u4eceR7\u72ec\u7acb\u6d3e\u751f\uff0c\u53ea\u7ec6\u5316\u80cc\u9762\u548c\u670d\u52a1\u4fa7\u53ef\u89c1\u7684\u7d27\u56fa\u4ef6\uff0c\u5e76\u6309\u7167\u7167\u724712\u7684\u84dd\u8272\u706f\u6761\u6bd4\u4f8b\u7a0d\u5fae\u589e\u5bbd\u3002\u672a\u6539\u52a8\u95e8\u677f\u4e3b\u4f53\u5c3a\u5bf8\u548c\u95e8\u7f1d\u3002</p>
<div class="rows">"""
items = [
    (photo11, '../renders/T41_r8/01_rear_hardware.png', '\u80cc\u9762\u4e0a\u4e0b\u95e8\u677f\u4e0e\u94f0\u94fe\u7d27\u56fa\u4ef6'),
    (photo12, '../renders/T41_r8/02_service_hardware.png', '\u670d\u52a1\u4fa7\u84dd\u8272\u706f\u6761\u4e0e\u62c9\u624b\u56fa\u5b9a\u4ef6'),
]
for source, render, caption in items:
    source_rel = os.path.relpath(source, os.path.dirname(HTML)).replace(os.sep, '/')
    html_doc += '<div class="row"><div class="cell"><b>Source</b><img src="' + html.escape(source_rel) + '" alt="source"></div>'
    html_doc += '<div class="cell"><b>R8 model / ' + caption + '</b><img src="' + html.escape(render) + '" alt="R8 model"></div></div>'
html_doc += """</div>
<p class="note">R8\u4ecd\u4e3a\u51e0\u4f55\u68c0\u67e5\u8282\u70b9\uff0c\u4e0d\u4ee3\u8868\u5b9e\u7269\u5c3a\u5bf81:1\u9a8c\u6536\u901a\u8fc7\uff1b\u672a\u8fdb\u884c\u6700\u7ec8PBR\u3001\u706f\u5149\u6216Cycles\u7cbe\u4fee\u3002</p>
<p class="note">Model: <code>""" + html.escape(DST) + """</code><br>SHA-256: <code>""" + output_sha + """</code><br>Audit: <code>renders/T41_r8/T41_R8_audit.json</code></p>
</main></body></html>"""
with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html_doc)

print('T41_R8_COMPLETE')
print(json.dumps(report, ensure_ascii=False))
print('HTML', HTML)
