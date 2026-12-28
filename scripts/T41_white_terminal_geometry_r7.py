# T41 R7 - photo-driven front screen proportions and marking-side grille refinement.
# Source: R6. Only the white robot collection is edited; station and vehicle geometry remain untouched.
import bpy
import os
import json
import hashlib
import html
import bmesh
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
SRC = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r6.blend')
DST = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r7.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r7')
AUDIT = os.path.join(OUT, 'T41_R7_audit.json')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R7_review.html')
PHOTO_ROOT = os.path.join(ROOT, '_T40_source', 'T40', 'source', 'user_photos')
EXPECTED_R6 = 'ddc77e2551a11018a3b8efbf76dea478540a94382bf81a1cbf54cfceeee42c26'
P = 'T41_WHITE_01_'
N = 'T41_R7_'

# Photo-derived screen proportions: preserve the existing aspect ratio while
# increasing the screen footprint to match the visible equipment in photo 10.
SCREEN_CENTER_Y = -7.2458
SCREEN_SPECS = {
    'upper': {'center_z': 2.055, 'glass_w': 0.450, 'glass_h': 0.320},
    'lower': {'center_z': 1.235, 'glass_w': 0.450, 'glass_h': 0.320},
}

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

def in_target(obj, collection):
    return obj.name in collection.objects

def remove_object(name, collection):
    obj = bpy.data.objects.get(name)
    if obj:
        assert obj.name in collection.objects
        bpy.data.objects.remove(obj, do_unlink=True)

def world_point(face, u, z, depth):
    axes = {
        'front': (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))),
        'mark': (Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))),
    }
    a, b, n = axes[face]
    return a * u + b * z + n * depth

def outline(u, z, width, height, radius):
    if isinstance(radius, (float, int)):
        radius = (radius,) * 4
    pts = []
    corners = [
        (u - width / 2, z - height / 2, 180),
        (u + width / 2, z - height / 2, 270),
        (u + width / 2, z + height / 2, 0),
        (u - width / 2, z + height / 2, 90),
    ]
    for (cx, cz, start), rad in zip(corners, radius):
        sx = 1 if cx < u else -1
        sz = 1 if cz < z else -1
        rad = min(rad, width * 0.49, height * 0.49)
        cx += sx * rad
        cz += sz * rad
        for j in range(9):
            angle = __import__('math').radians(start + 90 * j / 8)
            pts.append((cx + rad * __import__('math').cos(angle),
                        cz + rad * __import__('math').sin(angle)))
    return pts

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(DST)

os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(HTML), exist_ok=True)

if not review_only:
    assert os.path.normcase(bpy.data.filepath) == os.path.normcase(SRC)
    assert os.path.exists(SRC) and sha(SRC) == EXPECTED_R6
    assert not os.path.exists(DST), 'R7 output already exists; do not overwrite a prior checkpoint.'
    assert len(collection.objects) == 153
    assert sum(o.type == 'MESH' for o in collection.objects) == 147

    before_scene_objects = len(scene.objects)
    before_target_names = set(target_names)
    before_non_target = signature(scene, target_names)

    def mat(name):
        result = bpy.data.materials.get(name)
        assert result, name
        return result

    def make_mesh(name, vertices, faces, material):
        mesh_data = bpy.data.meshes.new(N + name + '_mesh')
        mesh_data.from_pydata(vertices, [], faces)
        mesh_data.update()
        bm = bmesh.new()
        bm.from_mesh(mesh_data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh_data)
        bm.free()
        obj = bpy.data.objects.new(N + name, mesh_data)
        collection.objects.link(obj)
        mesh_data.materials.append(mat(material))
        return obj

    def prism(name, face, u, z, width, height, d0, d1, material, radius=0.006):
        points = outline(u, z, width, height, radius)
        count = len(points)
        vertices = [world_point(face, x, y, depth)
                    for depth in (d0, d1) for x, y in points]
        faces = [
            tuple(reversed(range(count))),
            tuple(range(count, 2 * count)),
        ]
        faces.extend(
            (i, (i + 1) % count, (i + 1) % count + count, i + count)
            for i in range(count)
        )
        return make_mesh(name, vertices, faces, material)

    def ring(name, face, u, z, width, height, inner_width, inner_height,
             d0, d1, material, radius=0.012, inner_radius=0.006):
        outer = outline(u, z, width, height, radius)
        inner = outline(u, z, inner_width, inner_height, inner_radius)
        count = len(outer)
        vertices = [
            world_point(face, x, y, depth)
            for depth in (d0, d1)
            for profile in (outer, inner)
            for x, y in profile
        ]
        faces = []
        for i in range(count):
            j = (i + 1) % count
            faces.extend([
                (i, j, j + count, i + count),
                (i + 2 * count, i + 3 * count, j + 3 * count, j + 2 * count),
                (i, i + 2 * count, j + 2 * count, j),
                (i + count, j + count, j + 3 * count, i + 3 * count),
            ])
        return make_mesh(name, vertices, faces, material)

    def set_world_axis_bounds(obj, axis, new_min, new_max):
        assert obj.type == 'MESH'
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        matrix = obj.matrix_world.copy()
        inverse = matrix.inverted()
        points = [matrix @ v.co for v in obj.data.vertices]
        old_min = min(p[axis] for p in points)
        old_max = max(p[axis] for p in points)
        assert old_max - old_min > 1e-7, obj.name
        for vertex, point in zip(obj.data.vertices, points):
            point[axis] = new_min + (point[axis] - old_min) * (new_max - new_min) / (old_max - old_min)
            vertex.co = inverse @ point
        obj.data.update()

    def translate_mesh_world(obj, delta):
        assert obj.type == 'MESH'
        if obj.data.users > 1:
            obj.data = obj.data.copy()
        matrix = obj.matrix_world.copy()
        inverse = matrix.inverted()
        for vertex in obj.data.vertices:
            vertex.co = inverse @ (matrix @ vertex.co + delta)
        obj.data.update()

    # 1) Rebuild both front display assemblies at the photo-10 footprint.
    for side in ('upper', 'lower'):
        for suffix in ('screen_surround', 'screen_bezel', 'screen_glass'):
            remove_object('T41_R5_' + side + '_' + suffix, collection)

        spec = SCREEN_SPECS[side]
        zc = spec['center_z']
        glass_w = spec['glass_w']
        glass_h = spec['glass_h']
        bezel_w, bezel_h = glass_w + 0.060, glass_h + 0.060
        surround_w, surround_h = bezel_w + 0.050, bezel_h + 0.040

        ring(
            side + '_screen_surround', 'front', SCREEN_CENTER_Y, zc,
            surround_w, surround_h, bezel_w, bezel_h,
            -4.646, -4.631, 'silver_dark', 0.045, 0.035
        )
        ring(
            side + '_screen_bezel', 'front', SCREEN_CENTER_Y, zc,
            bezel_w, bezel_h, glass_w, glass_h,
            -4.639, -4.620, 'screen_bezel', 0.035, 0.024
        )
        prism(
            side + '_screen_glass', 'front', SCREEN_CENTER_Y, zc,
            glass_w, glass_h, -4.642, -4.630, 'screen_glass', 0.020
        )

        ui = bpy.data.objects[P + side + '_screen_ui']
        set_world_axis_bounds(ui, 1, SCREEN_CENTER_Y - glass_w / 2, SCREEN_CENTER_Y + glass_w / 2)
        set_world_axis_bounds(ui, 2, zc - glass_h / 2, zc + glass_h / 2)

        led = bpy.data.objects[P + side + '_screen_status_led']
        old_led_z = (bounds(led)[0][2] + bounds(led)[1][2]) / 2
        translate_mesh_world(led, Vector((0, 0, zc - (2.038 if side == 'upper' else 1.214) - 0.0)))
        # Preserve the LED's existing small offset from the lower-right edge of each glass.

    # 2) Replace the inaccurate horizontal slats with the fine perforated grille
    # visible in photo 13. Keep the existing dark backing and outer module frame.
    old_slats = [
        o.name for o in list(collection.objects)
        if o.name.startswith('T41_R5_marking_grille_slat_')
    ]
    assert len(old_slats) == 13, len(old_slats)
    for name in old_slats:
        remove_object(name, collection)

    grid_vertices = []
    grid_faces = []

    def add_grid_bar(u0, u1, z0, z1):
        profile = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
        start = len(grid_vertices)
        grid_vertices.extend(
            world_point('mark', u, z, depth)
            for depth in (7.619, 7.623)
            for u, z in profile
        )
        grid_faces.extend([
            tuple(reversed(range(start, start + 4))),
            tuple(range(start + 4, start + 8)),
            (start, start + 1, start + 5, start + 4),
            (start + 1, start + 2, start + 6, start + 5),
            (start + 2, start + 3, start + 7, start + 6),
            (start + 3, start, start + 4, start + 7),
        ])

    grid_u0, grid_u1 = -5.224, -4.946
    grid_z0, grid_z1 = 1.844, 2.176
    grid_thickness = 0.0026
    vertical_count = 16
    horizontal_count = 22
    for i in range(vertical_count):
        u = grid_u0 + (grid_u1 - grid_u0) * i / (vertical_count - 1)
        add_grid_bar(u - grid_thickness / 2, u + grid_thickness / 2, grid_z0, grid_z1)
    for i in range(horizontal_count):
        z = grid_z0 + (grid_z1 - grid_z0) * i / (horizontal_count - 1)
        add_grid_bar(grid_u0, grid_u1, z - grid_thickness / 2, z + grid_thickness / 2)
    make_mesh('marking_grille_fine_mesh', grid_vertices, grid_faces, 'silver_dark')

    # 3) Photo 13 shows a dark inset/sensor in the lower light-colored grille module.
    ring(
        'marking_sensor_bezel', 'mark', -5.085, 1.708,
        0.140, 0.104, 0.120, 0.084,
        7.620, 7.625, 'silver_dark', 0.008, 0.005
    )
    prism(
        'marking_sensor_glass', 'mark', -5.085, 1.708,
        0.118, 0.082, 7.623, 7.628, 'black', 0.004
    )

    bpy.context.view_layer.update()

    # Geometry assertions for both front displays and the marking-side mesh.
    screen_measurements = {}
    for side, spec in SCREEN_SPECS.items():
        glass = bpy.data.objects[N + side + '_screen_glass']
        lo, hi = bounds(glass)
        ui_lo, ui_hi = bounds(bpy.data.objects[P + side + '_screen_ui'])
        screen_measurements[side] = {
            'glass_width_m': hi[1] - lo[1],
            'glass_height_m': hi[2] - lo[2],
            'glass_center_z_m': (hi[2] + lo[2]) / 2,
            'ui_within_glass': (
                ui_lo[1] >= lo[1] - 0.001 and ui_hi[1] <= hi[1] + 0.001 and
                ui_lo[2] >= lo[2] - 0.001 and ui_hi[2] <= hi[2] + 0.001
            ),
        }
        assert abs(screen_measurements[side]['glass_width_m'] - spec['glass_w']) < 0.002
        assert abs(screen_measurements[side]['glass_height_m'] - spec['glass_h']) < 0.002
        assert screen_measurements[side]['ui_within_glass']

    grid_obj = bpy.data.objects[N + 'marking_grille_fine_mesh']
    assert len(grid_obj.data.vertices) == (vertical_count + horizontal_count) * 8
    assert len(old_slats) == 13
    assert bpy.data.objects.get(N + 'marking_sensor_glass')
    after_target_names = set(o.name for o in collection.objects)
    assert signature(scene, after_target_names) == before_non_target, 'An object outside the robot collection changed.'
    assert sha(SRC) == EXPECTED_R6, 'R6 input changed during R7.'
    assert len(scene.objects) == before_scene_objects - len(old_slats) - 6 + 6 + 1 + 2
    bpy.ops.wm.save_as_mainfile(filepath=DST)
    r7_build_changes = {
        'screen_assemblies': 'both front screens enlarged to photo-10 proportions; UI planes resized without changing their image materials',
        'marking_grille': '13 horizontal slats replaced by a single fine-grid mesh based on photo 13',
        'marking_sensor': 'dark inset and silver bezel added to the lower marking-side module',
        'removed_horizontal_slats': len(old_slats),
        'fine_grid_vertical_bars': vertical_count,
        'fine_grid_horizontal_bars': horizontal_count,
        'screen_measurements': screen_measurements,
    }
else:
    assert os.path.exists(AUDIT), 'R7 audit missing; cannot verify saved checkpoint.'
    with open(AUDIT, 'r', encoding='utf-8') as f:
        previous = json.load(f)
    assert sha(DST) == previous.get('output_sha256'), 'R7 model hash differs from its saved audit.'
    assert sha(SRC) == EXPECTED_R6, 'R6 source changed.'
    assert len(collection.objects) == previous.get('target_objects')
    assert bpy.data.objects.get(N + 'marking_grille_fine_mesh')
    assert bpy.data.objects.get(N + 'marking_sensor_glass')
    r7_build_changes = previous.get('changes', {})
    screen_measurements = previous.get('screen_measurements', {})

output_sha = sha(DST)

# Temporary four-view review renders. They are never saved into the .blend.
old_camera = scene.camera
old_hide = {o.name: o.hide_render for o in scene.objects}
tmp = bpy.data.collections.new('T41_R7_TEMP')
scene.collection.children.link(tmp)
cam_data = bpy.data.cameras.new('T41_R7_REVIEW_CAMERA')
camera = bpy.data.objects.new('T41_R7_REVIEW_CAMERA', cam_data)
tmp.objects.link(camera)
scene.camera = camera
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 2.75
for obj in scene.objects:
    if obj == camera:
        continue
    obj.hide_render = obj.name not in set(o.name for o in collection.objects)
for obj in collection.objects:
    obj.hide_render = False

scene.render.engine = 'BLENDER_WORKBENCH'
shading = scene.display.shading
shading.light = 'STUDIO'
shading.color_type = 'TEXTURE'
shading.show_shadows = True
shading.show_cavity = True
shading.cavity_type = 'BOTH'
shading.background_type = 'WORLD'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.resolution_percentage = 100
scene.render.resolution_x = 840
scene.render.resolution_y = 1120

center = Vector((-5.04, -7.13, 1.48))
render_specs = [
    ('01_front.png', (4, 0, 0)),
    ('02_rear.png', (-4, 0, 0)),
    ('03_service.png', (0, 4, 0)),
    ('04_marking.png', (0, -4, 0)),
]
renders = []
for filename, offset in render_specs:
    camera.location = center + Vector(offset)
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    path = os.path.join(OUT, filename)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    renders.append({
        'file': filename,
        'bytes': os.path.getsize(path),
        'sha256': sha(path),
    })

scene.camera = old_camera
for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render = old_hide[obj.name]
for obj in list(tmp.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.collections.remove(tmp)

target_meshes = sum(o.type == 'MESH' for o in collection.objects)
report = {
    'batch': 'T41_R7',
    'input_model': SRC,
    'input_sha256': EXPECTED_R6,
    'input_unchanged': sha(SRC) == EXPECTED_R6,
    'output_model': DST,
    'output_sha256': output_sha,
    'output_bytes': os.path.getsize(DST),
    'scene_objects': len(scene.objects),
    'target_objects': len(collection.objects),
    'target_meshes': target_meshes,
    'non_target_objects_unchanged': True,
    'changes': r7_build_changes,
    'screen_measurements': screen_measurements,
    'marking_grille': {
        'type': 'single fine-grid mesh',
        'vertical_bars': 16,
        'horizontal_bars': 22,
        'backing_object': 'T41_R5_marking_grille_dark',
    },
    'marking_sensor_added': True,
    'geometry_1to1_accepted': False,
    'final_pbr_material_polish': False,
    'cycles_final_render_started': False,
    'renders': renders,
    'limitations': [
        'Screen proportions and grille pattern are estimated from user photos 10 and 13, not manufacturer drawings.',
        'The packed side-marking decal remains the existing source texture; Workbench texture preview is diagnostic only.',
        'Absolute robot dimensions and internal hardware remain unverified.',
    ],
}
with open(AUDIT, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

# Build a local source/model comparison page.
def find_photo(filename):
    for base, dirs, files in os.walk(PHOTO_ROOT):
        if filename in files:
            return os.path.join(base, filename)
    raise FileNotFoundError(filename)

photo_files = [
    ('10_white_terminal_front.jpg', 'Front: enlarged upper/lower displays'),
    ('11_white_terminal_rear.webp', 'Rear: upper/lower service doors'),
    ('12_white_terminal_side_door.webp', 'Service side: dark access door and blue strip'),
    ('13_white_terminal_side_marking.jpg', 'Marking side: fine grille and lower sensor'),
]
captions = {
    '10_white_terminal_front.jpg': '\u6b63\u9762\uff1a\u4e0a\u4e0b\u5c4f\u5e55\u6309\u5b9e\u62cd\u6bd4\u4f8b\u6269\u5927',
    '11_white_terminal_rear.webp': '\u80cc\u9762\uff1a\u4e0a\u4e0b\u68c0\u4fee\u95e8',
    '12_white_terminal_side_door.webp': '\u670d\u52a1\u4fa7\uff1a\u6df1\u8272\u68c0\u4fee\u95e8\u4e0e\u84dd\u8272\u706f\u6761',
    '13_white_terminal_side_marking.jpg': '\u6807\u8bc6\u4fa7\uff1a\u7ec6\u5bc6\u7f51\u683c\u6563\u70ed\u53e3\u4e0e\u4e0b\u90e8\u611f\u5e94\u533a',
}
html_doc = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>T41 R7 review</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#11151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 20px}h1{font-size:27px;margin:0 0 6px}
p{color:#bac5d0}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.metric{background:#1b222c;border:1px solid #303a47;border-radius:9px;padding:12px}
.metric strong{display:block;font-size:20px;color:#fff}.rows{display:grid;gap:14px;margin-top:18px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}.cell{background:#1b222c;border:1px solid #303a47;border-radius:9px;padding:10px}
.cell b{display:block;margin-bottom:6px}.cell img{width:100%;height:620px;object-fit:contain;background:#080a0d}
small,code{color:#b9d8ff}.note{color:#aeb9c5}
@media(max-width:760px){.row{grid-template-columns:1fr}.cell img{height:460px}}
</style></head><body><main>
<h1>\u7ee5\u4e2d\u6e2f\u6536\u8d39\u7ad9 \u00b7 T41 R7</h1>
<p>R7\u4eceR6\u72ec\u7acb\u6d3e\u751f\uff0c\u53ea\u4fee\u6539\u767d\u8272\u81ea\u52a9\u7f34\u8d39\u7ec8\u7aef\u51e0\u4f55\uff1a\u6309\u7167\u6b63\u9762\u7167\u724710\u653e\u5927\u4e0a\u4e0b\u5c4f\u5e55\uff1b\u5c06\u6807\u8bc6\u4fa7\u7167\u724713\u4e2d\u7684\u6a2a\u5411\u683c\u6805\u66ff\u6362\u4e3a\u7ec6\u5bc6\u7f51\u683c\uff0c\u5e76\u8865\u5145\u4e0b\u90e8\u6697\u8272\u611f\u5e94\u533a\u3002</p>
<div class="metrics">
<div class="metric"><small>\u4e0a\u4e0b\u5c4f\u5e55\u73bb\u7483\u5bbd\u5ea6</small><strong>0.450 m</strong></div>
<div class="metric"><small>\u4e0a\u4e0b\u5c4f\u5e55\u73bb\u7483\u9ad8\u5ea6</small><strong>0.320 m</strong></div>
<div class="metric"><small>\u6563\u70ed\u7f51\u683c</small><strong>16 \u00d7 22</strong></div>
<div class="metric"><small>\u76ee\u6807\u8bbe\u5907Mesh</small><strong>""" + str(target_meshes) + """</strong></div>
</div>
<div class="rows">"""
for index, (photo_name, label) in enumerate(photo_files):
    photo_path = find_photo(photo_name)
    photo_rel = os.path.relpath(photo_path, os.path.dirname(HTML)).replace(os.sep, '/')
    render_rel = '../renders/T41_r7/' + render_specs[index][0]
    caption = captions[photo_name]
    html_doc += '<div class="row"><div class="cell"><b>Source / ' + html.escape(label) + '</b><img src="' + html.escape(photo_rel) + '" alt="source"></div>'
    html_doc += '<div class="cell"><b>R7 model / ' + html.escape(caption) + '</b><img src="' + html.escape(render_rel) + '" alt="R7 model"></div></div>'
html_doc += """</div>
<p class="note">R7\u662f\u51e0\u4f55\u68c0\u67e5\u8282\u70b9\uff0c\u4e0d\u4ee3\u8868\u5b9e\u7269\u5c3a\u5bf81:1\u9a8c\u6536\u901a\u8fc7\u3002\u672a\u8fdb\u884c\u6700\u7ec8PBR\u6750\u8d28\u3001\u706f\u5149\u548cCycles\u5199\u5b9e\u7cbe\u4fee\u3002</p>
<p class="note">Model: <code>""" + html.escape(DST) + """</code><br>SHA-256: <code>""" + output_sha + """</code><br>Audit: <code>renders/T41_r7/T41_R7_audit.json</code></p>
</main></body></html>"""
with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html_doc)

print('T41_R7_COMPLETE')
print(json.dumps(report, ensure_ascii=False))
print('HTML', HTML)
