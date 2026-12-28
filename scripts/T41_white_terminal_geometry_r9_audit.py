# T41 R9 - full four-view geometry audit of the R8 white toll-payment terminal.
# Read-only with respect to the .blend: creates audit, review renders and comparison pages.
import bpy, os, json, hashlib, html
from mathutils import Vector

ROOT = r'D:\software\blender\projects'
MODEL = os.path.join(ROOT, 'models', 'T41_white_terminal_geometry_r8.blend')
OUT = os.path.join(ROOT, 'renders', 'T41_r9')
AUDIT = os.path.join(OUT, 'T41_R9_geometry_audit.json')
MD = os.path.join(ROOT, 'deliverables', 'T41_R9_geometry_audit.md')
HTML = os.path.join(ROOT, 'deliverables', 'T41_R9_review.html')
PHOTO_ROOT = os.path.join(ROOT, '_T40_source', 'T40', 'source', 'user_photos')
T40_RENDER_ROOT = os.path.join(ROOT, '_T40_source', 'T40', 'renders')
EXPECTED_MODEL = '1933ea72e0d74a51d4834bc1977258a1296f37256174584b3dd6091b7c173109'

scene = bpy.context.scene
collection = bpy.data.collections['T41_WHITE_TERMINAL']
target_names = set(o.name for o in collection.objects)
review_only = os.path.normcase(bpy.data.filepath) == os.path.normcase(MODEL) and os.path.exists(AUDIT)

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def bounds(obj):
    if obj.type == 'MESH':
        pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    else:
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return ([min(p[i] for p in pts) for i in range(3)],
            [max(p[i] for p in pts) for i in range(3)])

def measure(name):
    obj = bpy.data.objects[name]
    lo, hi = bounds(obj)
    return {
        'object': name,
        'min_m': [round(v, 5) for v in lo],
        'max_m': [round(v, 5) for v in hi],
        'dimensions_m': [round(hi[i] - lo[i], 5) for i in range(3)],
    }

def group_bounds(objects):
    pts = [o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    return ([min(p[i] for p in pts) for i in range(3)],
            [max(p[i] for p in pts) for i in range(3)])

def find_photo(filename, root):
    for base, dirs, files in os.walk(root):
        if filename in files:
            return os.path.join(base, filename)
    raise FileNotFoundError(filename)

os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.dirname(MD), exist_ok=True)
assert sha(MODEL) == EXPECTED_MODEL, 'R8 model hash mismatch.'
assert len(collection.objects) == 144
assert sum(o.type == 'MESH' for o in collection.objects) == 138

if not review_only:
    all_points = []
    for obj in collection.objects:
        lo, hi = bounds(obj)
        all_points.extend([Vector(lo), Vector(hi)])
    robot_min = [min(p[i] for p in all_points) for i in range(3)]
    robot_max = [max(p[i] for p in all_points) for i in range(3)]

    fascia = bpy.data.objects['T41_R5_front_fascia']
    lower_screen = bpy.data.objects['T41_R7_lower_screen_glass']
    window = bpy.data.objects['vehicle_01__windows__583']
    headlight = bpy.data.objects['vehicle_01__headlight__590']
    tail_light = bpy.data.objects['vehicle_01__tail_light__591']
    left_booth = bpy.data.objects['island_04__booth_shell__214']
    right_booth = bpy.data.objects['island_05__booth_shell__237']

    fmin, fmax = bounds(fascia)
    smin, smax = bounds(lower_screen)
    verts = [window.matrix_world @ v.co for v in window.data.vertices]
    x_mid = (min(v.x for v in verts) + max(v.x for v in verts)) / 2
    driver_side = [v for v in verts if v.x < x_mid]
    assert len(driver_side) == 4
    window_x = sum(v.x for v in driver_side) / len(driver_side)
    window_y_min = min(v.y for v in driver_side)
    window_y_max = max(v.y for v in driver_side)
    window_z_min = min(v.z for v in driver_side)
    window_z_max = max(v.z for v in driver_side)
    robot_front_x = fmax[0]
    robot_center_y = (fmin[1] + fmax[1]) / 2
    window_center_y = (window_y_min + window_y_max) / 2
    vehicle = [o for o in scene.objects if o.name.startswith('vehicle_01__')]
    vmin, vmax = group_bounds(vehicle)
    left_min, left_max = bounds(left_booth)
    right_min, right_max = bounds(right_booth)
    lane_min_x, lane_max_x = left_max[0], right_min[0]
    hmin, hmax = bounds(headlight)
    tmin, tmax = bounds(tail_light)
    heading = '+Y' if (hmin[1] + hmax[1]) / 2 > (tmin[1] + tmax[1]) / 2 else 'unverified'
    booth_clearance = left_min[1] - vmax[1]
    vertical_overlap = max(0.0, min(window_z_max, smax[2]) - max(window_z_min, smin[2]))

    booth_count = len([o for o in scene.objects if o.name.startswith('island_') and 'booth_shell' in o.name])
    assert booth_count == 9
    assert len(vehicle) == 12
    device_counts = {
        'T40_ATS_01': len([o for o in scene.objects if o.name.startswith('T40_ATS_01')]),
        'T40_BARRIER_04': len([o for o in scene.objects if o.name.startswith('T40_BARRIER_04')]),
        'T40_BARRIER_05': len([o for o in scene.objects if o.name.startswith('T40_BARRIER_05')]),
        'T40_GUARDRAIL_01': len([o for o in scene.objects if o.name.startswith('T40_GUARDRAIL_01')]),
    }
    assert device_counts == {'T40_ATS_01': 66, 'T40_BARRIER_04': 18, 'T40_BARRIER_05': 18, 'T40_GUARDRAIL_01': 18}
    assert heading == '+Y'
    assert abs(window_x - robot_front_x - 1.055) < 0.003
    assert abs(window_center_y - robot_center_y) < 0.003
    assert vertical_overlap > 0.20
    assert vmin[0] >= lane_min_x and vmax[0] <= lane_max_x
    assert booth_clearance > 0.50

    metrics = {
        'robot_external_envelope_m': {
            'min': [round(v, 5) for v in robot_min],
            'max': [round(v, 5) for v in robot_max],
            'dimensions': [round(robot_max[i] - robot_min[i], 5) for i in range(3)],
        },
        'cabinet_shell': measure('T41_WHITE_01_cabinet_shell'),
        'front_fascia': measure('T41_R5_front_fascia'),
        'upper_screen_glass': measure('T41_R7_upper_screen_glass'),
        'lower_screen_glass': measure('T41_R7_lower_screen_glass'),
        'rear_upper_door': measure('T41_R5_rear_upper_door'),
        'rear_lower_door': measure('T41_R5_rear_lower_door'),
        'rear_hinges': 4,
        'rear_handle_plates': 2,
        'service_dark_door': measure('T41_R5_service_dark_door'),
        'service_door_frame': measure('T41_R5_service_door_frame'),
        'service_blue_strip': measure('T41_R5_service_blue_strip'),
        'service_handle_plate': measure('T41_R5_service_handle_plate'),
        'marking_grille': measure('T41_R7_marking_grille_fine_mesh'),
        'marking_sensor': measure('T41_R7_marking_sensor_glass'),
        'marking_text_decal': measure('T41_WHITE_01_side_marking_text'),
        'marking_red_reflector': measure('T41_R5_marking_red_reflector'),
        'marking_arrow': measure('T41_R5_marking_arrow'),
    }
    alignment = {
        'vehicle_heading': heading,
        'driver_side': '-X',
        'robot_front_x_m': robot_front_x,
        'driver_window_plane_x_m': window_x,
        'window_to_robot_gap_m': window_x - robot_front_x,
        'longitudinal_center_error_m': window_center_y - robot_center_y,
        'vertical_overlap_with_lower_screen_m': vertical_overlap,
        'lane_bounds_x_m': [lane_min_x, lane_max_x],
        'lane_width_m': lane_max_x - lane_min_x,
        'vehicle_fits_lane': vmin[0] >= lane_min_x and vmax[0] <= lane_max_x,
        'vehicle_to_booth_clearance_m': booth_clearance,
    }
    base_report = {
        'batch': 'T41_R9_GEOMETRY_AUDIT',
        'model': MODEL,
        'model_sha256': EXPECTED_MODEL,
        'model_bytes': os.path.getsize(MODEL),
        'scene_objects': len(scene.objects),
        'target_objects': len(collection.objects),
        'target_meshes': sum(o.type == 'MESH' for o in collection.objects),
        'all_nine_booths_preserved': booth_count == 9,
        'target_lane_device_counts': device_counts,
        'vehicle_driver_window_alignment': alignment,
        'geometry_metrics': metrics,
        'visible_exterior_review_ready_for_materials': True,
        'physical_1to1_accepted': False,
        'remaining_gaps': [
            'No manufacturer drawing or field survey confirms the robot absolute height, width and depth; the current envelope remains photo-scale estimated.',
            'Internal payment/card/ETC mechanisms, wiring, cooling paths and service clearances are not visible in photos 10–13.',
            'Exact grille perforation pitch, screw dimensions and hidden rear/service hardware remain estimated from image pixels.',
            'The front and side UI/brand decals are retained from the supplied source textures; exact pixel-level print fidelity is not independently measured.',
        ],
        'conclusion': 'The major visible exterior geometry across front, rear, service side and marking side is sufficiently aligned with the supplied photos for PBR/material work to begin. This is not a physical 1:1 dimensional acceptance.',
    }
else:
    assert os.path.exists(AUDIT), 'R9 audit missing.'
    with open(AUDIT, 'r', encoding='utf-8') as f:
        base_report = json.load(f)
    assert base_report.get('model_sha256') == EXPECTED_MODEL
    metrics = base_report['geometry_metrics']
    alignment = base_report['vehicle_driver_window_alignment']

old_camera = scene.camera
old_hide = {o.name: o.hide_render for o in scene.objects}
old_engine = scene.render.engine
old_color_type = scene.display.shading.color_type
tmp = bpy.data.collections.new('T41_R9_TEMP')
scene.collection.children.link(tmp)
cam_data = bpy.data.cameras.new('T41_R9_REVIEW_CAMERA')
camera = bpy.data.objects.new('T41_R9_REVIEW_CAMERA', cam_data)
tmp.objects.link(camera)
scene.camera = camera
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 2.75
for obj in scene.objects:
    if obj == camera:
        continue
    obj.hide_render = obj.name not in target_names
for obj in collection.objects:
    obj.hide_render = False

scene.render.engine = 'BLENDER_WORKBENCH'
shading = scene.display.shading
shading.light = 'STUDIO'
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
    ('01_front_texture.png', (4, 0, 0), 'TEXTURE'),
    ('02_rear_material.png', (-4, 0, 0), 'MATERIAL'),
    ('03_service_material.png', (0, 4, 0), 'MATERIAL'),
    ('04_marking_texture.png', (0, -4, 0), 'TEXTURE'),
]
renders = []
for filename, offset, color_type in render_specs:
    shading.color_type = color_type
    camera.location = center + Vector(offset)
    camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
    path = os.path.join(OUT, filename)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    renders.append({'file': filename, 'color_type': color_type, 'bytes': os.path.getsize(path), 'sha256': sha(path)})

scene.camera = old_camera
scene.render.engine = old_engine
shading.color_type = old_color_type
for obj in scene.objects:
    if obj.name in old_hide:
        obj.hide_render = old_hide[obj.name]
for obj in list(tmp.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.collections.remove(tmp)

report = dict(base_report)
report['renders'] = renders
report['render_directory'] = OUT
report['audit_json'] = AUDIT
report['audit_markdown'] = MD
report['review_html'] = HTML
with open(AUDIT, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

photo_map = [
    ('10_white_terminal_front.jpg', '01_front_texture.png', '\u6b63\u9762\u5c4f\u5e55\u3001\u64cd\u4f5c\u533a\u3001\u767d\u8272\u4fa7\u67f1\u4e0e\u9876\u90e8\u6a21\u5757'),
    ('11_white_terminal_rear.webp', '02_rear_material.png', '\u80cc\u9762\u4e0a\u4e0b\u68c0\u4fee\u95e8\u3001\u94f0\u94fe\u548c\u9501\u677f'),
    ('12_white_terminal_side_door.webp', '03_service_material.png', '\u670d\u52a1\u4fa7\u6df1\u8272\u68c0\u4fee\u95e8\u3001\u84dd\u8272\u706f\u6761\u548c\u4e94\u91d1'),
    ('13_white_terminal_side_marking.jpg', '04_marking_texture.png', '\u6807\u8bc6\u4fa7\u6563\u70ed\u7f51\u683c\u3001\u4e2d\u6587\u8d34\u56fe\u3001\u53cd\u5149\u6761\u4e0e\u7bad\u5934'),
]
source_paths = []
for filename, render_file, caption in photo_map:
    if filename == '11_white_terminal_rear.webp':
        source = find_photo('source_11_rear_converted.png', T40_RENDER_ROOT)
    else:
        source = find_photo(filename, PHOTO_ROOT)
    source_paths.append((source, render_file, caption))

html_doc = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>T41 R9 geometry audit</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#11151b;color:#e8edf3;font:15px/1.6 "Microsoft YaHei",Arial,sans-serif}
main{max-width:1500px;margin:28px auto;padding:0 20px}h1{font-size:27px;margin:0 0 8px}
p{color:#bac5d0}.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
.metric{background:#1b222c;border:1px solid #303a47;border-radius:9px;padding:12px}.metric strong{display:block;font-size:20px;color:#fff}
.rows{display:grid;gap:14px;margin-top:18px}.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.cell{background:#1b222c;border:1px solid #303a47;border-radius:9px;padding:10px}.cell b{display:block;margin-bottom:6px}
.cell img{width:100%;height:600px;object-fit:contain;background:#080a0d}.note{color:#aeb9c5}
@media(max-width:760px){.row{grid-template-columns:1fr}.cell img{height:460px}}
</style></head><body><main>
<h1>\u7ee5\u4e2d\u6e2f\u6536\u8d39\u7ad9 \u00b7 T41 R9 \u51e0\u4f55\u603b\u5ba1\u67e5</h1>
<p>\u4ee5\u7528\u6237\u539f\u59cb\u7167\u724710\u201313\u9010\u89c6\u89d2\u6838\u5bf9R8\u6a21\u578b\u3002\u6b64\u9875\u4e3a\u51e0\u4f55\u5bf9\u7167\uff0c\u4e0d\u662f\u6700\u7ec8\u6750\u8d28\u6216\u5199\u5b9e\u6e32\u67d3\u3002</p>
<div class="metrics">
<div class="metric"><small>\u673a\u5668\u4eba\u5916\u5f62\u4f30\u7b97\u5c3a\u5bf8</small><strong>""" + " / ".join(str(round(v,3))+" m" for v in metrics['robot_external_envelope_m']['dimensions']) + """</strong></div>
<div class="metric"><small>\u6b63\u9762\u4e0a\u4e0b\u5c4f\u5e55</small><strong>0.450 \u00d7 0.320 m</strong></div>
<div class="metric"><small>\u9a7e\u9a76\u5458\u7a97\u53e3\u95f4\u8ddd</small><strong>""" + f"{alignment['window_to_robot_gap_m']:.3f} m" + """</strong></div>
<div class="metric"><small>\u5b9e\u72691:1\u9a8c\u6536</small><strong>Pending</strong></div>
</div><div class="rows">"""
for source, render_file, caption in source_paths:
    source_rel = os.path.relpath(source, os.path.dirname(HTML)).replace(os.sep, '/')
    render_rel = '../renders/T41_r9/' + render_file
    html_doc += '<div class="row"><div class="cell"><b>Source</b><img src="' + html.escape(source_rel) + '" alt="source"></div>'
    html_doc += '<div class="cell"><b>R8 model / ' + html.escape(caption) + '</b><img src="' + html.escape(render_rel) + '" alt="R8 model"></div></div>'
html_doc += """</div>
<p class="note">\u7ed3\u8bba\uff1a\u6b63\u9762\u3001\u80cc\u9762\u3001\u670d\u52a1\u4fa7\u548c\u6807\u8bc6\u4fa7\u7684\u4e3b\u8981\u53ef\u89c1\u5916\u90e8\u7ed3\u6784\u4e0e\u73b0\u6709\u7167\u7247\u57fa\u672c\u5bf9\u5e94\uff0c\u53ef\u8fdb\u5165PBR\u6750\u8d28\u5de5\u4f5c\uff1b\u4f46\u7f3a\u5c11\u5382\u5bb6\u5c3a\u5bf8\u56fe\u6216\u73b0\u573a\u5b9e\u6d4b\uff0c\u4e0d\u80fd\u5ba3\u79f0\u7269\u74061:1\u901a\u8fc7\u3002</p>
<p class="note">Model SHA-256: <code>""" + EXPECTED_MODEL + """</code><br>Audit: <code>renders/T41_r9/T41_R9_geometry_audit.json</code></p>
</main></body></html>"""
with open(HTML, 'w', encoding='utf-8') as f:
    f.write(html_doc)

md_lines = [
    '# T41 R9 白色机器人四视角几何审查',
    '',
    'Model: ' + MODEL,
    'SHA-256: ' + EXPECTED_MODEL,
    'Robot collection: ' + str(len(collection.objects)) + ' objects / ' + str(sum(o.type == 'MESH' for o in collection.objects)) + ' Mesh',
    'Station scene: ' + str(len(scene.objects)) + ' objects; 9 toll booths preserved.',
    '',
    '## Visible geometry measurements (m)',
]
for key, value in metrics.items():
    md_lines.append('- ' + key + ': ' + json.dumps(value, ensure_ascii=False))
md_lines += [
    '',
    '## Driver interaction',
    'Vehicle heading: ' + alignment['vehicle_heading'] + '; driver side: ' + alignment['driver_side'] + '.',
    'Robot front to driver window: ' + f"{alignment['window_to_robot_gap_m']:.3f}" + ' m.',
    'Longitudinal center error: ' + f"{alignment['longitudinal_center_error_m']*1000:.3f}" + ' mm.',
    'Target lane width: ' + f"{alignment['lane_width_m']:.3f}" + ' m; vehicle fits within the lane.',
    '',
    '## Review conclusion',
    '- Photo 10: upper/lower display dimensions and UI planes were adjusted; front controls, brand mark and top devices remain.',
    '- Photo 11: upper/lower service doors, seams, handles, hinges and fasteners are modeled.',
    '- Photo 12: single dark service door, blue strip, handle and visible mounting hardware are modeled.',
    '- Photo 13: grille mesh, lower sensor window, Chinese marking decal, red reflector and directional arrow are modeled.',
    '- Absolute dimensions remain estimated because no manufacturer drawing or site survey is available; physical 1:1 acceptance is not passed.',
    '- Internal payment hardware, wiring, cooling channels and hidden mounting structure are not inferred without evidence.',
    '- Visible exterior geometry is ready to proceed to PBR material work; this batch did not start PBR or Cycles.',
    '',
    '## Remaining gaps',
]
for item in base_report['remaining_gaps']:
    md_lines.append('- ' + item)
with open(MD, 'w', encoding='utf-8') as f:
    f.write('\n'.join(md_lines) + '\n')

print('T41_R9_AUDIT_COMPLETE')
print(json.dumps(report, ensure_ascii=False))
print('HTML', HTML)
print('MARKDOWN', MD)
